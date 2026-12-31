#include "AmayaControls.h"
#if WITH_EDITOR
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "UnrealClient.h"
#include "DynamicRHI.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "HAL/PlatformTime.h"
#include "Misc/FileHelper.h"

// One isolated -game process per run. Never touch the player's preferences.
bool AAmayaPawn::Review(float Dt)
{
    static const bool Restart=FParse::Param(FCommandLine::Get(),TEXT("DryCheck"));
    static const FString Dir=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Weather11/"));
    static int Phase=0,Failures=0;
    static float Age=0;
    auto Test=[](bool Ok,const TCHAR* Name){
        if(!Ok)++Failures;
        UE_LOG(LogTemp,Display,TEXT("AMAYA TEST %s %s"),Ok?TEXT("PASS"):TEXT("FAIL"),Name);
    };
    auto Shot=[](const TCHAR* Name){
        FScreenshotRequest::RequestScreenshot(Dir/Name,false,false);
    };
    auto Mix=[this](){
        for(auto& S:Sounds)
            if(!S.C.IsValid() || !FMath::IsNearlyEqual(S.C->VolumeMultiplier,S.Base*Levels[0]*Levels[S.Index]/400.f))return false;
        return true;
    };
    auto Exit=[](){
        UE_LOG(LogTemp,Display,TEXT("AMAYA COMPLETE failures=%d"),Failures);
        FPlatformMisc::RequestExit(false);
    };
    static const bool Motion=FParse::Param(FCommandLine::Get(),TEXT("ForestMotion"));
    static int Frame=0;
    Age+=Dt;
    if(FParse::Param(FCommandLine::Get(),TEXT("TeaReview"))){
        const int Tick=++Frame;
        const FVector Tray(-159.5,-49.88,44.45);
        auto Inspect=[&](FVector Offset,double Height){
            const FVector Eye=Tray+Offset;
            const FRotator Look=(Tray+FVector(0,0,Height)-Eye).Rotation();
            SetActorLocationAndRotation(FVector(Eye.X,Eye.Y,0),FRotator(0,Look.Yaw,0));
            Camera->SetRelativeLocationAndRotation(FVector(0,0,Eye.Z),FRotator(Look.Pitch,0,0));
        };
        if(Tick==1){SetHour(1125); Choose(0);}
        if(Tick==64)Inspect(FVector(-34,18,27),7.);
        if(Tick==89)Inspect(FVector(-36,-16,12),8.);
        if(Tick==114)Inspect(FVector(-5,1,48),6.);
        if(Tick==139)Inspect(FVector(-27,-2,26),6.);
        if(Tick==164)Inspect(FVector(-27,4.4,26),6.);
        if(Tick==189)ToggleLights();
        if(Tick==214){ToggleLights();SetHour(720);}
        if(Tick==60 || (Tick>=85 && Tick<=235 && (Tick-85)%25==0)){
            auto Dest=FPaths::ProjectSavedDir()/TEXT("TeaPair")/FString::Printf(TEXT("Tea%03d.png"),Tick);
            FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(Dest),false,false);
        }
        if(Tick==240){
            UE_LOG(LogTemp,Display,TEXT("TEA CHECK complete"));
            FPlatformMisc::RequestExit(false);
        }
        return true;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("HourTour"))){
        // Only the editor review drives the clock automatically. Exercise the
        // same minute setter and light switch as the room controls.
        const int F=Frame++-65;
        if(F==-32)ShowPanel(true);
        auto Sweep=[&](int Begin,int End,int From,int To){
            if(F<Begin||F>End)return;
            const float U=FMath::SmoothStep(float(Begin),float(End),float(F));
            SetHour(5*FMath::RoundToInt(FMath::Lerp(float(From),float(To),U)/5.f));
        };
        Sweep(18,68,Dusk,720);
        if(F==84)ShowPanel(false);
        Sweep(115,210,720,Dusk);
        if(F==241 || F==347)ToggleLights();
        Sweep(275,320,Dusk,1435);
        if(F==390){
            SetHour(Dusk);Choose(1);Place(FVector2D(-37,-83),25.);
            Camera->SetRelativeLocationAndRotation(FVector(0,0,126),FRotator(-19,0,0));
        }
        if(F==441||F==489)ToggleLights();
        if(F>=0&&F<540)Shot(*FString::Printf(TEXT("HourTour/Frame%04d.png"),F));
        if(F>541)Exit();
        return true;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("ForestHours"))){
        struct FView {int Minute; bool Dark; int Location; const TCHAR* Name;};
        static const FView Views[]={
            {Dusk,false,0,TEXT("Dusk")},{Dusk,true,0,TEXT("DuskOff")},
            {0,true,0,TEXT("NightOff")},{0,false,0,TEXT("Night")},
            {365,false,0,TEXT("Dawn")},{720,false,0,TEXT("Noon")},
            {1065,false,0,TEXT("Evening")},{720,true,0,TEXT("NoonOff")},
            {Dusk,false,1,TEXT("Window")},{Dusk,true,1,TEXT("WindowOff")},
            {0,true,1,TEXT("Moon")},{0,false,1,TEXT("Lantern")},
            {720,false,1,TEXT("Day")},{Dusk,false,2,TEXT("Shrub")},
            {Dusk,true,2,TEXT("ShrubOff")},{Dusk,false,0,TEXT("Panel")}};
        const int Index=Frame/18;
        if(Index>=UE_ARRAY_COUNT(Views)){Exit();return true;}
        const auto& V=Views[Index];
        if(Frame%18==0){
            Choose(V.Location?1:0);
            if(V.Location){
                Place(V.Location==1?FVector2D(-37,-83):FVector2D(-31,60),V.Location==1?25.:34.);
                Camera->SetRelativeLocationAndRotation(FVector(0,0,V.Location==1?126:133),FRotator(-19,0,0));
            }
            SetHour(V.Minute);
            if(LightsOut!=V.Dark)ToggleLights();
            if(Index==UE_ARRAY_COUNT(Views)-1)ShowPanel(true);
        }
        if(Frame%18==16)Shot(*FString::Printf(TEXT("Hours/%s.png"),V.Name));
        ++Frame;return true;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("LowGarden"))){
        if(Frame==0){
            Choose(1);
            const bool Shrub=FParse::Param(FCommandLine::Get(),TEXT("ShrubReview"));
            Place(Shrub?FVector2D(-31,60):FVector2D(-37,-83),Shrub?34.:25.);
            Camera->SetRelativeLocationAndRotation(FVector(0,0,Shrub?133:126),FRotator(-19,0,0));
        }
        if(Frame>=90 && Frame<240)Shot(*FString::Printf(TEXT("Garden/Frame%04d.png"),Frame-90));
        if(++Frame>241)Exit();
        return true;
    }
    if(Motion){
        if(Frame==0)Choose(1);
        if(Frame==225)SetRain(0);
        if(Frame>=105 && Frame<330){
            const FString Name=FString::Printf(TEXT("Motion/Frame%04d.png"),Frame-105);
            Shot(*Name);
        }
        if(++Frame>331)Exit();
        return true;
    }
    // Sample after warm-up and before screenshot readback at the matching seat.
    if(Phase==0 && Age>2.f){
        static TArray<double> GPU;
        const uint32 Cycles=RHIGetGPUFrameCycles();
        if(Cycles)GPU.Add(FPlatformTime::ToMilliseconds(Cycles));
        if(GPU.Num()<240 && Age<12.f)return true;
        GPU.Sort();
        if(GPU.Num())UE_LOG(LogTemp,Display,TEXT("AMAYA GPU n=%d median=%.3f p95=%.3f ms"),
            GPU.Num(),GPU[GPU.Num()/2],GPU[GPU.Num()*95/100]);
    }
    if(Age<(Phase==0?4.f:Phase==7?2.f:.62f) || FScreenshotRequest::IsScreenshotRequested())return true;
    Age=0;
    switch(Phase++){
    case 0:
        Test(Seat==0 && Sounds.Num()==6 && Lights.Num()==4 && RainMats.Num()==3 && Films.Num()==9,TEXT("room bindings"));
        Test(DaySources.Num()==6 && Mist.IsValid() && Horizon.Num()==2,TEXT("daylight bindings"));
        if(Restart){
            Test(Minutes==370,TEXT("saved dawn"));
            Test(!Rain&&LastRain==600&&Levels[1]==5&&!Levels[2]&&Levels[3]==15&&LightsOut&&Levels[4]==8,TEXT("saved dry and mix"));
            for(auto& M:RainMats)Test(M->K2_GetScalarParameterValue("DryStart")==1.f,TEXT("dry shader"));
            for(auto& S:Sounds)Test(!S.C->IsPlaying(),TEXT("dry source"));
            Shot(TEXT("Dry.png"));return true;
        }
        Test(Rain==1000 && Levels[4]==14,TEXT("legacy save"));
        Test(Minutes==Dusk,TEXT("legacy dusk"));
        Slider(4,20);Shot(TEXT("Home.png"));break;
    case 1:
        if(Restart){
            Slider(0,7);
            for(auto& S:Sounds)Test(!S.C->IsPlaying(),TEXT("dry volume"));
            SetRain(LastRain);ToggleLights();
            Test(Rain==600 && Levels[4]==8 && !LightsOut && Mix(),TEXT("restore"));
            Shot(TEXT("Restored.png"));return true;
        }
        Choose(1);break;
    case 2:
        if(Restart){
            for(auto& S:Sounds)Test(S.C->IsPlaying(),TEXT("running loop"));
            ResetDefaults();
            Test(Minutes==Dusk,TEXT("time reset"));
            Test(!LightsOut&&Rain==1000&&Seat==0&&Levels[4]==20&&Levels[1]==20&&Levels[2]==20,TEXT("reset"));
            Exit();return true;
        }
        Shot(TEXT("Window.png"));break;
    case 3: Shot(TEXT("Gust.png"));break;
    case 4:
        Place(FVector2D(-31,60),34);
        Camera->SetRelativeLocationAndRotation(FVector(0,0,133),FRotator(-17,0,0));break;
    case 5: Shot(TEXT("Garden.png"));break;
    case 6: Choose(2);break;
    case 7: Shot(TEXT("Pillow.png"));break;
    case 8:
        Choose(0);SetRain(637);Save();Load();
        Test(LeafExposure>0.f,TEXT("leaf water accumulates"));
        Test(Rain==637&&LastRain==637,TEXT("fine drag"));
        {
            const float Prior=LeafExposure;
            SetRain(600);
            Test(LeafExposure==Prior,TEXT("leaf clock continuous on drag"));
        }
        for(int I=0;I<=3;I++){
            for(int J=1;J<=3;J++)Slider(J,J==I?20:0);
            Test(Mix()&&Rain==600,TEXT("solo and mute"));
        }
        Slider(1,5);Slider(2,0);Slider(3,15);Slider(4,8);
        ShowPanel(true);break;
    case 9:Shot(TEXT("Controls.png"));break;
    case 10:{
        ShowPanel(false);ToggleLights();
        for(auto& L:Lights)Test(L.C->Intensity==0.f,TEXT("lights out"));
        ToggleLights();Slider(4,20);Slider(4,20);
        for(auto& L:Lights)Test(L.C->Intensity==L.Base,TEXT("restore light"));
        Slider(4,8);ToggleLights();
        SetHour(-15);
        Test(Minutes==0,TEXT("midnight endpoint"));
        const float SkyAtNight=Films[0].Mat->K2_GetVectorParameterValue("ForestSky").G;
        SetHour(720);
        Test(Films[0].Mat->K2_GetVectorParameterValue("ForestSky").G>5.f*SkyAtNight,TEXT("forest responds to noon"));
        Test(LightsOut && Levels[4]==8 && Rain==600,TEXT("time independent of lamps and rain"));
        for(auto& F:Films)if(F.bLeaf)Test(F.Mat->K2_GetScalarParameterValue("WindowPower")==0.f,TEXT("no leaf spill"));
        SetHour(1440);
        Test(Minutes==1435,TEXT("end of day"));
        SetHour(Dusk);SetRain(0);Save();break;
    }
    case 11:Shot(TEXT("Drain.png"));break;
    case 12:
        {
            const float Prior=LeafExposure;
            SetRain(1000);
            Test(LeafExposure==Prior,TEXT("leaf clock paused while dry"));
        }
        Slider(4,20);Place(FVector2D(-196,-55),7);
        Camera->SetRelativeLocationAndRotation(FVector(0,0,80),FRotator(-41,0,0));break;
    case 13:Shot(TEXT("Tea.png"));break;
    case 14:ToggleLights();break;
    case 15:Shot(TEXT("TeaDark.png"));break;
    case 16:Choose(0);SetRain(600);Slider(4,8);ToggleLights();SetRain(0);SetHour(370);Save();Exit();break;
    }
    return true;
}
#endif
