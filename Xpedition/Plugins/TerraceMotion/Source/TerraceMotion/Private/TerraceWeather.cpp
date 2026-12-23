#include "TerraceMovement.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "EnhancedPlayerInput.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Sound/AmbientSound.h"
#include "Sound/SoundBase.h"

namespace
{
const TCHAR* Bus[]={TEXT("Water"),TEXT("Engines"),TEXT("Air"),TEXT("Music")};
FString MixFile()
{
    return FPaths::ProjectSavedDir()/TEXT("XpeditionMix.ini");
}
bool StoreMix(const FString& File,const int32* Values,int32 Effects)
{
    FString Data=TEXT("[Mix]\n");
    for (int I=0;I<4;++I) Data+=FString::Printf(TEXT("%s=%d\n"),Bus[I],Values[I]);
    Data+=FString::Printf(TEXT("Visuals=%d\n"),Effects);
    return FFileHelper::SaveStringToFile(Data,*File,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}
bool ReadMix(const FString& File,int32* Values,int32& Effects)
{
    TArray<FString> Lines;
    if (!FPaths::FileExists(File) || !FFileHelper::LoadFileToStringArray(Lines,*File)) return false;
    for (const auto& Line:Lines)
    {
        FString Key,Value;
        if (!Line.Split(TEXT("="),&Key,&Value) || !Value.IsNumeric()) continue;
        if (Key==TEXT("Visuals")) Effects=FCString::Atoi(*Value)&15;
        for (int I=0;I<4;++I)
            if (Key==Bus[I]) Values[I]=FMath::Clamp(FCString::Atoi(*Value),0,20);
    }
    return true;
}
}

void UTerraceMovement::SaveMix()
{
#if !UE_BUILD_SHIPPING
    if (TestingMix || TestingPanel) return;
#endif
    if (!StoreMix(MixFile(),Levels,Effects)) UE_LOG(LogTemp,Warning,TEXT("Could not save terrace settings"));
}

void UTerraceMovement::SetupWeather()
{
    if (Layers.IsEmpty())
    {
        for (TActorIterator<AAmbientSound> It(GetWorld());It;++It)
        {
            auto* C=It->GetAudioComponent();
            if (!C || !C->GetSound()) continue;
            const FName Name=C->GetSound()->GetFName();
            int32 Channel=INDEX_NONE;
            EWeather Source=EWeather::None;
            if (Name=="A_Water") Channel=0;
            if (Name=="A_Engines") Channel=1;
            if (Name=="A_Air") Channel=2;
            if (Name=="A_Music") Channel=3;
            if (Channel!=INDEX_NONE) Layers.Add({C,Channel,C->VolumeMultiplier,Source});
        }
    }
    bool LoadSettings=true;
#if !UE_BUILD_SHIPPING
    LoadSettings=!TestingMix && !TestingPanel;
#endif
    if (LoadSettings)
    {
        ReadMix(MixFile(),Levels,Effects);
    }
    MixText=NewObject<UTextRenderComponent>(Player.Get());
    MixText->SetMobility(EComponentMobility::Movable);
    MixText->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    MixText->SetCastShadow(false);
    MixText->SetHorizontalAlignment(EHTA_Center);
    MixText->SetVerticalAlignment(EVRTA_TextCenter);
    MixText->SetTextRenderColor(FColor(255,226,172));
    MixText->SetWorldSize(3.8f);
    MixText->SetVisibility(false);
    MixText->RegisterComponent();
    ApplyLevels();
    UE_LOG(LogTemp,Display,TEXT("Xpedition audio: %d sources. Water %d, engine %d, air %d, music %d. Side grips %d/%d."),
        Layers.Num(),Levels[0],Levels[1],Levels[2],Levels[3],int(MixLeft!=nullptr),int(MixRight!=nullptr));
}

void UTerraceMovement::ApplyLevels()
{
    for (const auto& Layer:Layers)
    {
        if (auto* C=Layer.Audio.Get())
        {
            // The switch gates all rain layers without overwriting the saved slider.
            const bool Disabled=(Layer.Channel==0 && !(Effects&1)) ||
                (Layer.Channel==3 && !(Effects&8));
            const float Gain=Disabled ? 0.f : .1f*Levels[Layer.Channel];
            C->SetVolumeMultiplier(Layer.BaseGain*Gain);
            if (Gain==0.f)
            {
                if (C->IsPlaying()) C->Stop();
            }
            else if (!C->IsPlaying() && GetWorld()->AllowAudioPlayback()) C->Play();
        }
    }
    UpdateWeather(GetWorld()->GetTimeSeconds());
}

void UTerraceMovement::UpdateWeather(float Time)
{
    NextWeather=Time+.15f;
    for(auto& L:Layers) if (auto* A=L.Audio.Get(); A && L.Channel==0)
        A->SetVolumeMultiplier((Effects&1) ? .1f*Levels[0]*L.BaseGain*FMath::Clamp(200.f/float(FMath::Max(1.,(Eyes()-FVector2D(227.3,0)).Size())),.32f,1.f):0.f);
}

bool UTerraceMovement::Mix(UEnhancedPlayerInput* Input,APlayerController* PC,FVector2D L,FVector2D R,bool Left,bool Right)
{
    if (!MixText) return false;
    const float Now=GetWorld()->GetTimeSeconds();
    if (Now>=HideMix && MixText->IsVisible()) MixText->SetVisibility(false);
    const bool LG=MixLeft && Input->GetActionValue(MixLeft).Get<bool>();
    const bool RG=MixRight && Input->GetActionValue(MixRight).Get<bool>();
    int32 Channel=INDEX_NONE,Direction=0;
    if (LG || RG)
    {
        WaitForRelease=true;
        const bool UseLeft=LG && (Left || !RG);
        const FVector2D Axis=UseLeft?L:R;
        if ((UseLeft?Left:Right) && Axis.Size()>.45)
        {
            const bool Across=FMath::Abs(Axis.X)>FMath::Abs(Axis.Y);
            Channel=Across?2:(UseLeft?0:1);
            Direction=(Across?Axis.X:Axis.Y)>0?1:-1;
        }
    }
    else
    {
        if (!Left && !Right) WaitForRelease=false;
        const FKey Keys[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight};
        for (int32 I=0;I<UE_ARRAY_COUNT(Keys);I++)
        {
            if (PC->IsInputKeyDown(Keys[I])) { Channel=I/2;Direction=I%2?1:-1;break; }
        }
    }
    const int32 Request=(Channel+1)*Direction;
    if (Request && (Request!=MixDirection || Now>=NextMix))
    {
        NextMix=Now+(Request!=MixDirection?.44f:.155f);
        const int32 Before=Levels[Channel];
        Levels[Channel]=FMath::Clamp(Before+Direction,0,20);
        if (Levels[Channel]!=Before)
        {
            ApplyLevels();
            SaveMix();
        }
        const int32 Percent=10*Levels[Channel];
        MixText->SetText(FText::FromString(FString::Printf(TEXT("%s   %d%%"),Bus[Channel],Percent)));
        // Place feedback once in the world. The readout stays put if the viewer turns.
        const FVector AnchorPoint=Camera->GetComponentLocation()+Camera->GetForwardVector()*99.-Camera->GetUpVector()*15.;
        MixText->SetWorldLocationAndRotation(AnchorPoint,(Camera->GetComponentLocation()-AnchorPoint).Rotation());
        MixText->SetVisibility(true);HideMix=Now+1.1f;
    }
    MixDirection=Request;
    return WaitForRelease;
}

#if !UE_BUILD_SHIPPING
void UTerraceMovement::TestMix(UEnhancedPlayerInput*) { TestingMix=false; Testing=true; }
#endif
