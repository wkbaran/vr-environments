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
const TCHAR* Bus[] = {TEXT("RoofRain"),TEXT("FireVolume"),TEXT("BreezeVolume"),TEXT("CityVolume"),
    TEXT("ExteriorRain"),TEXT("Runoff"),TEXT("CabMotors")};
const TCHAR* LegacyBus[] = {TEXT("Rain"),TEXT("Fire"),TEXT("Breeze"),TEXT("City")};
// Same time and phases as M_WindRain in nocturne_13.py.
float Gust(float T)
{
    return FMath::Clamp(.48f+.31f*FMath::Sin(.207f*T+.62f)+.24f*FMath::Sin(.12f*T+1.3f)
        +.17f*FMath::Sin(.45f*T-.7f)+.09f*FMath::Sin(.73f*T+1.7f),0.f,1.f);
}
float Exposure(double X)
{
    // Smoothly open up the distant wash from the back sofa to the rail.
    return FMath::SmoothStep(-205.,184.,X);
}
FString MixFile()
{
    return FPaths::ProjectSavedDir()/TEXT("TerraceAudio.ini");
}
bool StoreMix(const FString& File,const int32* Values,int32 Effects,int32 Steps,int32 Turn,int32 Glide,int32 Master,int32 Lamp,int32 Night)
{
    FString Data=TEXT("[Mix]\nMixVersion=2\n");
    for (int I=0;I<UE_ARRAY_COUNT(Bus);++I)
        Data+=FString::Printf(TEXT("%s=%d\n"),Bus[I],Values[I]);
    // Old builds can read the nearest 10% channel and 5% intensity values.
    for (int I=0;I<4;++I)
        Data+=FString::Printf(TEXT("%s=%d\n"),LegacyBus[I],(Values[I]+1)/2);
    Data+=FString::Printf(TEXT("Visuals=%d\nRainPermille=%d\nRainSteps=%d\n"),Effects,Steps,FMath::Max(1,(Steps+25)/50));
    Data+=FString::Printf(TEXT("Turn=%d\nGlide=%d\nMaster=%d\nLamp=%d\nNight=%d\n"),Turn,Glide,Master,Lamp,Night);
    return FFileHelper::SaveStringToFile(Data,*File,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}
bool ReadMix(const FString& File,int32* Values,int32& Effects,int32& Steps,int32& Turn,int32& Glide,int32& Master,int32& Lamp,int32& Night)
{
    TArray<FString> Lines;
    if (!FPaths::FileExists(File) || !FFileHelper::LoadFileToStringArray(Lines,*File)) return false;
    TMap<FString,int32> Data;
    for (const auto& Line:Lines)
    {
        FString Key,Value;
        if (Line.Split(TEXT("="),&Key,&Value) && Value.IsNumeric())
            Data.Add(Key,int32(FMath::Clamp<int64>(FCString::Atoi64(*Value),0,1000)));
    }
    auto Load=[&](const TCHAR* K,int Default,int Max){
        const int* V=Data.Find(K);
        return V?FMath::Min(*V,Max):Default;
    };
    Turn=Load(TEXT("Turn"),Turn,2);
    Glide=Load(TEXT("Glide"),Glide,2);
    Master=Load(TEXT("Master"),Master,20);
    Lamp=Load(TEXT("Lamp"),Lamp,20);
    Night=Load(TEXT("Night"),Night,1);
    Effects=Load(TEXT("Visuals"),Effects,15);
    Steps=FMath::Max(1,Load(TEXT("RainPermille"),50*Load(TEXT("RainSteps"),20,20),1000));
    // Read all keys before applying any fallbacks, regardless of line order.
    constexpr int From[]={0,1,2,3,0,0,3};
    static_assert(UE_ARRAY_COUNT(From)==UE_ARRAY_COUNT(Bus));
    for(int I=0;I<UE_ARRAY_COUNT(Bus);++I)
        Values[I]=Load(Bus[I],2*Load(LegacyBus[From[I]],10,20),40);
    return true;
}
}

void UTerraceMovement::MarkMixDirty()
{
    PanelDirty=true;
    SaveAt=GetWorld()->GetTimeSeconds()+.4;
}

void UTerraceMovement::SaveMix()
{
    if(PersistMix && !StoreMix(MixFile(),Levels,Effects,RainPermille,Turn,Glide,Master,Lamp,Night)){
        UE_LOG(LogTemp,Warning,TEXT("Could not save terrace settings"));
        SaveAt=GetWorld()->GetTimeSeconds()+3.;
        return;
    }
    PanelDirty=false;
}

