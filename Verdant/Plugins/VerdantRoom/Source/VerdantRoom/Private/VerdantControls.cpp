#include "VerdantControls.h"
#include "UnrealClient.h"
#include "Components/StaticMeshComponent.h"
#include "UObject/ConstructorHelpers.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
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

namespace Verdant {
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
FString File() {return FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/(FParse::Param(FCommandLine::Get(),TEXT("VerdantReview"))?TEXT("VerdantReviewSettings.ini"):TEXT("VerdantSettings.ini")));}
constexpr const TCHAR* Items[]={TEXT("Master"),TEXT("Roof"),TEXT("Forest"),TEXT("Runoff"),TEXT("Lanterns"),TEXT("Waterfalls")};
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


AVerdantMode::AVerdantMode(){DefaultPawnClass=AVerdantPawn::StaticClass();}
AVerdantPawn::AVerdantPawn(){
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
void AVerdantPawn::Load(){
    FConfigFile Config;
    Config.Read(Verdant::File());
    auto Read=[&](const TCHAR* K,int V,int Hi){int N=V; Config.GetInt(TEXT("Room"),K,N);return FMath::Clamp(N,0,Hi);};
    // Keep keyboard increments at five percent. Pointer input is resolved to permille.
    const int Level=Read(TEXT("RainPermille"),1000,1000);
    Rain=Read(TEXT("Rain"),Level>0,1)?Level:0;
    LastRain=Rain?Rain:Read(TEXT("LastRainPermille"),Level,1000);
    if(!LastRain)LastRain=1000;
    Daylight=Read(TEXT("Daylight"),0,2);
    LightsOut=Read(TEXT("LightsOut"),0,1)!=0;
    for(int i=0;i<6;++i) Levels[i]=Read(Verdant::Items[i],20,i==4?30:20);
    Seat=0; Mode=Read(TEXT("Movement"),0,2);
    Speed=Read(TEXT("Speed"),1,2);Turn=Read(TEXT("Turn"),1,2);
}
void AVerdantPawn::Save(){
    FConfigFile Config;
    auto Write=[&](const TCHAR* K,int N){Config.SetString(TEXT("Room"),K,*FString::FromInt(N));};
    Write(TEXT("Rain"),Rain>0?1:0);
    Write(TEXT("RainPermille"),Rain);Write(TEXT("LastRainPermille"),LastRain);
    Write(TEXT("Daylight"),Daylight);
    Write(TEXT("LightsOut"),LightsOut);
    for(int i=0;i<6;++i)Write(Verdant::Items[i],Levels[i]);
    Write(TEXT("Movement"),Mode);Write(TEXT("Speed"),Speed);Write(TEXT("Turn"),Turn);
    const FString Path=Verdant::File();
    Dirty=!(Config.Write(Path+TEXT(".tmp")) && IFileManager::Get().Move(*Path,*(Path+TEXT(".tmp")),true));
    SaveAt=GetWorld()->GetTimeSeconds()+2;
    if(Dirty)UE_LOG(LogTemp,Warning,TEXT("Verdant settings save failed: %s"),*Path);
}
void AVerdantPawn::Changed(){Dirty=true; SaveAt=GetWorld()->GetTimeSeconds()+.3; Redraw();}
void AVerdantPawn::EndPlay(const EEndPlayReason::Type Reason){
    ReleasePillows();
    if(Supports.IsValid())Supports->Destroy();
    if(Dirty)Save();
    Super::EndPlay(Reason);
}
void AVerdantPawn::ApplyLevels(){
    for(auto& S:Sounds)if(auto* C=S.C.Get())C->SetVolumeMultiplier(S.Base*Levels[0]*Levels[S.Index]/400.f);
    const float Bright=LightsOut?0.f:Levels[4]/20.f;
    for(auto& L:Lights)if(auto* C=L.C.Get())C->SetIntensity(L.Base*Bright);
    for(auto& L:Lamps)if(auto* M=L.Get())M->SetScalarParameterValue(TEXT("Lanterns"),Bright);
}
void AVerdantPawn::ApplyDaylight(){
    // LS_Daylight owns intensity. Keep the 113-second cloud shadows in motion.
    const float Sun=Daylight==2?1.f:Daylight==1?.44f:0.f;
    for(auto& S:SkyLights)if(auto* C=S.C.Get())
        C->SetLightColor(FMath::Lerp(S.Color,FLinearColor(1.f,.956f,.862f),Sun));
    if(auto* C=Fog.Get())C->SetFogInscatteringColor(FMath::Lerp(FogBase,FLinearColor(.36f,.493f,.51f),Sun));
    for(auto& Ref:Exteriors)if(auto* M=Ref.Get())M->SetScalarParameterValue(TEXT("CloudBreak"),Sun);
}
void AVerdantPawn::ToggleLights(){LightsOut=!LightsOut;ApplyLevels();Changed();}
void AVerdantPawn::SetRain(int Value){
    const int Next=FMath::Clamp(Value,0,1000);
    if(Next==Rain)return;
    Rain=Next;
    if(Rain)LastRain=Rain;
    ApplyRain();Changed();
}
void AVerdantPawn::ApplyRain(bool Initial){
    // Preserve the last density while drops already on the roof and glass drain.
    const float Density=LastRain/1000.f;
    const float Gain=Rain?FMath::Pow(Density,.72f):0.f;
    const float Now=GetWorld()->GetTimeSeconds();
    for(auto& Ref:RainMats)if(auto* M=Ref.Get()){
        // Rebase the exponential film at the instant the slider changes. A
        // reversal partway through drying must preserve the current amount.
        if(M->K2_GetScalarParameterValue(TEXT("DrainTime"))>0.f){
            const float Target=Rain?Density:0.f;
            float Current=Target;
            if(!Initial){
                const float Age=FMath::Max(0.f,Now-M->K2_GetScalarParameterValue(TEXT("FilmAt")));
                const float Prev=M->K2_GetScalarParameterValue(TEXT("FilmFrom"));
                const float Goal=M->K2_GetScalarParameterValue(TEXT("FilmTo"));
                const float Tau=M->K2_GetScalarParameterValue(Goal>Prev?TEXT("SoakTime"):TEXT("DrainTime"));
                Current=Goal+(Prev-Goal)*FMath::Exp(-Age/FMath::Max(.01f,Tau));
            }
            // Integrate rain under the previous setting. Pausing or dragging
            // the slider must not reset the water held by individual leaves.
            if(M->K2_GetScalarParameterValue(TEXT("LeafRate"))>0.f){
                const float Exposure=Initial?0.f:M->K2_GetScalarParameterValue(TEXT("LeafExposure"))
                    +M->K2_GetScalarParameterValue(TEXT("FilmTo"))*FMath::Max(0.f,Now-M->K2_GetScalarParameterValue(TEXT("FilmAt")));
                M->SetScalarParameterValue(TEXT("LeafExposure"),Exposure);
                M->SetScalarParameterValue(TEXT("LeafRate"),Density);
            }
            M->SetScalarParameterValue(TEXT("FilmFrom"),Current);
            M->SetScalarParameterValue(TEXT("FilmTo"),Target);
            M->SetScalarParameterValue(TEXT("FilmAt"),Now);
            continue;
        }
        M->SetScalarParameterValue(TEXT("RainDensity"),Density);
        M->SetScalarParameterValue(TEXT("DryStart"),!Rain && Initial?1.f:0.f);
        M->SetScalarParameterValue(TEXT("StopAt"),Rain?-1.f:Now);
    }
    for(auto& S:Sounds)if(auto* C=S.C.Get()){
        if(S.Index==5)continue; // The cascades run continuously.
        if(!Rain && Initial){C->Stop();continue;}
        if(Rain && !C->IsPlaying())C->FadeIn(.45f,Gain,FMath::Fmod(Now,113.f));
        else if(C->IsPlaying())C->AdjustVolume(Rain?.45f:S.Tail,Gain);
    }
}
void AVerdantPawn::InitRoom(APlayerController* PC){
    SetupLounge();
    Load();
    PC->bAutoManageActiveCameraTarget=false;
    PC->SetViewTarget(this);
    // One weather instance per surface type, including the repeated fronds.
    TMap<UMaterialInterface*,UMaterialInstanceDynamic*> Films;
    for(TActorIterator<AActor> It(GetWorld());It;++It){
        if(It->GetClass()->GetName()==TEXT("BP_Rain_C")||It->GetClass()->GetName()==TEXT("BP_SeatViews_C")) It->DisableInput(PC);
        if(auto* C=It->FindComponentByClass<UAudioComponent>()){
            if(auto* Sound=C->GetSound()){
                const FName N=Sound->GetFName();
                // Falls and Showers contain assets with identical short names.
                const bool Falls=Sound->GetPathName().StartsWith(TEXT("/Game/Verdant/Audio/Falls/"));
                const int Index=Falls?5:N=="A_CanopyRain"?1:(N=="A_BasinRain"||N=="A_RainExterior")?2:3;
                if(Falls || Sound->GetPathName().StartsWith(TEXT("/Game/Verdant/Audio/Showers/"))){
                    const float Tail=Index==1?.32f:Index==2?.65f:1.5f;
                    Sounds.Add({C,C->VolumeMultiplier,Index,Tail});
                }
            }
        }
        if(It->ActorHasTag(TEXT("VerdantLantern")))if(auto* L=It->FindComponentByClass<UPointLightComponent>())Lights.Add({L,L->Intensity});
        if(!It->ActorHasTag(TEXT("VerdantLantern")))if(auto* Light=It->FindComponentByClass<ULightComponent>())
            SkyLights.Add({Light,Light->GetLightColor()});
        if(auto* Haze=It->FindComponentByClass<UExponentialHeightFogComponent>()){
            Fog=Haze; FogBase=Haze->FogInscatteringLuminance;
        }
        auto* C=It->FindComponentByClass<UStaticMeshComponent>();
        if(!C || !C->GetStaticMesh() || !C->GetMaterial(0))continue;
        const FName N=C->GetMaterial(0)->GetFName();
        float Drain=0.f;
        auto* Surface=C->GetMaterial(0);
        float Cloud=0.f;
        const bool Sky=Surface->GetScalarParameterValue(FMaterialParameterInfo(TEXT("CloudBreak")),Cloud);
        const bool FilmSurface=Surface->GetScalarParameterValue(FMaterialParameterInfo(TEXT("DrainTime")),Drain) && Drain>0.f;
        if(FilmSurface || Sky){
            auto*& Film=Films.FindOrAdd(Surface);
            if(!Film){
                Film=UMaterialInstanceDynamic::Create(Surface,this);
                if(FilmSurface || N=="M_ValleyRain")RainMats.Add(Film);
                if(Sky)Exteriors.Add(Film);
            }
            C->SetMaterial(0,Film);
            continue;
        }
        const bool Wet=N=="M_PaneRain" || N=="M_ValleyRain" || N=="M_Cascade";
        const bool Lit=N=="M_Glow" || N=="M_ReadWashi" || N=="M_ReadShoji" || N=="M_WindowGlass" || N=="M_Tea" || N=="M_Pot" || N=="M_Metal";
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
    UE_LOG(LogTemp,Display,TEXT("Verdant ready: seat %d, rain %d%%, %d sounds, %d lights, %d shaders, %d weather"),
        Seat,(Rain+5)/10,Sounds.Num(),Lights.Num(),Lamps.Num(),RainMats.Num());
}
void AVerdantPawn::Preview(float Seconds)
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
    Verdant::FArc Arc;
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
FVector2D AVerdantPawn::Eyes()const{return FVector2D(Camera->GetComponentLocation());}
void AVerdantPawn::Place(FVector2D P,double Angle){
    if(FMath::Abs(Angle)>10. || FVector2D::Distance(P,Eyes())>20.)ReleasePillows();
    Align=0;MonitorUntil=0.;
    FVector2D Offset=Eyes()-FVector2D(GetActorLocation());
    FRotator R=GetActorRotation();R.Yaw+=Angle;
    SetActorLocationAndRotation(FVector(P-Offset.GetRotated(Angle),Lift),R,false,nullptr,ETeleportType::TeleportPhysics);
}
// Use a single tracking-space sample. The camera component can still contain
// the editor or previous frame's transform on the first VR Preview ticks.
void AVerdantPawn::PlaceTracked(const FVector& Head,double Heading){
    const auto& S=Verdant::Seats[Seat];
    const FRotator Facing(0.,S.Yaw-Heading,0.);
    Lift=Head.Z<75. || Head.Z>230. ? S.Z-Head.Z : 0.;
    const FVector2D Origin=Anchor-FVector2D(Facing.RotateVector(Head));
    SetActorLocationAndRotation(FVector(Origin,Lift),Facing,false,nullptr,ETeleportType::TeleportPhysics);
    const FVector Eye=GetActorTransform().TransformPosition(Head);
    UE_LOG(LogTemp,Display,TEXT("Verdant seat %d aligned. Raw %s, eye %s, yaw %.1f"),Seat,*Head.ToString(),*Eye.ToString(),Heading+Facing.Yaw);
}
void AVerdantPawn::AlignStart(){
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
void AVerdantPawn::Choose(int I){
    Align=0;
    MonitorUntil=0.;
    Lift=0.;
    ReleasePillows();
    CancelMotion();
    const auto& S=Verdant::Seats[I];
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
void AVerdantPawn::Glide(FVector2D Axis,float Dt){
    if((Mode==2 && Stereo) || Axis.Size()<.26)return;
    if(Seated){
        auto& S=Verdant::Seats[Seat];
        FVector2D Exit(S.ExitX,S.ExitY);
        if(!Verdant::Free(Exit,Verdant::Radius))return;
        Seated=false;Anchor=Exit;
        if(!Stereo) Camera->SetRelativeLocation(FVector(0,0,155));
        Place(Anchor,0);return;
    }
    const FVector2D Head=Eyes();
    FVector2D Start=Verdant::Slide(Anchor,Head-Anchor);
    auto Dir=FVector2D(Axis.Y,Axis.X).GetSafeNormal().GetRotated(Camera->GetComponentRotation().Yaw);
    const double Rate=(Speed==0?32.:Speed==1?56.:86.)*FMath::Clamp((Axis.Size()-.26)/.74,0.,1.);
    Anchor=Verdant::Slide(Start,Dir*(Rate*FMath::Min(Dt,.05f)));
    Place(Head+(Anchor-Start),0);
}
void AVerdantPawn::CancelMotion(){
    Aiming=CanLand=false;
    if(Trail)Trail->SetVisibility(false);
}
#if WITH_EDITOR
// Exercise tracking-space placement and inspect controller scale without a headset.
static TAutoConsoleVariable<int32> CVarReviewWands(TEXT("verdant.ReviewWands"),0,TEXT("Preview Vive grip poses in desktop PIE"));
#endif
void AVerdantPawn::Tick(float Dt){
    Super::Tick(Dt);
    auto* PC=Cast<APlayerController>(GetController());
    if(!PC||!PC->IsLocalController()||!PC->PlayerInput){
        if(Ready){CancelMotion();if(Open)ShowPanel(false);LostFocus=true;}
        LeftWand->SetVisibility(false);RightWand->SetVisibility(false);
        ReleasePillows();return;
    }
    const bool XR=GEngine && GEngine->XRSystem.IsValid() && GEngine->IsStereoscopic3D();
    if(!Ready||XR!=Stereo){
        Stereo=XR;Camera->bLockToHmd=Stereo;
        if(!Ready)InitRoom(PC);
        else {if(Open)ShowPanel(false);LostFocus=true;Choose(Seat);}
        Align=Stereo?6:0;
    }
#if WITH_EDITOR
    // Opt-in automated desktop review. No player preferences are written.
    if(!Stereo && FParse::Param(FCommandLine::Get(),TEXT("VerdantReview")) && !GIsEditor){
        static int Frame=0;
        ++Frame;
        if(FParse::Param(FCommandLine::Get(),TEXT("TeaReview"))){
            const int Tick=Frame;
            const FVector Tray(-134.,-22.,44.45);
            auto Inspect=[&](FVector Offset,double Height){
                const FVector Eye=Tray+Offset;
                const FRotator Look=(Tray+FVector(0,0,Height)-Eye).Rotation();
                SetActorLocationAndRotation(FVector(Eye.X,Eye.Y,0),FRotator(0,Look.Yaw,0));
                Camera->SetRelativeLocationAndRotation(FVector(0,0,Eye.Z),FRotator(Look.Pitch,0,0));
            };
            if(Tick==1){Daylight=0;ApplyDaylight(); Choose(0);}
            if(Tick==64)Inspect(FVector(-34,18,27),7.);
            if(Tick==89)Inspect(FVector(-36,-16,12),8.);
            if(Tick==114)Inspect(FVector(-5,1,48),6.);
            if(Tick==139)Inspect(FVector(-27,-2,26),6.);
            if(Tick==164)Inspect(FVector(-27,4.4,26),6.);
            if(Tick==189)ToggleLights();
            if(Tick==214){ToggleLights();Daylight=2;ApplyDaylight();}
            if(Tick==60 || (Tick>=85 && Tick<=235 && (Tick-85)%25==0)){
                auto Dest=FPaths::ProjectSavedDir()/TEXT("TeaPair")/FString::Printf(TEXT("Tea%03d.png"),Tick);
                FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(Dest),false,false);
            }
            if(Tick==240){
                UE_LOG(LogTemp,Display,TEXT("TEA CHECK complete"));
                FPlatformMisc::RequestExit(false);
            }
            return;
        }
        if(FParse::Param(FCommandLine::Get(),TEXT("VerdantDrape"))){
            auto View=[this](double X,double Y,double Z,double Pitch,double Yaw){
                SetActorLocationAndRotation(FVector(X,Y,0),FRotator(0,Yaw,0));
                Camera->SetRelativeLocationAndRotation(FVector(0,0,Z),FRotator(Pitch,0,0));
            };
            const bool Clip=FParse::Param(FCommandLine::Get(),TEXT("VerdantLeafClip"));
            if(Frame==1){Daylight=0;ApplyDaylight();SetRain(1000);View(-162,-41,113,-23,168);}
            if(Frame==65)View(-205,-49,89,-14,153);
            if(Frame==95)View(-136,-130,116,-31,-36);
            if(Frame==125)View(-101,-184,83,-29,-43);
            if(Frame==155)View(-41,-191,97,-27,-8);
            if(Frame==185)View(-24,-48,128,-47,20);
            if(Frame==215)View(-52,122,119,-22,86);
            if(Frame==245)View(-24,-115,93,-20,2);
            if(Frame==275)View(-184,-102,110,-19,132);
            if(Frame==305)View(-160,-16,91,-14,177);
            if(Frame==335)View(-41,-191,97,-27,-8);
            if(!Clip && Frame==425)View(-52,133,97,-21,87);
            if(Clip){
                if(Frame==350)View(-23,-194,81,-23,-13);
                if(Frame==545)View(-53,163,81,-21,87);
                if(Frame==725 || Frame==815){
                    int Count=0;
                    bool Ok=true;
                    for(auto& Ref:RainMats)if(auto* Mat=Ref.Get()){
                        if(Mat->K2_GetScalarParameterValue(TEXT("LeafRate"))<=0.f)continue;
                        const float Start=Mat->K2_GetScalarParameterValue(TEXT("LeafExposure"));
                        const float Prior=Mat->K2_GetScalarParameterValue(TEXT("FilmTo"));
                        const float Epoch=Mat->K2_GetScalarParameterValue(TEXT("FilmAt"));
                        const float Expected=Start+Prior*(GetWorld()->GetTimeSeconds()-Epoch);
                        if(Frame==725)Ok&=Prior==1.f && Expected>0.f;
                        else Ok&=Prior==0.f && Expected==Start && Start>0.f;
                        ++Count;
                    }
                    SetRain(Frame==725?0:1000);
                    UE_LOG(LogTemp,Display,TEXT("Verdant leaf clock %d materials %d %s"),Frame,Count,(Ok&&Count==3)?TEXT("PASS"):TEXT("FAIL"));
                }
            }
            const bool Capture=Clip?((Frame>=365 && Frame<725) || (Frame>=735 && Frame<=875 && Frame%10==0))
                                   :(Frame>=365 && Frame<515 && Frame%10==0);
            if((Frame>=60 && Frame<=330 && Frame%30==0) || Capture){
                auto Path=FPaths::ProjectSavedDir()/TEXT("DrapeReview")/FString::Printf(TEXT("View%04d.png"),Frame);
                FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(Path),false,false);
            }
            if(Frame==(Clip?880:520))FPlatformMisc::RequestExit(false);
            return;
        }
        if(FParse::Param(FCommandLine::Get(),TEXT("VerdantLinen"))){
            auto View=[this](double X,double Y,double Z,double Pitch,double Yaw){
                SetActorLocationAndRotation(FVector(X,Y,0),FRotator(0,Yaw,0));
                Camera->SetRelativeLocationAndRotation(FVector(0,0,Z),FRotator(Pitch,0,0));
            };
            if(Frame==1)View(-222,-58,117,-40,89);
            if(Frame==95)View(-140,-47,106,-26,146);
            if(Frame==125)View(-128,-165,106,-24,34);
            if(Frame==155)View(-296,40,110,-25,158);
            if(Frame==185)View(-154,-12,83,-18,163);
            if(Frame==215)View(-56,117,154,-12,-130);
            if(Frame>=90 && Frame<=240 && (Frame%30)==0){
                const FString Dest=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("LinenReview")/FString::Printf(TEXT("Linen%d.png"),Frame));
                FScreenshotRequest::RequestScreenshot(Dest,false,false);
            }
            if(Frame>=250 && !TestPillows())FPlatformMisc::RequestExit(false);
            return;
        }
        if(FParse::Param(FCommandLine::Get(),TEXT("VerdantDry"))){
            if(Frame==50){
                bool Ok=!Rain&&LastRain==600&&LightsOut&&Levels[4]==8&&Levels[1]==5&&Levels[2]==0&&Levels[3]==15&&Levels[5]==11&&Daylight==2;
                Slider(1,10);
                for(auto& S:Sounds)if(S.Index!=5)Ok&=!S.C->IsPlaying();
                SetRain(LastRain);ToggleLights();
                Ok&=Rain==600&&!LightsOut&&Levels[4]==8;
                UE_LOG(LogTemp,Display,TEXT("Verdant dry relaunch %s"),Ok?TEXT("passed"):TEXT("failed"));
                ResetDefaults();
            }
            if(Frame==60)FPlatformMisc::RequestExit(false);
            return;
        }
        if(FParse::Param(FCommandLine::Get(),TEXT("VerdantMotion"))){
            // Fixed 30 Hz. Give texture streaming two seconds before the first shot.
            if(Frame==1){Daylight=0;ApplyDaylight();SetRain(1000);}
            if(Frame==240)Choose(1);
            if(Frame==390){
                SetActorLocationAndRotation(FVector(-52,122,0),FRotator(0,86,0));
                Camera->SetRelativeLocationAndRotation(FVector(0,0,119),FRotator(-20,0,0));
            }
            if(Frame==510){Choose(0);Daylight=2;ApplyDaylight();}
            if(Frame>=60 && Frame<690){
                const FString Dest=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("RavineMotion")/FString::Printf(TEXT("Frame%04d.png"),Frame-60));
                FScreenshotRequest::RequestScreenshot(Dest,false,false);
            }
            if(Frame==695)FPlatformMisc::RequestExit(false);
            return;
        }
        if(Frame==65) Choose(1);
        if(Frame==90) Choose(2);
        if(Frame==115) Choose(3);
        if(Frame==140){
            SetActorLocationAndRotation(FVector(-228,-209,0),FRotator(0,64,0));
            Camera->SetRelativeLocationAndRotation(FVector(0,0,139),FRotator(-10,0,0));
        }
        if(Frame==165){
            SetActorLocationAndRotation(FVector(-158,-29,0),FRotator(0,14,0));
            Camera->SetRelativeLocationAndRotation(FVector(0,0,77),FRotator(-47,0,0));
        }
        if(Frame==190){
            SetActorLocationAndRotation(FVector(-56,117,0),FRotator(0,-130,0));
            Camera->SetRelativeLocationAndRotation(FVector(0,0,154),FRotator(-12,0,0));
        }
        if(Frame==215){Choose(0);ShowPanel(true);}
        if(Frame==240){ShowPanel(false);SetRain(0);ApplyRain(true);}
        if(Frame==265)SetRain(450);
        if(Frame==290)SetRain(1000);
        if(Frame==475 || Frame==525 || Frame==550 || Frame==60 || (Frame>=85 && (Frame-85)%25==0 && Frame<=460)){
            const FString Dest=FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("Review")/FString::Printf(TEXT("View%d.png"),Frame));
            FScreenshotRequest::RequestScreenshot(Dest,false,false);
            UE_LOG(LogTemp,Display,TEXT("Verdant view %d at %s"),Frame,*Camera->GetComponentLocation().ToString());
        }
        if(Frame==315){Daylight=1;ApplyDaylight();}
        if(Frame==340){Daylight=2;ApplyDaylight();}
        if(Frame==365)Choose(1);
        if(Frame==390){Daylight=0;ApplyDaylight();}
        if(Frame==415){Choose(0);ToggleLights();}
        if(Frame==440){ToggleLights();SetRain(600);}
        if(Frame==465)SetRain(0);
        if(Frame==529)SetRain(LastRain);
        if(Frame==555)CheckSettings();
        if(Frame==559) FPlatformMisc::RequestExit(false);
        return;
    }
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
                    && FMath::Abs(FRotator::NormalizeAxis(GetActorRotation().Yaw+117.-Verdant::Seats[Seat].Yaw))<.01
                    && FMath::Abs(Eye.Z-(Head.Z<75.?Verdant::Seats[Seat].Z:Head.Z))<.01;
            }
            Choose(Seat);
            UE_LOG(LogTemp,Display,TEXT("Verdant origin test %s"),GoodPose?TEXT("PASS"):TEXT("FAIL"));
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
        if(Held(EKeys::W)||Held(EKeys::A)||Held(EKeys::S)||Held(EKeys::D)||Held(EKeys::M)||Held(EKeys::LeftMouseButton))return;
        LostFocus=HeldClick=MenuHeld=false;return;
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
        using Verdant::EPad;
        EPad P=Verdant::Gesture(Axis(1));
        if(P==EPad::Aim && Mode!=1)Aiming=true;
        else if(P==EPad::Next)Choose((Seat+1)%4);
        else if(P==EPad::Home)Choose(0);
        else if(P==EPad::Left||P==EPad::Right)Place(Eyes(),P==EPad::Left?-Snap:Snap);
    }
    HeldClick=Click;
    if(Aiming){
        if(!Pointer->IsTracked()||Dt>.15f){CancelMotion();return;}
        if(Click){Preview(Dt);return;}
        if(CanLand&&Verdant::Free(Landing,Verdant::Radius)){
            Anchor=Landing;Seated=false;Place(Anchor,0);
        }
        CancelMotion();return;
    }
    FVector2D Keys(int(Held(EKeys::D))-int(Held(EKeys::A)),int(Held(EKeys::W))-int(Held(EKeys::S)));
    if(!Click)Glide(Keys.IsNearlyZero()?(Down(2)&&!BlockGlide?Axis(0):FVector2D::ZeroVector):Keys,Dt);
}

