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
const TCHAR* Bus[]={TEXT("Water"),TEXT("Thrum"),TEXT("Airflow"),TEXT("Music"),TEXT("Brown"),TEXT("Flex")};
FString MixFile()
{
#if !UE_BUILD_SHIPPING
    if (FParse::Param(FCommandLine::Get(),TEXT("CabinReview")) ||
        FParse::Param(FCommandLine::Get(),TEXT("CabinCheck")) ||
        FParse::Param(FCommandLine::Get(),TEXT("CabinReload")) ||
        FParse::Param(FCommandLine::Get(),TEXT("TerraceVRCheck")))
        return FPaths::ProjectSavedDir()/TEXT("Review/CabinMix.ini");
#endif
    return FPaths::ProjectSavedDir()/TEXT("XpeditionMix.ini");
}
}

void UTerraceMovement::ResetMix()
{
    static_assert(UE_ARRAY_COUNT(Bus)==BusCount);
    Master=DefaultMaster;
    for (int I=0; I<BusCount; ++I) Levels[I]=DefaultLevels[I];
}

void UTerraceMovement::LoadMix()
{
    TArray<FString> Lines;
    if (!FFileHelper::LoadFileToStringArray(Lines,*MixFile())) return;
    TMap<FString,int32> Values;
    for (FString Line:Lines)
    {
        FString Key,Value;
        if (!Line.Split(TEXT("="),&Key,&Value)) continue;
        Value.TrimStartAndEndInline();
        if (Value.IsEmpty() || !Value.IsNumeric() || Value.Contains(TEXT("."))) continue;
        Values.Add(Key.TrimStartAndEnd(),int32(FMath::Clamp<int64>(FCString::Atoi64(*Value),-1000,1000)));
    }
    auto Read=[&](const TCHAR* Key,int32 Default,int32 Max){
        const int32* Value=Values.Find(Key);
        return Value ? FMath::Clamp(*Value,0,Max) : Default;
    };
    const int Version=Read(TEXT("Version"),1,3);
    if (Version<3)
    {
        // Translate the old unity presets to the new mix. Retain custom gains and mutes.
        const int Unit=Version==1 ? 10 : 1;
        auto Legacy=[&](const TCHAR* Key){return Unit*Read(Key,100/Unit,200/Unit);};
        Levels[WaterBus]=Legacy(TEXT("Water"));
        Levels[MusicBus]=Legacy(TEXT("Music"));
        const int Drive=Legacy(TEXT("Engines")), Air=Legacy(TEXT("Air"));
        if (Drive!=100) Levels[DriveBus]=Drive;
        if (Air!=100) Levels[AirBus]=Air;
        if (!Drive) Levels[BrownBus]=Levels[FlexBus]=0;
        const int OldMaster=Read(TEXT("Master"),100,100);
        if (OldMaster!=100) Master=OldMaster;
    }
    else
    {
        Master=Read(TEXT("Master"),DefaultMaster,100);
        for (int I=0; I<BusCount; ++I) Levels[I]=Read(Bus[I],DefaultLevels[I],200);
    }
    Effects=Read(TEXT("Visuals"),7,15);
    Lamp=Read(TEXT("Room"),100,100);
    Turn=Read(TEXT("Snap"),1,2);
    Glide=Read(TEXT("Glide"),1,2);
}

void UTerraceMovement::MarkMixDirty()
{
    PanelDirty=true;
    SaveAt=GetWorld()->GetTimeSeconds()+.35;
}

