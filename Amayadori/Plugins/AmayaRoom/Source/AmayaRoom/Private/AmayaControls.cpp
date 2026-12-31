#include "AmayaControls.h"
#include "Components/StaticMeshComponent.h"
#include "UObject/ConstructorHelpers.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/WidgetComponent.h"
#include "Engine/LocalPlayer.h"
#include "Engine/StaticMesh.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "EnhancedInputSubsystems.h"
#include "EnhancedPlayerInput.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "MotionControllerComponent.h"
#include "IXRTrackingSystem.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/App.h"
#include "Sound/SoundBase.h"

namespace Amaya {
struct FSeat { double X,Y,Z,Pitch,Yaw,ExitX,ExitY; };
struct FZone {
    double X0,Y0,X1,Y1,Top;
    bool Contains(FVector2D P,double R) const { return P.X>=X0-R && P.X<=X1+R && P.Y>=Y0-R && P.Y<=Y1+R; }
};
#include "RoomData.inl"
bool Free(FVector2D P,double R) {
    if (P.ContainsNaN() || !FloorBox.Contains(P,-R)) return false;
    for(auto& Z:Zones) if(Z.Contains(P,R))return false;
    return true;
}
FString File() {
#if WITH_EDITOR
    if(FParse::Param(FCommandLine::Get(),TEXT("AmayaReview")))
        return FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Weather11/Test.ini"));
#endif
    return FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("AmayadoriSettings.ini"));}
constexpr const TCHAR* Items[]={TEXT("Master"),TEXT("Roof"),TEXT("Forest"),TEXT("Runoff"),TEXT("Lanterns")};
inline FVector2D Slide(FVector2D From,FVector2D Delta)
{
    if (!Free(From,Radius) || Delta.ContainsNaN()) return From;
    // At most 0.8 cm per substep. Test both axes when meeting a corner.
    const int32 N=FMath::Max(1,FMath::CeilToInt(Delta.Size()/.8));
    const FVector2D D=Delta/N;
    for (int32 I=0; I<N; ++I)
    {
        if (Free(From+D,Radius)) { From+=D; continue; }
        const FVector2D X(D.X,0),Y(0,D.Y);
        if (Free(From+X,Radius)) From+=X;
        if (Free(From+Y,Radius)) From+=Y;
    }
    return From;
}
enum class EPad : uint8 { Idle, Aim, Next, Home, Left, Right, Ignore };
inline EPad Gesture(FVector2D D)
{
    if (D.Size()<.36) return EPad::Next;
    if (D.Y>.45 && D.Y>=FMath::Abs(D.X)) return EPad::Aim;
    if (D.Y<-.45 && -D.Y>=FMath::Abs(D.X)) return EPad::Home;
    if (FMath::Abs(D.X)>.45) return D.X<0 ? EPad::Left : EPad::Right;
    return EPad::Ignore;
}
// Intersect a short ballistic arc with the visible surfaces, including low props.
struct FArc
{
    TArray<FVector,TInlineAllocator<82>> Path;
    bool Valid=false;
    void Trace(FVector Start,FVector Forward)
    {
        Path.Reset();Valid=false;
        Path.Add(Start);
        for (int32 I=1; I<=80; ++I)
        {
            const double T=I*.014;
            FVector V=Start+Forward*(460.*T)-FVector(0,0,490.*T*T);
            const FVector2D P(V);
            bool Hit=!FloorBox.Contains(P,0) || V.Z>FloorBox.Top;
            for (const FZone& Z: Zones)
                if (V.Z<=Z.Top && Z.Contains(P,0)) {Hit=true;break;}
            if (!Hit && V.Z<=0.)
            {
                const FVector Prev=Path.Last();
                const double A=FMath::Clamp((Prev.Z-0.)/FMath::Max(.01,Prev.Z-V.Z),0.,1.);
                V=FMath::Lerp(Prev,V,A);
                V.Z=0.;
                Valid=Free(FVector2D(V),Radius);Hit=true;
            }
            Path.Add(V);
            if (Hit) break;
        }
    }
};
}