void UTerraceMovement::SetupWeather()
{
    static_assert(UE_ARRAY_COUNT(Bus)==BusCount);
    if (Layers.IsEmpty())
    {
        for (TActorIterator<AAmbientSound> It(GetWorld());It;++It)
        {
            auto* C=It->GetAudioComponent();
            if (!C || !C->GetSound()) continue;
            const FName Name=C->GetSound()->GetFName();
            int32 Channel=INDEX_NONE;
            EWeather Source=EWeather::None;
            if (Name=="A_BasinRain" || Name=="A_RainExterior") Source=EWeather::Basin;
            if (Name=="A_CanopyRain" || Name=="A_RoofPatters") Source=EWeather::Canopy;
            if (Name=="A_RunoffWest") Source=EWeather::West;
            if (Name=="A_RunoffEast") Source=EWeather::East;
            if (Name=="A_TerraceAir" || Name=="A_PalmAir") Source=EWeather::Air;
            if (Source==EWeather::Air) Channel=BreezeBus;
            if (Source==EWeather::Basin) Channel=ExteriorBus;
            if (Source==EWeather::Canopy) Channel=RoofBus;
            if (Source==EWeather::West || Source==EWeather::East) Channel=RunoffBus;
            if (Name=="A_EaveWest") {Source=EWeather::EaveWest;Channel=RunoffBus;}
            if (Name=="A_EaveEast") {Source=EWeather::EaveEast;Channel=RunoffBus;}
            if (Name=="A_FanGold" || Name=="A_FanPearl") {Source=EWeather::Taxi;Channel=CabBus;}
            if (Name=="A_BlueFlame") Channel=FireBus;
            if (Name=="A_DistantCity") Channel=CityBus;
            if (Channel!=INDEX_NONE) Layers.Add({C,Channel,C->VolumeMultiplier,Source});
        }
    }
    bool LoadSettings=true;
#if !UE_BUILD_SHIPPING
    LoadSettings=!FParse::Param(FCommandLine::Get(),TEXT("TerraceVRCheck")) && !TestingMix && !TestingPanel && !Testing && !TestingLounge && !FParse::Param(FCommandLine::Get(),TEXT("RainCityReview"));
#endif
    PersistMix=LoadSettings;
    if (LoadSettings)
    {
        ReadMix(MixFile(),Levels,Effects,RainPermille,Turn,Glide,Master,Lamp,Night);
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
    UE_LOG(LogTemp,Display,TEXT("Terrace audio: rain %d, fire %d, air %d. Side grips %d/%d."),
        Levels[0],Levels[1],Levels[2],int(MixLeft!=nullptr),int(MixRight!=nullptr));
}

void UTerraceMovement::ApplyLevels()
{
    for (const auto& Layer:Layers)
    {
        if (auto* C=Layer.Audio.Get())
        {
            const bool Rain=IsRainBus(Layer.Channel);
            const bool Disabled=(Layer.Channel==FireBus && !(Effects&2)) ||
                (Layer.Channel==CabBus && !(Effects&8));
            const double Age=DrainStart<0.?10.:GetWorld()->GetTimeSeconds()-DrainStart;
            const float Tail=Layer.Channel==RunoffBus?1.5f:Layer.Channel==RoofBus?.32f:.65f;
            // No dry-start burst. A live stop keeps the existing emitters through their decay.
            const bool Fading=Rain && !(Effects&1) && Age<Tail;
            const float Response=Rain?FMath::Sqrt(.001f*RainPermille):1.f;
            const float Gain=(Disabled || (Rain && !(Effects&1) && !Fading)) ? 0.f :
                .05f*Master*.05f*Levels[Layer.Channel]*Response;
            C->SetVolumeMultiplier(Layer.BaseGain*Gain);
            if (Gain==0.f)
            {
                if (C->IsPlaying()) C->Stop();
            }
            else if (!Fading && !C->IsPlaying() && GetWorld()->AllowAudioPlayback()) C->Play();
        }
    }
    UpdateWeather(GetWorld()->GetTimeSeconds());
}

void UTerraceMovement::UpdateWeather(float Time)
{
    // The audio thread ramps independently of the slider gain. No per-frame restarts.
    NextWeather=Time+.12f;
    const float Wind=Gust(Time);
    const FVector2D Seat=Eyes();
    const float Open=Exposure(Seat.X);
    const float Side=FMath::Clamp(float(Seat.Y/130.),-1.f,1.f);
    for (auto& Layer:Layers)
    {
        auto* Audio=Layer.Audio.Get();
        if (!Audio || Layer.Weather==EWeather::None || !Audio->IsPlaying()) continue;
        float Scale=1.f;
        switch (Layer.Weather)
        {
        case EWeather::Basin:
            Scale=(.60f+.53f*Gust(Time-1.85f)+.16f*Wind)*(.69f+.37f*Open);
            break;
        case EWeather::Canopy:
            Scale=.70f+.44f*Gust(Time-.55f)+.09f*FMath::Sin(.58f*Time);
            break;
        case EWeather::West:
            Scale=.69f+.46f*Gust(Time-2.7f)+.12f*FMath::Sin(.32f*Time+.81f);
            break;
        case EWeather::East:
            Scale=.69f+.46f*Gust(Time-3.6f)+.12f*FMath::Sin(.47f*Time+2.4f);
            break;
        case EWeather::EaveWest:
        case EWeather::EaveEast:
        {
            const bool East=Layer.Weather==EWeather::EaveEast;
            // Reinforce the nearer open edge. Unreal pans the emitter as the head turns.
            Scale=(.91f+(East ? Side : -Side)*.37f)*(.7f+.5f*Gust(Time-(East?.77f:.34f)));
            break;
        }
        case EWeather::Taxi:
        {
            const double Range=FVector::Distance(Camera->GetComponentLocation(),Audio->GetComponentLocation())*.01;
            const float Dt=Time-Layer.LastSample;
            if (Dt>.01f && Dt<.45f && Layer.LastRange>=0.)
            {
                // Limit the Doppler change on a seat jump or a seek in Sequencer.
                const float Closing=FMath::Clamp(float((Layer.LastRange-Range)/Dt),-18.f,18.f);
                Audio->SetPitchMultiplier(343.f/(343.f-Closing));
            }
            Layer.LastRange=Range;Layer.LastSample=Time;
            Scale=1.f-FMath::SmoothStep(55.f,127.f,float(Range));
            Scale=FMath::Max(.02f,Scale);
            break;
        }
        case EWeather::Air:
            Scale=.37f+.94f*Wind+.12f*FMath::Sin(.53247f*Time);
            break;
        default: break;
        }
        if(IsRainBus(Layer.Channel) && !(Effects&1)){
            const float Tail=Layer.Channel==RunoffBus?1.5f:Layer.Channel==RoofBus?.32f:.65f;
            const float Age=float(Time-DrainStart);
            if(DrainStart<0. || Age>=Tail){
                Audio->SetVolumeMultiplier(0.f);
                Audio->Stop();
                continue;
            }
            Scale*=1.f-FMath::SmoothStep(0.f,Tail,Age);
        }
        Audio->AdjustVolume(.145f,Scale);
    }
}

void UTerraceMovement::AdjustShortcut(int32 Channel,int32 Direction)
{
    const bool Group=Channel==RoofBus;
    const bool AllSilent=!Levels[RoofBus] && !Levels[ExteriorBus] && !Levels[RunoffBus];
    for(int I=0;I<BusCount;++I){
        if(Group ? !IsRainBus(I) : I!=Channel) continue;
        if(Group && !Levels[I] && !AllSilent) continue;
        Levels[I]=FMath::Clamp(Levels[I]+2*Direction,0,40);
    }
    ApplyLevels();
    SaveMix();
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
        const FKey Keys[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six};
        for (int32 I=0;I<6;I++)
        {
            if (PC->IsInputKeyDown(Keys[I])) { Channel=I/2;Direction=I%2?1:-1;break; }
        }
    }
    const int32 Request=(Channel+1)*Direction;
    if (Request && (Request!=MixDirection || Now>=NextMix))
    {
        NextMix=Now+(Request!=MixDirection?.44f:.155f);
        AdjustShortcut(Channel,Direction);
        const FString Info=Channel==RoofBus ?
            FString::Printf(TEXT("Roof %d%%   Exterior %d%%   Runoff %d%%"),5*Levels[RoofBus],5*Levels[ExteriorBus],5*Levels[RunoffBus]):
            FString::Printf(TEXT("%s   %d%%"),LegacyBus[Channel],5*Levels[Channel]);
        MixText->SetText(FText::FromString(Info));
        // Place feedback once in the world. The readout stays put if the viewer turns.
        const FVector AnchorPoint=Camera->GetComponentLocation()+Camera->GetForwardVector()*99.-Camera->GetUpVector()*15.;
        MixText->SetWorldLocationAndRotation(AnchorPoint,(Camera->GetComponentLocation()-AnchorPoint).Rotation());
        MixText->SetVisibility(true);HideMix=Now+1.1f;
    }
    MixDirection=Request;
    return WaitForRelease;
}