void UTerraceMovement::SaveMix()
{
#if !UE_BUILD_SHIPPING
    if (TestingMix || TestingPanel || TestingLounge || Testing) return;
#endif
    FString Data=TEXT("[Mix]\nVersion=3\n");
    for (int I=0;I<BusCount;++I) Data+=FString::Printf(TEXT("%s=%d\n"),Bus[I],Levels[I]);
    Data+=FString::Printf(TEXT("Visuals=%d\nMaster=%d\nRoom=%d\nSnap=%d\nGlide=%d\n"),Effects,Master,Lamp,Turn,Glide);
    if (FFileHelper::SaveStringToFile(Data,*MixFile(),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)) PanelDirty=false;
    else { UE_LOG(LogTemp,Warning,TEXT("Could not save Xpedition settings")); SaveAt+=5.; }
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
            if (Name=="A_Water") Channel=WaterBus;
            else if (Name=="A_Brown") Channel=BrownBus;
            else if (Name=="A_Thrum") Channel=DriveBus;
            else if (Name=="A_Supply" || Name=="A_Return") Channel=AirBus;
            else if (Name=="A_Music") Channel=MusicBus;
            else if (Name.ToString().StartsWith(TEXT("A_Flex"))) Channel=FlexBus;
            if (Channel!=INDEX_NONE) Layers.Add({C,Channel,C->VolumeMultiplier});
        }
    }
    ResetMix();
    NextFlex=GetWorld()->GetTimeSeconds()+FMath::FRandRange(33.f,79.f);
    bool LoadSettings=true;
#if !UE_BUILD_SHIPPING
    LoadSettings=!TestingMix && !TestingPanel;
#endif
    if (LoadSettings)
    {
        LoadMix();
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
    UE_LOG(LogTemp,Display,TEXT("Xpedition audio: %d sources. Master %d, water %d, drive %d, airflow %d, music %d, brown %d, hull %d. Side grips %d/%d."),
        Layers.Num(),Master,Levels[0],Levels[1],Levels[2],Levels[3],Levels[4],Levels[5],int(MixLeft!=nullptr),int(MixRight!=nullptr));
}

float UTerraceMovement::SourceGain(const FLayer& Layer) const
{
    // Preserve the original gates and the pool's distance response.
    if ((Layer.Channel==WaterBus && !(Effects&1)) || (Layer.Channel==MusicBus && !(Effects&8))) return 0.f;
    const float Range=Layer.Channel==WaterBus ? FMath::Clamp(200.f/float(FMath::Max(1.,(Eyes()-FVector2D(227.3,0)).Size())),.32f,1.f) : 1.f;
    return Layer.BaseGain*Range*(Master*.01f)*(Levels[Layer.Channel]*.01f);
}

void UTerraceMovement::ApplyLevels()
{
    for (const auto& Layer:Layers) if (auto* C=Layer.Audio.Get())
    {
        const float Gain=SourceGain(Layer);
        C->SetVolumeMultiplier(Gain);
        if (Gain==0.f) { if (C->IsPlaying()) C->Stop(); }
        else if (Layer.Channel!=FlexBus && !C->IsPlaying() && GetWorld()->AllowAudioPlayback()) C->Play();
    }
}

void UTerraceMovement::UpdateWeather(float Time)
{
    NextWeather=Time+.15f;
    if (Time>=NextFlex)
    {
        // Sidereal plays one hull event at a time, never the same location twice in a row.
        TArray<int32,TInlineAllocator<6>> Eligible;
        for (int I=0; I<Layers.Num(); ++I)
            if (Layers[I].Channel==FlexBus && I!=LastFlex && Layers[I].Audio.IsValid()) Eligible.Add(I);
        if (!Eligible.IsEmpty() && Master && Levels[FlexBus])
        {
            LastFlex=Eligible[FMath::RandRange(0,Eligible.Num()-1)];
            auto* C=Layers[LastFlex].Audio.Get();
            C->SetPitchMultiplier(FMath::FRandRange(.89f,1.07f));
            if (GetWorld()->AllowAudioPlayback()) C->Play();
        }
        NextFlex=Time+FMath::FRandRange(64.f,221.f);
    }
    for(const auto& L:Layers) if (auto* C=L.Audio.Get(); C && L.Channel==WaterBus)
        C->SetVolumeMultiplier(SourceGain(L));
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
        Levels[Channel]=FMath::Clamp(Before+10*Direction,0,200);
        if (Levels[Channel]!=Before)
        {
            ApplyLevels();
            SaveMix();
        }
        const int32 Percent=Levels[Channel];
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