AAmayaMode::AAmayaMode(){DefaultPawnClass=AAmayaPawn::StaticClass();}
AAmayaPawn::AAmayaPawn(){
    PrimaryActorTick.bCanEverTick=true;
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Floor")));
    Camera=CreateDefaultSubobject<UCameraComponent>(TEXT("Eyes"));
    Camera->SetupAttachment(RootComponent); Camera->bUsePawnControlRotation=false;
    Pointer=CreateDefaultSubobject<UMotionControllerComponent>(TEXT("RightAim"));
    LeftAim=CreateDefaultSubobject<UMotionControllerComponent>(TEXT("LeftAim"));
    auto* Left=CreateDefaultSubobject<UMotionControllerComponent>(TEXT("LeftGrip"));
    auto* Right=CreateDefaultSubobject<UMotionControllerComponent>(TEXT("RightGrip"));
    for(auto* C:{Pointer.Get(),LeftAim.Get(),Left,Right}){
        C->SetupAttachment(RootComponent);
        C->SetTrackingMotionSource(C->GetFName());
    }
    // Native OpenXR grip-space mesh. The separate aim poses still drive both rays.
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Vive(TEXT("/OpenXR/Devices/HTCVive/HTCViveController.HTCViveController"));
    LeftWand=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("LeftWand"));
    RightWand=CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RightWand"));
    LeftWand->SetupAttachment(Left);
    RightWand->SetupAttachment(Right);
    for(auto* Wand:{LeftWand.Get(),RightWand.Get()}){
        Wand->SetStaticMesh(Vive.Object);
        Wand->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Wand->SetGenerateOverlapEvents(false);
        Wand->SetCanEverAffectNavigation(false);
        Wand->SetCastShadow(false);
        Wand->SetVisibility(false);
    }
}
void AAmayaPawn::Load(){
    FConfigFile Config;
    Config.Read(Amaya::File());
    auto Read=[&](const TCHAR* K,int V,int Hi){int N=V; Config.GetInt(TEXT("Room"),K,N);return FMath::Clamp(N,0,Hi);};
    const int Legacy=50*Read(TEXT("RainSteps"),20,20);
    const int Level=Read(TEXT("RainPermille"),Legacy,1000);
    Rain=Read(TEXT("Rain"),Level>0,1)?Level:0;
    LastRain=Rain?Rain:Read(TEXT("LastRainPermille"),50*Read(TEXT("LastRainSteps"),Legacy/50,20),1000);
    if(!LastRain)LastRain=1000;
    LightsOut=Read(TEXT("LightsOut"),0,1)!=0;
    Minutes=Read(TEXT("TimeOfDayMinutes"),Dusk,1435);
    for(int i=0;i<5;++i) Levels[i]=Read(Amaya::Items[i],20,i==4?30:20);
    Seat=0; Mode=Read(TEXT("Movement"),0,2);
    Speed=Read(TEXT("Speed"),1,2);Turn=Read(TEXT("Turn"),1,2);
}
void AAmayaPawn::Save(){
    FConfigFile Config;
    auto Write=[&](const TCHAR* K,int N){Config.SetString(TEXT("Room"),K,*FString::FromInt(N));};
    Write(TEXT("Rain"),Rain>0?1:0);
    Write(TEXT("RainSteps"),Rain?FMath::Max(1,(Rain+25)/50):0);
    Write(TEXT("LastRainSteps"),FMath::Max(1,(LastRain+25)/50));
    Write(TEXT("RainPermille"),Rain);Write(TEXT("LastRainPermille"),LastRain);
    Write(TEXT("LightsOut"),LightsOut);
    Write(TEXT("TimeOfDayMinutes"),Minutes);
    for(int i=0;i<5;++i)Write(Amaya::Items[i],Levels[i]);
    Write(TEXT("Movement"),Mode);Write(TEXT("Speed"),Speed);Write(TEXT("Turn"),Turn);
    const FString Path=Amaya::File();
    Dirty=!(Config.Write(Path+TEXT(".tmp")) && IFileManager::Get().Move(*Path,*(Path+TEXT(".tmp")),true));
    SaveAt=GetWorld()->GetTimeSeconds()+2;
    if(Dirty)UE_LOG(LogTemp,Warning,TEXT("Amayadori settings save failed: %s"),*Path);
}
void AAmayaPawn::Changed(){Dirty=true; SaveAt=GetWorld()->GetTimeSeconds()+.3; Redraw();}
void AAmayaPawn::EndPlay(const EEndPlayReason::Type Reason){
    ReleasePillows();
    if(Supports.IsValid())Supports->Destroy();
    if(Dirty)Save();
    Super::EndPlay(Reason);
}
void AAmayaPawn::ApplyLevels(){
    for(auto& S:Sounds)if(auto* C=S.C.Get())C->SetVolumeMultiplier(S.Base*Levels[0]*Levels[S.Index]/400.f);
    const float Bright=LightsOut?0.f:Levels[4]/20.f;
    for(auto& L:Lights)if(auto* C=L.C.Get())C->SetIntensity(L.Base*Bright);
    for(auto& L:Lamps)if(auto* M=L.Get())M->SetScalarParameterValue(TEXT("Lanterns"),Bright);
    ApplySpill(Bright);
}
void AAmayaPawn::ApplySpill(float Bright){
    for(auto& F:Films)if(F.bLeaf)if(auto* M=F.Mat.Get())M->SetScalarParameterValue(TEXT("WindowPower"),Bright);
    for(auto& R:RainMats)if(auto* M=R.Get())M->SetScalarParameterValue(TEXT("WindowPower"),Bright);
}
void AAmayaPawn::SetHour(int Value){
    Value=FMath::Clamp(Value,0,1435);
    if(Value==Minutes)return;
    Minutes=Value;
    ApplyDaylight();Changed();
}
void AAmayaPawn::ApplyDaylight(){
    // Overcast art direction. The scene stays at the selected local time.
    // Scale the authored sky fill in linear space, keeping lamp emission independent.
    struct FKeyLight {float Hour; FLinearColor Sky; float Pitch,Yaw;};
    static const FKeyLight Keys[]={
        {0,   {.118f,.198f,.315f},-38,170},
        {4.5f,{.153f,.235f,.35f},-32,194},
        {6,   {.48f,.46f,.59f},-21,218},
        {7.5f,{1.52f,1.17f,1.06f},-29,211},
        {12,  {2.92f,2.07f,1.78f},-64,174},
        {16,  {2.26f,1.61f,1.29f},-48,151},
        {17.75f,{1.51f,.96f,.75f},-30,135},
        {18.75f,{.36f,.46f,.61f},-28,127},
        {20,  {.18f,.267f,.393f},-32,138},
        {24,  {.118f,.198f,.315f},-38,170}};
    const float Hour=Minutes/60.f;
    int I=1;
    while(Hour>Keys[I].Hour)++I;
    const auto& A=Keys[I-1];const auto& B=Keys[I];
    const float W=FMath::SmoothStep(A.Hour,B.Hour,Hour);
    const FLinearColor Sky=FMath::Lerp(A.Sky,B.Sky,W);
    for(const auto& Source:DaySources)if(auto* L=Source.C.Get()){
        const FLinearColor C=Sky*Source.Color;
        const float Peak=FMath::Max3(C.R,C.G,C.B);
        L->SetIntensity(Source.Base*Peak);
        L->SetLightColor(FLinearColor(C.R/Peak,C.G/Peak,C.B/Peak));
        if(auto* Sun=Cast<UDirectionalLightComponent>(L))
            Sun->SetWorldRotation(FRotator(FMath::Lerp(A.Pitch,B.Pitch,W),FMath::Lerp(A.Yaw,B.Yaw,W),0));
    }
    if(auto* Fog=Mist.Get())Fog->SetFogInscatteringColor(MistBase*Sky);
    for(auto& F:Films)if(auto* M=F.Mat.Get())M->SetVectorParameterValue(TEXT("ForestSky"),Sky);
    for(auto& R:RainMats)if(auto* M=R.Get())M->SetVectorParameterValue(TEXT("ForestSky"),Sky);
    for(auto& H:Horizon)if(auto* M=H.Get())M->SetVectorParameterValue(TEXT("ForestSky"),Sky);
}
void AAmayaPawn::ToggleLights(){
    LightsOut=!LightsOut;ApplyLevels();Changed();
}
void AAmayaPawn::SetRain(int Value){
    const int Next=FMath::Clamp(Value,0,1000);
    if(Next==Rain)return;
    Rain=Next;
    if(Rain)LastRain=Rain;
    ApplyRain();Changed();
}
void AAmayaPawn::ApplyRain(bool Initial){
    // Preserve the last density while drops already on the roof and glass drain.
    const float Density=LastRain/1000.f;
    const float Gain=Rain?FMath::Pow(Density,.72f):.00001f;
    const float Now=GetWorld()->GetTimeSeconds();
    for(auto& Ref:RainMats)if(auto* M=Ref.Get()){
        M->SetScalarParameterValue(TEXT("RainDensity"),Density);
        M->SetScalarParameterValue(TEXT("DryStart"),!Rain && Initial?1.f:0.f);
        M->SetScalarParameterValue(TEXT("StopAt"),Rain?-1.f:Now);
    }
    // Integrate only at transitions. Materials advance the clock between changes.
    if(Initial)LeafExposure=0.f;
    else if(!Films.IsEmpty())LeafExposure+=Films[0].Goal*FMath::Max(0.f,Now-Films[0].Epoch);
    for(auto& F:Films)if(auto* M=F.Mat.Get()){
        // Sample the prior curve when interrupted, including consecutive drag events.
        float Tau=F.Goal>F.Initial?F.Absorb:F.Drain;
        F.Initial=Initial?Rain/1000.f:F.Goal+(F.Initial-F.Goal)*FMath::Exp(-(Now-F.Epoch)/Tau);
        F.Goal=Rain/1000.f;
        F.Epoch=Now;
        M->SetScalarParameterValue(TEXT("FilmFrom"),F.Initial);
        M->SetScalarParameterValue(TEXT("FilmTo"),F.Goal);
        M->SetScalarParameterValue(TEXT("FilmAt"),Now);
        if(F.bLeaf){
            M->SetScalarParameterValue(TEXT("LeafExposure"),LeafExposure);
            M->SetScalarParameterValue(TEXT("LeafRate"),Density);
        }
    }
    for(auto& S:Sounds)if(auto* C=S.C.Get()){
        if(!Rain && Initial){C->Stop();continue;}
        if(Rain && !C->IsPlaying())C->FadeIn(.45f,Gain);
        else if(C->IsPlaying())C->AdjustVolume(Rain?.45f:S.Tail,Gain);
    }
}
void AAmayaPawn::InitRoom(APlayerController* PC){
    SetupLounge();
    Load();
    PC->bAutoManageActiveCameraTarget=false;
    PC->SetViewTarget(this);
    TMap<UMaterialInterface*,UMaterialInstanceDynamic*> Shared;
    for(TActorIterator<AActor> It(GetWorld());It;++It){
        if(It->GetClass()->GetName()==TEXT("BP_Rain_C")||It->GetClass()->GetName()==TEXT("BP_SeatViews_C")) It->DisableInput(PC);
        if(auto* C=It->FindComponentByClass<UAudioComponent>()){
            if(auto* Sound=C->GetSound()){
                const FName N=Sound->GetFName();
                int Index=N=="A_CanopyRain"?1:(N=="A_BasinRain"||N=="A_RainExterior"?2:3);
                // The sheltered bed lingers as the last cedar drops land.
                const float Tail=Index==1?.32f:Index==2?(N=="A_BasinRain"?3.3f:1.1f):1.5f;
                if(Index!=3 || N=="A_EaveWest" || N=="A_EaveEast" || N=="A_RunoffWest")
                    Sounds.Add({C,C->VolumeMultiplier,Index,Tail});
            }
        }
        if(It->ActorHasTag(TEXT("AmayaLantern")))if(auto* L=It->FindComponentByClass<UPointLightComponent>())Lights.Add({L,L->Intensity});
        if(It->ActorHasTag(TEXT("AmayaDaylight"))){
            if(auto* L=It->FindComponentByClass<ULightComponent>())DaySources.Add({L,L->Intensity,L->GetLightColor()});
            if(auto* Fog=It->FindComponentByClass<UExponentialHeightFogComponent>()){
                Mist=Fog;MistBase=Fog->FogInscatteringLuminance;
            }
        }
        auto* C=It->FindComponentByClass<UStaticMeshComponent>();
        if(!C || !C->GetStaticMesh() || !C->GetMaterial(0))continue;
        const FName N=C->GetMaterial(0)->GetFName();
        if(N=="M_Sky" || N=="M_WetRidge")if(auto* M=C->CreateDynamicMaterialInstance(0))Horizon.Add(M);
        const bool Wet=N=="M_PaneRain" || N=="M_ForestRain" || N=="M_Cascade";
        const bool Lit=N=="M_ReadLamp" || N=="M_ReadWashi" || N=="M_ReadShoji" || N=="M_WindowGlass" || N=="M_ReadTea" || N=="M_ReadPot" || N=="M_ReadMetal";
        const bool Ground=N=="M_WetForest" || N=="M_WetBog" || N=="M_WetLeaves";
        const bool Near=N=="M_Fern" || N=="M_Shrub" || N=="M_WetSaplings";
        if(Ground || Near || N=="M_WetSprays" || N=="M_WetUnderwood" || N=="M_WetCanopy"){
            // One instance per parent, including all 482 individually placed plants.
            auto* Parent=C->GetMaterial(0);
            if(auto** Existing=Shared.Find(Parent))C->SetMaterial(0,*Existing);
            else if(auto* Film=C->CreateDynamicMaterialInstance(0)){
                Shared.Add(Parent,Film);
                Films.Add({Film,Ground?9.f:Near?1.85f:3.f,Ground?48.f:Near?12.f:17.f,Near||N=="M_WetUnderwood"});
            }
        }
        if(Wet||Lit)if(auto* M=C->CreateDynamicMaterialInstance(0)){
            if(Wet) RainMats.Add(M);
            if(Lit) Lamps.Add(M);
        }
    }
    for(auto* N:{TEXT("Left2D"),TEXT("Right2D"),TEXT("LeftClick"),TEXT("RightClick"),TEXT("LeftHold"),TEXT("RightHold"),TEXT("LeftMenu"),TEXT("RightMenu")})
        Actions.Add(LoadObject<UInputAction>(nullptr,*(FString(TEXT("/Game/Retreat/Movement/IA_Terrace"))+N)));
    auto* Context=LoadObject<UInputMappingContext>(nullptr,TEXT("/Game/Retreat/Movement/IMC_Terrace"));
    if(auto* LS=ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()))if(Context)LS->AddMappingContext(Context,50);
    Good=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Retreat/Movement/M_Landing"));
    Bad=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Retreat/Movement/M_Blocked"));
    Trail=NewObject<UInstancedStaticMeshComponent>(this);
    Trail->SetMobility(EComponentMobility::Movable);
    Trail->SetAbsolute(true,true,true);
    Trail->SetStaticMesh(LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube")));
    Trail->SetCastShadow(false);Trail->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Trail->SetCanEverAffectNavigation(false);Trail->SetVisibility(false);Trail->RegisterComponent();
    ApplyDaylight();ApplyLevels();ApplyRain(true);Choose(Seat);Ready=true;
    UE_LOG(LogTemp,Display,TEXT("Amayadori ready: seat %d, rain %.1f%%, %d sounds, %d lights, %d shaders, %d weather, %d films"),
        Seat,Rain*.1,Sounds.Num(),Lights.Num(),Lamps.Num(),RainMats.Num(),Films.Num());
}
void AAmayaPawn::Preview(float Seconds)
{
    CanLand=false;
    if (!Pointer->IsTracked())
    {
        Trail->SetVisibility(false);
        return;
    }
    const FVector Origin=Pointer->GetComponentLocation();
    const FVector Direction=Pointer->GetForwardVector();
    // Restart on each press, tracking recovery, hitch or discontinuity. Filter the
    // ray, never the impact. Every shown point must come from the same trace.
    const double Travel=(Origin-StableOrigin).Size();
    const double AimTurn=(Direction-StableDirection).Size();
    if (!Trail->IsVisible() || Seconds<=0.f || Seconds>.10f || Travel>12. || AimTurn>.18)
    {
        StableOrigin=Origin;
        StableDirection=Direction;
    }
    else
    {
        // Exponential response in seconds. Near rest, damp hand tremor;
        // deliberate wrist movement rapidly shortens the time constant.
        auto Response=[Seconds](double Amount)
        {
            const double T=FMath::Lerp(.055,.008,FMath::Clamp(Amount,0.,1.));
            return 1.-FMath::Exp(-double(Seconds)/T);
        };
        StableOrigin=FMath::Lerp(StableOrigin,Origin,Response((Travel-.25)/2.));
        StableDirection=FMath::Lerp(StableDirection,Direction,Response((AimTurn-.004)/.033)).GetSafeNormal();
    }
    Amaya::FArc Arc;
    Arc.Trace(StableOrigin,StableDirection);
    CanLand=Arc.Valid;
    UE_LOG(LogTemp,VeryVerbose,TEXT("Aim from %s to %s valid %d"),*Arc.Path[0].ToString(),*Arc.Path.Last().ToString(),int(CanLand));
    Landing=FVector2D(Arc.Path.Last());
    TArray<FTransform> Parts;
    Parts.Reserve(Arc.Path.Num()+32);
    auto Segment=[&](FVector Start,FVector End,double Width)
    {
        const FVector D=End-Start;
        Parts.Emplace(D.Rotation(),(Start+End)*.5,FVector(D.Size()+.06,Width,Width)*.01);
    };
    const FVector EyesAt=Camera->GetComponentLocation();
    for (int32 I=1;I<Arc.Path.Num();++I)
    {
        const double Distance=(Arc.Path[I]-EyesAt).Size();
        Segment(Arc.Path[I-1],Arc.Path[I],FMath::Clamp(.70+.0028*Distance,.82,1.95));
    }
    const FVector Hit=Arc.Path.Last()+FVector(0,0,1.6);
    if (CanLand)
    {
        for (int32 I=0;I<32;++I)
        {
            FVector A=Hit+FVector(12,0,0).RotateAngleAxis(11.25*I,FVector::UpVector);
            FVector B=Hit+FVector(12,0,0).RotateAngleAxis(11.25*(I+1),FVector::UpVector);
            A.Z=1.6;B.Z=1.6;
            Segment(A,B,1.85);
        }
    }
    else
    {
        Segment(Hit-FVector(5,5,0),Hit+FVector(5,5,0),1.85);
        Segment(Hit-FVector(5,-5,0),Hit+FVector(5,-5,0),1.85);
    }
    Trail->SetMaterial(0,CanLand ? Good : Bad);
    if (Trail->GetInstanceCount()!=Parts.Num()) {Trail->ClearInstances();Trail->AddInstances(Parts,false,false,false);}
    else Trail->BatchUpdateInstancesTransforms(0,Parts,false,true,true);
    Trail->SetVisibility(true);
}
FVector2D AAmayaPawn::Eyes()const{return FVector2D(Camera->GetComponentLocation());}
void AAmayaPawn::Place(FVector2D P,double Angle){
    if(FMath::Abs(Angle)>10. || FVector2D::Distance(P,Eyes())>20.)ReleasePillows();
    Align=0;MonitorUntil=0.;
    FVector2D Offset=Eyes()-FVector2D(GetActorLocation());
    FRotator R=GetActorRotation();R.Yaw+=Angle;
    SetActorLocationAndRotation(FVector(P-Offset.GetRotated(Angle),Lift),R,false,nullptr,ETeleportType::TeleportPhysics);
}
// Use a single tracking-space sample. The camera component can still contain
// the editor or previous frame's transform on the first VR Preview ticks.
void AAmayaPawn::PlaceTracked(const FVector& Head,double Heading){
    const auto& S=Amaya::Seats[Seat];
    const FRotator Facing(0.,S.Yaw-Heading,0.);
    Lift=Head.Z<75. || Head.Z>230. ? S.Z-Head.Z : 0.;
    const FVector2D Origin=Anchor-FVector2D(Facing.RotateVector(Head));
    SetActorLocationAndRotation(FVector(Origin,Lift),Facing,false,nullptr,ETeleportType::TeleportPhysics);
    const FVector Eye=GetActorTransform().TransformPosition(Head);
    UE_LOG(LogTemp,Display,TEXT("Amayadori seat %d aligned. Raw %s, eye %s, yaw %.1f"),Seat,*Head.ToString(),*Eye.ToString(),Heading+Facing.Yaw);
}
void AAmayaPawn::AlignStart(){
    if(!Align && MonitorUntil<=0.)return;
    FQuat Orientation;
    FVector Head;
    if(!GEngine->XRSystem->GetCurrentPose(IXRTrackingSystem::HMDDeviceId,Orientation,Head)
        || Head.ContainsNaN() || Orientation.ContainsNaN() || Orientation.GetUpVector().Z<.55){
        if(Align)Align=6;
        return;
    }
    const double Now=GetWorld()->GetTimeSeconds();
    // A new tracking origin may supersede the initial identity pose. A normal
    // lean never pulls the seat along with it. Any movement command ends monitoring.
    if(!Align){
        if(Now>MonitorUntil){MonitorUntil=0.;return;}
        if(FVector::DistSquared(Head,PreviousHead)>40.*40.)Align=6;
    }
    PreviousHead=Head;
    if(Align && --Align==0){
        PlaceTracked(Head,Orientation.Rotator().Yaw);
        MonitorUntil=Now+3.;
    }
}
void AAmayaPawn::Choose(int I){
    Align=0;
    MonitorUntil=0.;
    Lift=0.;
    ReleasePillows();
    CancelMotion();
    const auto& S=Amaya::Seats[I];
    if(Seat!=I){Seat=I;Redraw();}
    Seated=true;Anchor={S.X,S.Y};
    if(Stereo){
        FQuat Q;
        FVector H;
        if(GEngine->XRSystem->GetCurrentPose(IXRTrackingSystem::HMDDeviceId,Q,H)
            && !Q.ContainsNaN() && !H.ContainsNaN()){
            PlaceTracked(H,Q.Rotator().Yaw);
            return;
        }
    }
    if(!Stereo)Camera->SetRelativeLocationAndRotation(FVector(0,0,S.Z),FRotator(S.Pitch,0,0));
    Place(Anchor,S.Yaw-Camera->GetComponentRotation().Yaw);
    if(Stereo)Align=6;
}
void AAmayaPawn::Glide(FVector2D Axis,float Dt){
    if(Mode==2 || Axis.Size()<.26)return;
    if(Seated){
        auto& S=Amaya::Seats[Seat];
        FVector2D Exit(S.ExitX,S.ExitY);
        if(!Amaya::Free(Exit,Amaya::Radius))return;
        Seated=false;Anchor=Exit;
        if(!Stereo) Camera->SetRelativeLocation(FVector(0,0,155));
        Place(Anchor,0);return;
    }
    const FVector2D Head=Eyes();
    FVector2D Start=Amaya::Slide(Anchor,Head-Anchor);
    auto Dir=FVector2D(Axis.Y,Axis.X).GetSafeNormal().GetRotated(Camera->GetComponentRotation().Yaw);
    const double Rate=(Speed==0?32.:Speed==1?56.:86.)*FMath::Clamp((Axis.Size()-.26)/.74,0.,1.);
    Anchor=Amaya::Slide(Start,Dir*(Rate*FMath::Min(Dt,.05f)));
    Place(Head+(Anchor-Start),0);
}
void AAmayaPawn::CancelMotion(){
    Aiming=CanLand=false;
    if(Trail)Trail->SetVisibility(false);
}
#if WITH_EDITOR
// Exercise tracking-space placement and inspect controller scale without a headset.
static TAutoConsoleVariable<int32> CVarReviewWands(TEXT("amaya.ReviewWands"),0,TEXT("Preview Vive grip poses in desktop PIE"));
#endif
void AAmayaPawn::Tick(float Dt){
    Super::Tick(Dt);
    auto* PC=Cast<APlayerController>(GetController());
    if(!PC||!PC->IsLocalController()||!PC->PlayerInput){
        LeftWand->SetVisibility(false);RightWand->SetVisibility(false);
        ReleasePillows();return;
    }
    const bool XR=GEngine && GEngine->XRSystem.IsValid() && GEngine->IsStereoscopic3D();
    if(!Ready||XR!=Stereo){
        Stereo=XR;Camera->bLockToHmd=Stereo;
        if(!Ready)InitRoom(PC);else Choose(Seat);
        Align=Stereo?6:0;
    }
#if WITH_EDITOR
    if(!Stereo && FParse::Param(FCommandLine::Get(),TEXT("AmayaReview")) && Review(Dt))return;
#endif
    if(Dirty&&GetWorld()->GetTimeSeconds()>=SaveAt)Save();
    if(Confirm&&GetWorld()->GetTimeSeconds()>ConfirmUntil){Confirm=false;Redraw();}
    const bool Lost=Stereo && ((FApp::UseVRFocus()&&!FApp::HasVRFocus())||!GEngine->XRSystem->HasValidTrackingPosition());
    LeftWand->SetVisibility(Stereo&&!Lost&&Grips[0].Wand.IsValid()&&Grips[0].Wand->IsTracked());
    RightWand->SetVisibility(Stereo&&!Lost&&Grips[1].Wand.IsValid()&&Grips[1].Wand->IsTracked());
#if WITH_EDITOR
    if(!Stereo && CVarReviewWands.GetValueOnGameThread()){
        if(CVarReviewWands.GetValueOnGameThread()==2){
            CVarReviewWands.AsVariable()->Set(1,ECVF_SetByConsole);
            bool GoodPose=true;
            for(const FVector& Head:{FVector(167,-63,122),FVector(-108,213,0),FVector(0,0,163)}){
                PlaceTracked(Head,117.);
                const auto Eye=GetActorTransform().TransformPosition(Head);
                GoodPose &= FVector2D::Distance(FVector2D(Eye),Anchor)<.01
                    && FMath::Abs(FRotator::NormalizeAxis(GetActorRotation().Yaw+117.-Amaya::Seats[Seat].Yaw))<.01
                    && FMath::Abs(Eye.Z-(Head.Z<75.?Amaya::Seats[Seat].Z:Head.Z))<.01;
            }
            Choose(Seat);
            UE_LOG(LogTemp,Display,TEXT("Amayadori origin test %s"),GoodPose?TEXT("PASS"):TEXT("FAIL"));
        }
        for(int I=0;I<2;++I) if(auto* ControllerPose=Grips[I].Wand.Get()){
            const double Sign=I?1.:-1.;
            ControllerPose->SetRelativeLocationAndRotation(FVector(50,Sign*19,101),FRotator(8,-Sign*12,0));
            (I?RightWand:LeftWand)->SetVisibility(true);
        }
    }
#endif
    if(Lost || (!Stereo && !FApp::HasFocus())){
        if(Align)Align=6;
        ReleasePillows();CancelMotion();if(Open)ShowPanel(false);LostFocus=true;return;
    }
    if(Stereo)AlignStart();
    auto* Input=Cast<UEnhancedPlayerInput>(PC->PlayerInput);
    auto Down=[&](int i){return Input&&Actions[i]&&Input->GetActionValue(Actions[i]).Get<bool>();};
    auto Axis=[&](int i){return Input&&Actions[i]?Input->GetActionValue(Actions[i]).Get<FVector2D>():FVector2D::ZeroVector;};
    auto Just=[&](FKey K){return PC->WasInputKeyJustPressed(K);};
    auto Held=[&](FKey K){return PC->IsInputKeyDown(K);};
    const bool Click=Down(3);
    if(LostFocus){
        for(int i=2;i<=7;i++)if(Down(i))return;
        if(Held(EKeys::W)||Held(EKeys::A)||Held(EKeys::S)||Held(EKeys::D)||Held(EKeys::LeftMouseButton)||Held(EKeys::M))return;
        LostFocus=HeldClick=false;return;
    }
    if(!Down(2))BlockGlide=false;
    else if(Open || !LeftAim->IsTracked())BlockGlide=true;
    if(PanelInput(PC,Down(6),Down(7),Down(4),Down(5))){ReleasePillows();HeldClick=Click;return;}
#if WITH_EDITOR
    if(TestPillows())return;
#endif
    if(Just(EKeys::P))ResetPillows();
    for(int I=0;I<2;++I){
        auto& G=Grips[I];
        auto* Wand=G.Wand.Get();
        Grip(G,Down(4+I),Stereo&&Wand&&Wand->IsTracked(),Wand?Wand->GetComponentTransform():FTransform::Identity);
    }
    if(Just(EKeys::N))ToggleLights();
    if(Just(EKeys::R))SetRain(Rain?0:LastRain);
    for(int i=0;i<3;i++)if(Just(i==0?EKeys::Five:i==1?EKeys::Six:EKeys::Seven))
        Slider(i+1,Levels[i+1]>5?5:20);
    if(Just(EKeys::Home)||Just(EKeys::One))Choose(0);
    else if(Just(EKeys::Two))Choose(1);
    else if(Just(EKeys::Three))Choose(2);
    else if(Just(EKeys::Four))Choose(3);
    else if(Just(EKeys::C))Choose((Seat+1)%4);
    else if(Just(EKeys::F))Choose(Seat);
    double Snap=Turn==0?15.:Turn==1?30.:45.;
    if(Just(EKeys::Q)||Just(EKeys::E))Place(Eyes(),Just(EKeys::Q)?-Snap:Snap);
    if(!Stereo){
        float X=0,Y=0;
        PC->GetInputMouseDelta(X,Y);
        const double Rate=75.*FMath::Min(Dt,.05f);
        double Yaw=.13*X+Rate*(int(Held(EKeys::Right))-int(Held(EKeys::Left)));
        double Pitch=.13*Y+Rate*(int(Held(EKeys::Up))-int(Held(EKeys::Down)));
        if(Yaw!=0.)Place(Eyes(),Yaw);
        if(Pitch!=0.){FRotator R=Camera->GetRelativeRotation();R.Pitch=FMath::Clamp(R.Pitch+Pitch,-82.,82.);Camera->SetRelativeRotation(R);}
    }
    if(Click&&!HeldClick&&Pointer->IsTracked()){
        using Amaya::EPad;
        EPad P=Amaya::Gesture(Axis(1));
        if(P==EPad::Aim && Mode!=1)Aiming=true;
        else if(P==EPad::Next)Choose((Seat+1)%4);
        else if(P==EPad::Home)Choose(0);
        else if(P==EPad::Left||P==EPad::Right)Place(Eyes(),P==EPad::Left?-Snap:Snap);
    }
    HeldClick=Click;
    if(Aiming){
        if(!Pointer->IsTracked()||Dt>.15f){CancelMotion();return;}
        if(Click){Preview(Dt);return;}
        if(CanLand&&Amaya::Free(Landing,Amaya::Radius)){
            Anchor=Landing;Seated=false;Place(Anchor,0);
        }
        CancelMotion();return;
    }
    FVector2D Keys(int(Held(EKeys::D))-int(Held(EKeys::A)),int(Held(EKeys::W))-int(Held(EKeys::S)));
    if(!Click)Glide(Keys.IsNearlyZero()?(Down(2)&&!BlockGlide?Axis(0):FVector2D::ZeroVector):Keys,Dt);
}