#if WITH_EDITOR
void AVerdantPawn::CheckSettings(){
    int Failures=0;
    auto Test=[&](bool Pass,const TCHAR* Name){
        if(!Pass){++Failures; UE_LOG(LogTemp,Error,TEXT("Verdant check failed %s"),Name);}
    };
    Test(Lights.Num()==22&&SkyLights.Num()==4&&Fog.IsValid()&&Exteriors.Num()>=15,TEXT("daylight sources"));
    Test(RainMats.Num()==20,TEXT("weather binding"));
    if(FParse::Param(FCommandLine::Get(),TEXT("VerdantUpgrade")))
        Test(Mode==2 && Levels[2]==17 && Levels[4]==8 && Levels[5]==20,TEXT("legacy preferences"));
    Slider(1,5);Slider(2,0);Slider(3,15);Slider(5,11);Slider(4,8);
    ToggleLights();
    for(auto& L:Lights)Test(L.C.IsValid()&&L.C->Intensity==0,TEXT("lights off"));
    int Count[6]={};
    for(auto& S:Sounds){
        ++Count[S.Index];
        Test(S.C.IsValid()&&FMath::IsNearlyEqual(S.C->VolumeMultiplier,S.Base*Levels[S.Index]/20.f),TEXT("channel gain"));
    }
    Test(Count[1]==1&&Count[2]==2&&Count[3]==3&&Count[5]==2,TEXT("routing"));
    Slider(0,0);
    for(auto& S:Sounds)Test(S.C->VolumeMultiplier==0,TEXT("master mute"));
    Slider(0,20);SetRain(600);SetRain(0);Daylight=2;ApplyDaylight();Save();
    LightsOut=false;Rain=1000;LastRain=1000;Daylight=0;Load();
    Test(!Dirty&&!Rain&&LastRain==600&&LightsOut&&Daylight==2&&Levels[4]==8,TEXT("dry save"));
    Test(Levels[1]==5&&Levels[2]==0&&Levels[3]==15&&Levels[5]==11,TEXT("mix save"));
    ApplyRain(true);
    for(auto& S:Sounds)if(S.Index!=5)Test(!S.C->IsPlaying(),TEXT("dry start"));
    ToggleLights();
    for(auto& L:Lights)Test(FMath::IsNearlyEqual(L.C->Intensity,L.Base*.4f),TEXT("restore"));
    ToggleLights();Slider(4,8);Test(!LightsOut,TEXT("slider restore"));
    SetRain(LastRain);ResetPillows();Test(Rain==600&&Levels[2]==0,TEXT("resume"));
    ResetDefaults();Load();
    Test(Rain==1000&&LastRain==1000&&!LightsOut&&!Daylight&&!Seat&&!Mode,TEXT("defaults"));
    if(FParse::Param(FCommandLine::Get(),TEXT("VerdantUpgrade"))){
        Slider(1,5);Slider(2,0);Slider(3,15);Slider(5,11);Slider(4,8);
        SetRain(600); SetRain(0); ToggleLights(); Daylight=2; Save();
    }
    UE_LOG(LogTemp,Display,TEXT("Verdant controls failures=%d exterior=%d sources=%d"),Failures,Exteriors.Num(),SkyLights.Num());
}
#endif