#if !UE_BUILD_SHIPPING
void UTerraceMovement::TestMix(UEnhancedPlayerInput* Input)
{
    auto Check=[&](bool Ok,const TCHAR* What)
    {
        if (!Ok) ++Failures;
        UE_LOG(LogTemp,Display,TEXT("MIX %s %s"),Ok?TEXT("PASS"):TEXT("FAIL"),What);
    };
    auto Press=[&](bool Left,double X,double Y,bool Side=true)
    {
        Input->InjectInputForAction(Left?LeftAxis.Get():RightAxis.Get(),FInputActionValue(FVector2D(X,Y)));
        Input->InjectInputForAction(Left?LeftPress.Get():RightPress.Get(),FInputActionValue(true));
        if (Side) Input->InjectInputForAction(Left?MixLeft.Get():MixRight.Get(),FInputActionValue(true));
    };
    switch (++Step)
    {
        case 1:
            Check(MixText && MixLeft && MixRight && Layers.Num()==11,TEXT("two grips and eleven sources"));
            if (Failures) { FPlatformMisc::RequestExitWithStatus(false,1);return; }
            Check(Exposure(-205)==0 && Exposure(184)==1 && Exposure(-35)>.25 && Exposure(-35)<.6,TEXT("rain exposure from sofa to rail"));
            Check(Gust(4)>.95f && Gust(23)<.07f && Gust(35)>.6f,TEXT("gust, lull and return"));
            Press(true,0,-1);break;
        case 2:Press(true,0,-1,false);break;
        case 3:
            Check(Levels[0]==18 && Levels[ExteriorBus]==18 && Levels[RunoffBus]==18 && Levels[1]==20 && Seated && View==0,TEXT("rain down without walking"));
            Press(false,0,1);break;
        case 4:Press(false,0,1,false);break;
        case 5:
            Check(Levels[1]==22 && Pad==Terrace::EPad::Idle && !CanLand,TEXT("fire up without teleport"));
            Press(false,-1,0);break;
        case 7:
            Check(Levels[2]==18 && FMath::Abs(Camera->GetComponentRotation().Yaw)<.05,TEXT("wind down without turning"));
            for (auto& Layer:Layers)
            {
                UE_LOG(LogTemp,Display,TEXT("MIX %d source %.8f actual %.8f"),Layer.Channel,Layer.BaseGain,Layer.Audio->VolumeMultiplier);
                Check(FMath::IsNearlyEqual(Layer.Audio->VolumeMultiplier,Layer.BaseGain*((Layer.Channel==CityBus || Layer.Channel==CabBus)?1.f:Layer.Channel==1?1.1f:.9f),1.e-6f),TEXT("channel gain"));
            }
            Levels[RoofBus]=Levels[ExteriorBus]=Levels[RunoffBus]=2;Press(true,0,-1);break;
        case 9:
            Check(Levels[0]==0,TEXT("mute rain"));Press(true,0,1);break;
        // Inspect the release after Mix has consumed the first no-input frame.
        case 12:
        {
            const FString File=FPaths::ProjectSavedDir()/TEXT("MixCheck.ini");
            int32 Saved[BusCount]={};int32 Mask=0;
            int32 SavedRain=0;
            int32 A=0,B=0,C=0,D=0,E=0;
            Check(StoreMix(File,Levels,5,613,2,1,17,8,1) && ReadMix(File,Saved,Mask,SavedRain,A,B,C,D,E) && A==2 && B==1 && C==17 && D==8 && E==1 && SavedRain==613 && Saved[0]==2 && Saved[1]==22 && Saved[2]==18 && Saved[3]==20 && Mask==5,TEXT("save and reload"));
            Check(Levels[0]==2 && !WaitForRelease,TEXT("restore and release controls"));
            Check(FFileHelper::SaveStringToFile(TEXT("[Mix]\nRain=0\nRainSteps=12\nCity=17\nVisuals=14\n"),*File)
                && ReadMix(File,Saved,Mask,SavedRain,A,B,C,D,E) && Mask==14 && SavedRain==600
                && Saved[0]==0 && Saved[4]==0 && Saved[5]==0 && Saved[3]==34 && Saved[6]==34,TEXT("legacy rain and city migration"));
            Saved[0]=5;Saved[4]=0;Saved[5]=15;Saved[6]=7;
            const bool Written=StoreMix(File,Saved,15,613,2,1,17,8,1);
            for(auto& V:Saved) V=-1;
            Check(Written && ReadMix(File,Saved,Mask,SavedRain,A,B,C,D,E) && SavedRain==613 && Saved[0]==5
                && Saved[4]==0 && Saved[5]==15 && Saved[6]==7 && Saved[3]==34,TEXT("split gains survive reload"));
            UE_LOG(LogTemp,Display,TEXT("MIX COMPLETE failures=%d"),Failures);
            FPlatformMisc::RequestExitWithStatus(false,Failures?1:0);break;
        }
    }
}
#endif
