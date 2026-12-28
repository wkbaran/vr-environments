#include "UndercroftControls.h"
#include "UnrealClient.h"
#include "Components/StaticMeshComponent.h"
#include "UObject/ConstructorHelpers.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/AudioComponent.h"
#include "Components/PointLightComponent.h"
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

namespace Undercroft {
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
FString File() {return FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/(FParse::Param(FCommandLine::Get(),TEXT("UndercroftReview"))?TEXT("UndercroftReviewSettings.ini"):TEXT("UndercroftSettings.ini")));}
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


AUndercroftMode::AUndercroftMode(){DefaultPawnClass=AUndercroftPawn::StaticClass();}
AUndercroftPawn::AUndercroftPawn(){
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
void AUndercroftPawn::Load(){
    FConfigFile Config;
    Config.Read(Undercroft::File());
    auto Read=[&](const TCHAR* K,int V,int Hi){int N=V; Config.GetInt(TEXT("Room"),K,N);return FMath::Clamp(N,0,Hi);};
    // Keep keyboard increments at five percent. Pointer input is resolved to permille.
    Rain=Read(TEXT("RainPermille"),1000,1000);
    LastRain=Rain?Rain:FMath::Max(1,Read(TEXT("LastRainPermille"),1000,1000));
    for(int i=0;i<5;++i) Levels[i]=Read(Undercroft::Items[i],20,i==4?30:20);
    Seat=0;
    Speed=Read(TEXT("Speed"),1,2);Turn=Read(TEXT("Turn"),1,2);
}
void AUndercroftPawn::Save(){
    FConfigFile Config;
    auto Write=[&](const TCHAR* K,int N){Config.SetString(TEXT("Room"),K,*FString::FromInt(N));};
    Write(TEXT("Rain"),Rain>0?1:0);
    Write(TEXT("RainPermille"),Rain);Write(TEXT("LastRainPermille"),LastRain);
    for(int i=0;i<5;++i)Write(Undercroft::Items[i],Levels[i]);
    Write(TEXT("Speed"),Speed);Write(TEXT("Turn"),Turn);
    const FString Path=Undercroft::File();
    Dirty=!(Config.Write(Path+TEXT(".tmp")) && IFileManager::Get().Move(*Path,*(Path+TEXT(".tmp")),true));
    SaveAt=GetWorld()->GetTimeSeconds()+2;
    if(Dirty)UE_LOG(LogTemp,Warning,TEXT("Undercroft settings save failed: %s"),*Path);
}
void AUndercroftPawn::Changed(){Dirty=true; SaveAt=GetWorld()->GetTimeSeconds()+.3; Redraw();}
void AUndercroftPawn::EndPlay(const EEndPlayReason::Type Reason){
    ReleasePillows();
    if(Supports.IsValid())Supports->Destroy();
    if(Dirty)Save();
    Super::EndPlay(Reason);
}
void AUndercroftPawn::ApplyLevels(){
    for(auto& S:Sounds)if(auto* C=S.C.Get())C->SetVolumeMultiplier(S.Base*Levels[0]*Levels[S.Index]/400.f);
    const float Bright=Levels[4]/20.f;
    for(auto& L:Lights)if(auto* C=L.C.Get())C->SetIntensity(L.Base*Bright);
    for(auto& L:Lamps)if(auto* M=L.Get())M->SetScalarParameterValue(TEXT("Lanterns"),Bright);
}
void AUndercroftPawn::SetRain(int Value){
    const int Next=FMath::Clamp(Value,0,1000);
    if(Next==Rain)return;
    Rain=Next;
    if(Rain)LastRain=Rain;
    ApplyRain();Changed();
}
void AUndercroftPawn::ApplyRain(bool Initial){
    // Preserve the last density while drops already on the roof and glass drain.
    const float Density=LastRain/1000.f;
    const float Gain=Rain?FMath::Pow(Density,.72f):.00001f;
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
            M->SetScalarParameterValue(TEXT("FilmFrom"),Current);
            M->SetScalarParameterValue(TEXT("FilmTo"),Target);
            M->SetScalarParameterValue(TEXT("FilmAt"),Now);
            continue;
        }
        M->SetScalarParameterValue(TEXT("RainDensity"),Rain?Density:0.f);
        M->SetScalarParameterValue(TEXT("DryStart"),!Rain && Initial?1.f:0.f);
        M->SetScalarParameterValue(TEXT("StopAt"),Rain?-1.f:Now);
    }
    for(auto& S:Sounds)if(auto* C=S.C.Get()){
        if(S.Tail>0) C->AdjustVolume(Initial?.01f:(Rain?.45f:S.Tail),Gain);
    }
}
void AUndercroftPawn::InitRoom(APlayerController* PC){
    SetupLounge();
    Load();
    PC->bAutoManageActiveCameraTarget=false;
    PC->SetViewTarget(this);
    // One weather instance per surface type, including the repeated fronds.
    TMap<UMaterialInterface*,UMaterialInstanceDynamic*> Films;
    for(TActorIterator<AActor> It(GetWorld());It;++It){
        if(It->ActorHasTag("TrainSound")){
            Rail=It->FindComponentByClass<UAudioComponent>();
            if(Rail.IsValid())RailGain=Rail->VolumeMultiplier;
        }
        if(It->ActorHasTag("TrainLight"))PassingLight=It->FindComponentByClass<UPointLightComponent>();
        if(It->ActorHasTag("Courier"))Couriers.Emplace(TWeakObjectPtr<AActor>(*It),It->GetActorLocation());
        if(It->ActorHasTag("Rotor"))Fans.Add(*It);
        if(It->ActorHasTag("UpperLine"))Shuttle.Emplace(TWeakObjectPtr<AActor>(*It),It->GetActorLocation());
        if(It->ActorHasTag("Express")) Express.Emplace(TWeakObjectPtr<AActor>(*It),It->GetActorLocation());
        if(auto* Mesh=It->FindComponentByClass<UStaticMeshComponent>()){
            for(int32 J=1;J<Mesh->GetNumMaterials();++J){
                if(Mesh->GetMaterial(J) && (Mesh->GetMaterial(J)->GetFName()=="M_Wet" || Mesh->GetMaterial(J)->GetFName()=="M_Road" || Mesh->GetMaterial(J)->GetFName()=="M_Guard")) { if(auto* Deck=Mesh->CreateDynamicMaterialInstance(J)) RainMats.Add(Deck); }
                if(Mesh->GetMaterial(J) && Mesh->GetMaterial(J)->GetFName()=="M_Glow")
                    if(auto* Mat=Mesh->CreateDynamicMaterialInstance(J)) Lamps.Add(Mat);
            }
        }
        if(It->GetClass()->GetName()==TEXT("BP_Rain_C")||It->GetClass()->GetName()==TEXT("BP_SeatViews_C")) It->DisableInput(PC);
        if(auto* C=It->FindComponentByClass<UAudioComponent>()){
            if(auto* Sound=C->GetSound()){
                const FName N=Sound->GetFName();
                int Index=N=="A_CanopyRain"?1:(N=="A_BasinRain"||N=="A_RainExterior"?2:3);
                float Tail=N=="A_CanopyRain"?1.55f:N=="A_BasinRain"?3.3f:N=="A_RainExterior"?1.25f:
                           N=="A_EaveWest"?13.f:N=="A_EaveEast"?16.f:N=="A_RunoffWest"?14.f:0.f;
                if(It->ActorHasTag("LocalHum")){Index=2;Tail=-1.f;}
                if(N=="A_Downpipe"){Index=3;Tail=9.f;}
                if(Tail!=0)Sounds.Add({C,C->VolumeMultiplier,Index,Tail});
            }
        }
        if(It->ActorHasTag(TEXT("UndercroftLantern")))if(auto* L=It->FindComponentByClass<UPointLightComponent>())Lights.Add({L,L->Intensity});
        auto* C=It->FindComponentByClass<UStaticMeshComponent>();
        if(!C || !C->GetStaticMesh() || !C->GetMaterial(0))continue;
        const FName N=C->GetMaterial(0)->GetFName();
        float Drain=0.f;
        auto* Surface=C->GetMaterial(0);
        if(Surface->GetScalarParameterValue(FMaterialParameterInfo(TEXT("DrainTime")),Drain) && Drain>0.f){
            auto*& Film=Films.FindOrAdd(Surface);
            if(!Film){
                Film=UMaterialInstanceDynamic::Create(Surface,this);
                RainMats.Add(Film);
            }
            C->SetMaterial(0,Film);
            continue;
        }
        const bool Wet=N=="M_PaneRain" || N=="M_ValleyRain" || N=="M_Wet";
        const bool Lit=N=="M_Glow" || N=="M_ReadWashi" || N=="M_ReadShoji" || N=="M_WindowGlass";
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
    ApplyLevels();ApplyRain(true);Choose(Seat);Ready=true;
    UE_LOG(LogTemp,Display,TEXT("Undercroft ready: seat %d, rain %d%%, %d sounds, %d lights, %d shaders, %d weather"),
        Seat,(Rain+5)/10,Sounds.Num(),Lights.Num(),Lamps.Num(),RainMats.Num());
}
void AUndercroftPawn::Preview(float Seconds)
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
    Undercroft::FArc Arc;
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
FVector2D AUndercroftPawn::Eyes()const{return FVector2D(Camera->GetComponentLocation());}
void AUndercroftPawn::Place(FVector2D P,double Angle){
    if(FMath::Abs(Angle)>10. || FVector2D::Distance(P,Eyes())>20.)ReleasePillows();
    Align=0;MonitorUntil=0.;
    FVector2D Offset=Eyes()-FVector2D(GetActorLocation());
    FRotator R=GetActorRotation();R.Yaw+=Angle;
    SetActorLocationAndRotation(FVector(P-Offset.GetRotated(Angle),Lift),R,false,nullptr,ETeleportType::TeleportPhysics);
}
// Use a single tracking-space sample. The camera component can still contain
// the editor or previous frame's transform on the first VR Preview ticks.
void AUndercroftPawn::PlaceTracked(const FVector& Head,double Heading){
    const auto& S=Undercroft::Seats[Seat];
    const FRotator Facing(0.,S.Yaw-Heading,0.);
    // A seated visitor can view the rail at standing height. Preserve real standing height and head motion.
    const bool Raise=Seat==Railing && Head.Z<145.;
    Lift=Raise || Head.Z<75. || Head.Z>230. ? S.Z-Head.Z : 0.;
    const FVector2D Origin=Anchor-FVector2D(Facing.RotateVector(Head));
    SetActorLocationAndRotation(FVector(Origin,Lift),Facing,false,nullptr,ETeleportType::TeleportPhysics);
    const FVector Eye=GetActorTransform().TransformPosition(Head);
    UE_LOG(LogTemp,Display,TEXT("Undercroft seat %d aligned. Raw %s, eye %s, yaw %.1f"),Seat,*Head.ToString(),*Eye.ToString(),Heading+Facing.Yaw);
}
void AUndercroftPawn::AlignStart(){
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
void AUndercroftPawn::Choose(int I){
    static_assert(UE_ARRAY_COUNT(Undercroft::Seats)==ViewCount);
    if(I<0 || I>=ViewCount)return;
    Align=0;
    MonitorUntil=0.;
    Lift=0.;
    ReleasePillows();
    CancelMotion();
    const auto& S=Undercroft::Seats[I];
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
void AUndercroftPawn::Glide(FVector2D Axis,float Dt){
    if(Seat==Railing || Axis.ContainsNaN() || Axis.Size()<=.26 || Dt<=0 || Dt>.15f)return;
    if(Seated){
        auto& S=Undercroft::Seats[Seat];
        FVector2D Exit(S.ExitX,S.ExitY);
        if(!Undercroft::Free(Exit,Undercroft::Radius))return;
        Seated=false;Anchor=Exit;
        if(!Stereo) Camera->SetRelativeLocation(FVector(0,0,155));
        Place(Anchor,0);return;
    }
    const FVector2D Head=Eyes();
    FVector2D Start=Undercroft::Slide(Anchor,Head-Anchor);
    auto Dir=FVector2D(Axis.Y,Axis.X).GetSafeNormal().GetRotated(Camera->GetComponentRotation().Yaw);
    const double Rate=(Speed==0?32.:Speed==1?56.:86.)*FMath::Clamp((Axis.Size()-.26)/.74,0.,1.);
    Anchor=Undercroft::Slide(Start,Dir*(Rate*FMath::Min(Dt,.05f)));
    Place(Head+(Anchor-Start),0);
}
void AUndercroftPawn::CancelMotion(){
    Aiming=CanLand=false;
    if(Trail)Trail->SetVisibility(false);
}
#if WITH_EDITOR
// Exercise tracking-space placement and inspect controller scale without a headset.
static TAutoConsoleVariable<int32> CVarReviewWands(TEXT("undercroft.ReviewWands"),0,TEXT("Preview Vive grip poses in desktop PIE"));
#endif
void AUndercroftPawn::Tick(float Dt){
    Super::Tick(Dt);
    double Clock=FMath::Fmod(double(GetWorld()->GetTimeSeconds())+5.0,79.);
#if WITH_EDITOR
    static int32 ReviewTick=0;
    if(!GIsEditor && FParse::Param(FCommandLine::Get(),TEXT("UndercroftReview"))){
        ++ReviewTick;
        Clock=FParse::Param(FCommandLine::Get(),TEXT("UndercroftMotion")) ? 10.+(ReviewTick-70)/26. : ReviewTick<215 ? 4.0 : ReviewTick>520 ? 10.+(ReviewTick-520)*.31 : 8.+(ReviewTick-215)*.132;
    }
#endif
    if(UAudioComponent* Source=Rail.Get()){
        const double TrackY=(Clock-14.)*1280.-2607.;
        const double Separation=FMath::Max(0.,FMath::Abs(TrackY)-2200.);
        const float Gain=FMath::Max(0.,1.-Separation/7800.);
        Source->SetWorldLocation(FVector(1200,TrackY,145.));
        Source->SetVolumeMultiplier(RailGain*Levels[0]*Levels[2]/400.f*Gain*Gain);
    }
    if(auto* Beam=PassingLight.Get()){
        const double Lead=(Clock-14.)*1280.+835.;
        const double Nearest=Lead-FMath::Clamp(FMath::RoundToDouble(Lead/1738.),0.,3.)*1738.;
        const double Fade=FMath::Clamp((1320.-FMath::Abs(Nearest))/740.,0.,1.);
        Beam->SetWorldLocation(FVector(340.,Nearest*.46,185.));
        Beam->SetIntensity(float(Fade*(328.+92.*FMath::Cos(Lead*.018))));
    }
    const double Seconds=GetWorld()->GetTimeSeconds();
    for(int i=0;i<Fans.Num();++i)if(AActor* Fan=Fans[i].Get())
        Fan->SetActorRotation(FRotator(0.,180.,FMath::Fmod(Seconds*(101.+i*19.),360.)));
    for(auto& Pair:Couriers)if(AActor* Cab=Pair.Key.Get()){
        const bool West=Pair.Value.X>3850.;
        const double Phase=FMath::Fmod(Seconds+(West?30.:7.),West?67.:49.);
        const double Y=(Phase-12.)*(West?-1240.:1030.);
        Cab->SetActorHiddenInGame(FMath::Abs(Y)>11800.);
        Cab->SetActorLocation(Pair.Value+FVector(0.,Y,15.*FMath::Sin(Phase*1.36)));
    }
    for(auto& Car:Shuttle) if(AActor* Body=Car.Key.Get()){
        const double Distance=(FMath::Fmod(Seconds+41.,103.)-57.)*-922.;
        const bool OnSpan=FMath::Abs(Distance)<9800.;
        if(Body->IsHidden()==OnSpan) Body->SetActorHiddenInGame(!OnSpan);
        if(OnSpan) Body->SetActorLocation(Car.Value+FVector(.37460659*Distance,.92718385*Distance,0.));
    }
    for(auto& Car:Express) if(AActor* Body=Car.Key.Get()){
        const bool Shown=Clock<32.;
        if(Body->IsHidden()==Shown) Body->SetActorHiddenInGame(!Shown);
        if(Shown)Body->SetActorLocation(Car.Value+FVector(0,(Clock-14.)*1280.,0));
    }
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
#if !WITH_EDITOR
    // The installed build can prove it rendered without running the editor test suite.
    static const bool CaptureBuild = FParse::Param(FCommandLine::Get(),TEXT("UndercroftReview"))
        && FParse::Param(FCommandLine::Get(),TEXT("RenderOffscreen"))
        && FParse::Param(FCommandLine::Get(),TEXT("nohmd"));
    if(CaptureBuild && !Stereo){
        static int32 Frame=0;
        ++Frame;
        if(Frame==90)Choose(Railing);
        if(Frame==150)Camera->SetRelativeRotation(FRotator(4,-27,0));
        if(Frame==210)Camera->SetRelativeRotation(FRotator(-22,-27,0));
        if(Frame==270)Choose(0);
        if(Frame==80 || Frame==140 || Frame==200 || Frame==260 || Frame==320){
            const FString Dest=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Review")/FString::Printf(TEXT("View%d.png"),Frame));
            FScreenshotRequest::RequestScreenshot(Dest,false,false);
        }
        if(Frame>=335)FPlatformMisc::RequestExit(false);
        return;
    }
#else
    // Opt-in automated desktop review. No player preferences are written.
    if(!Stereo && FParse::Param(FCommandLine::Get(),TEXT("UndercroftReview")) && !GIsEditor){
        static int Frame=0;
        ++Frame;
        if(FParse::Param(FCommandLine::Get(),TEXT("UndercroftMotion"))){
            if(Frame==6) {
                SetActorLocationAndRotation(FVector(-222,-58,0),FRotator(0,5,0));
                Camera->SetRelativeLocationAndRotation(FVector(0,0,129),FRotator(-7,0,0));
                Rain=LastRain=1000; ApplyRain(true);
            }
            if(Frame>=70 && Frame<382){
                auto Dest=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Motion")/FString::Printf(TEXT("Rail%04d.png"),Frame-70));
                FScreenshotRequest::RequestScreenshot(Dest,false,false);
            }
            if(Frame>=385) FPlatformMisc::RequestExit(false);
            return;
        }
        if(Frame==5){
            bool Aligned=true;
            for(const FVector& Head:{FVector(167,-63,122),FVector(-108,213,0),FVector(0,0,163)}){
                PlaceTracked(Head,117.);
                const auto Eye=GetActorTransform().TransformPosition(Head);
                Aligned &= FVector2D::Distance(FVector2D(Eye),Anchor)<.01
                    && FMath::Abs(FRotator::NormalizeAxis(GetActorRotation().Yaw+117.-Undercroft::Seats[Seat].Yaw))<.01
                    && FMath::Abs(Eye.Z-(Head.Z<75.?Undercroft::Seats[Seat].Z:Head.Z))<.01;
            }
            Choose(Seat);
            UE_LOG(LogTemp,Display,TEXT("Undercroft origin test %s, upper cars %d"),Aligned?TEXT("PASS"):TEXT("FAIL"),Shuttle.Num());
        }
        if(Frame==7){
            const int PreviousSpeed=Speed;
            bool Ok=Actions.IsValidIndex(3) && Actions[0] && Actions[1] && Actions[2] && Actions[3];
            for(int I=0;I<Railing;++I){
                Choose(I);
                const auto& S=Undercroft::Seats[I];
                Glide({0,.25},.04f);
                Ok &= Seated;
                Glide({0,1},.04f);
                Ok &= !Seated && Anchor.Equals({S.ExitX,S.ExitY},.01);
                Glide({0,1},.2f);
                Ok &= Anchor.Equals({S.ExitX,S.ExitY},.01);
                for(int J=0;J<360;++J){
                    Glide(FVector2D(0,1).GetRotated((J/90)*90.),.04f);
                    Ok &= Undercroft::Free(Anchor,Undercroft::Radius);
                }
            }
            for(Speed=0;Speed<3;++Speed){
                Choose(0);
                Glide({0,1},.04f);
                auto Start=Anchor;
                Glide({0,1},.04f);
                const double Expected=(Speed==0?32.:Speed==1?56.:86.)*.04;
                Ok &= FMath::Abs(FVector2D::Distance(Anchor,Start)-Expected)<.01;
            }
            Speed=PreviousSpeed;
            Choose(0);
            UE_LOG(LogTemp,Display,TEXT("Undercroft glide exits, speeds, dead zone, long frame and barriers %s"),Ok?TEXT("PASS"):TEXT("FAIL"));
        }
        if(Frame==65) Choose(1);
        if(Frame==90) Choose(2);
        if(Frame==115) Choose(3);
        if(Frame==140){
            SetActorLocationAndRotation(FVector(-408,-252,0),FRotator(0,-98,0));
            Camera->SetRelativeLocationAndRotation(FVector(0,0,139),FRotator(-21,0,0));
        }
        if(Frame==165){
            SetActorLocationAndRotation(FVector(-158,-29,0),FRotator(0,14,0));
            Camera->SetRelativeLocationAndRotation(FVector(0,0,77),FRotator(-47,0,0));
        }
        if(Frame==190){
            SetActorLocationAndRotation(FVector(-164,137,0),FRotator(0,-156,0));
            Camera->SetRelativeLocationAndRotation(FVector(0,0,154),FRotator(-12,0,0));
        }
        if(Frame==215){
            Choose(0);ShowPanel(true);
            const int SavedSpeed=Speed, SavedTurn=Turn;
            Activate(3);bool Ok=Speed==(SavedSpeed+1)%3 && Turn==SavedTurn;
            Activate(3,-1);Activate(2);
            Ok &= Speed==SavedSpeed && Turn==(SavedTurn+1)%3;
            Activate(2,-1);
            UE_LOG(LogTemp,Display,TEXT("Undercroft glide speed and snap controls %s"),Ok && Turn==SavedTurn?TEXT("PASS"):TEXT("FAIL"));
        }
        if(Frame==240){
            ShowPanel(false);
            PanelInput(PC,false,false,false,false,true);
            const bool Waited=Block;
            PanelInput(PC,false,false,false,false,false);
            UE_LOG(LogTemp,Display,TEXT("Undercroft panel waits for pad release %s"),Waited && !Block?TEXT("PASS"):TEXT("FAIL"));
            Rain=0;ApplyRain(true);
        }
        if(Frame==265){Rain=450;LastRain=450;ApplyRain();}
        if(Frame==290){Rain=1000;LastRain=1000;ApplyRain();}
        if(Frame==325){SetActorLocationAndRotation(FVector(-602,34,0),FRotator(0,177,0));Camera->SetRelativeLocationAndRotation(FVector(0,0,154),FRotator(-16,0,0));}
        if(Frame==350){SetActorLocationAndRotation(FVector(-340,118,0),FRotator(0,105,0));Camera->SetRelativeLocationAndRotation(FVector(0,0,146),FRotator(-14,0,0));}
        if(Frame==375){SetActorLocationAndRotation(FVector(-402,-300,0),FRotator(0,-100,0));Camera->SetRelativeLocationAndRotation(FVector(0,0,122),FRotator(-29,0,0));}
        if(Frame==400){SetActorLocationAndRotation(FVector(-532,-263,0),FRotator(0,47,0));Camera->SetRelativeLocationAndRotation(FVector(0,0,164),FRotator(-12,0,0));}
        if(Frame==425){SetActorLocationAndRotation(FVector(-35,60,0),FRotator(0,1,0));Camera->SetRelativeLocationAndRotation(FVector(0,0,160),FRotator(-19,0,0));}
        if(Frame==450){SetActorLocationAndRotation(FVector(-200,100,0),FRotator(0,152,0));Camera->SetRelativeLocationAndRotation(FVector(0,0,139),FRotator(2,0,0));}
        if(Frame==475){SetActorLocationAndRotation(FVector(-622,132,0),FRotator(0,122,0));Camera->SetRelativeLocationAndRotation(FVector(0,0,152),FRotator(-14,0,0));}
        if(Frame==500){SetActorLocationAndRotation(FVector(-83,111,0),FRotator(0,39,0));Camera->SetRelativeLocationAndRotation(FVector(0,0,136),FRotator(-8,0,0));}
        if(Frame==525){SetActorLocationAndRotation(FVector(-222,-58,0),FRotator(0,5,0));Camera->SetRelativeLocationAndRotation(FVector(0,0,129),FRotator(-5,0,0));}
        if(Frame==550){SetActorLocationAndRotation(FVector(-222,-58,0),FRotator(0,5,0));Camera->SetRelativeLocationAndRotation(FVector(0,0,129),FRotator(-5,0,0));}
        if(Frame==565){
            Choose(Railing);
            bool Ok=Seat==Railing && !Undercroft::Free(Anchor,0.);
            for (auto Head:{FVector(10,23,122),FVector(-15,27,0),FVector(-21,2,178)}) {
                PlaceTracked(Head,61.);
                const auto Eye=GetActorTransform().TransformPosition(Head);
                Ok &= FVector2D::Distance(FVector2D(Eye),Anchor)<.01 && FMath::Abs(Eye.Z-(Head.Z<145.?166.:Head.Z))<.01;
            }
            Choose(Railing);
            Glide(FVector2D(0,1),.04f);
            Ok &= Seated && Anchor.Equals(FVector2D(161,12),.01);
            Choose((Seat+1)%ViewCount);
            Ok &= Seat==0 && Lift==0.;
            Choose(Railing);
            UE_LOG(LogTemp,Display,TEXT("Undercroft rail alignment, hold and cycle %s"),Ok?TEXT("PASS"):TEXT("FAIL"));
        }
        if(Frame==590)Camera->SetRelativeRotation(FRotator(-62,0,0));
        if(Frame==615)Camera->SetRelativeRotation(FRotator(-13,-83,0));
        if(Frame==640)Camera->SetRelativeRotation(FRotator(-13,76,0));
        if(Frame==665)Camera->SetRelativeRotation(FRotator(1,174,0));
        if(Frame==690){SetActorLocationAndRotation(FVector(-487,-294.6,0),FRotator(0,180,0));Camera->SetRelativeLocationAndRotation(FVector(0,0,151),FRotator(0,0,0));}
        if(Frame==715){SetActorLocationAndRotation(FVector(-450,-81,0),FRotator(0,180,0));Camera->SetRelativeLocationAndRotation(FVector(0,0,145),FRotator(0,0,0));}
        if(Frame==740)Choose(0);
        if(Frame==743 || Frame==773 || Frame==803 || Frame==833){
            const FVector Locations[]={FVector(-424.389,-321.245,149.174),FVector(-428,-265,210),FVector(-522,-39,162),FVector(-415,-333,113)};
            const FVector2D Angles[]={{-46.8,-62.6},{-49,-90},{-46,-35},{-51,-90}};
            const int I=(Frame-743)/30;
            SetActorLocationAndRotation(FVector(Locations[I].X,Locations[I].Y,0),FRotator(0,Angles[I].Y,0));
            Camera->SetRelativeLocationAndRotation(FVector(0,0,Locations[I].Z),FRotator(Angles[I].X,0,0));
        }
        if(Frame>=763 && Frame<=853 && (Frame-763)%30==0){
            const FString Dest=FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("Review")/FString::Printf(TEXT("View%d.png"),Frame+200));
            FScreenshotRequest::RequestScreenshot(Dest,false,false);
        }
        if(Frame==855)Choose(0);
        if(Frame==60 || (Frame>=85 && (Frame-85)%25==0 && Frame<=735)){
            const FString Dest=FPaths::ConvertRelativePathToFull(FPaths::ProjectDir()/TEXT("Review")/FString::Printf(TEXT("View%d.png"),Frame>=585?Frame+200:Frame));
            FScreenshotRequest::RequestScreenshot(Dest,false,false);
            UE_LOG(LogTemp,Display,TEXT("Undercroft view %d at %s"),Frame,*Camera->GetComponentLocation().ToString());
        }
        if(Frame==315){
            UE_LOG(LogTemp,Display,TEXT("Tracked %d express cars, rail audio %d"),Express.Num(),int(Rail.IsValid()));
            bool Ok=true;
            for(int Test:{437,0,1000}){
                SetRain(Test);Save();Rain=-1;Load();
                Ok=Ok&&!Dirty&&Rain==Test&&Seat==0&&(Test||LastRain==437);
            }
            UE_LOG(LogTemp,Display,TEXT("Undercroft settings round trip %s"),Ok?TEXT("passed"):TEXT("failed"));
        }
        if(Frame>=865 && (!TestPillows() || Frame>=1055)) FPlatformMisc::RequestExit(false);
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
                    && FMath::Abs(FRotator::NormalizeAxis(GetActorRotation().Yaw+117.-Undercroft::Seats[Seat].Yaw))<.01
                    && FMath::Abs(Eye.Z-(Head.Z<75.?Undercroft::Seats[Seat].Z:Head.Z))<.01;
            }
            Choose(Seat);
            UE_LOG(LogTemp,Display,TEXT("Undercroft origin test %s"),GoodPose?TEXT("PASS"):TEXT("FAIL"));
        }
        for(int I=0;I<2;++I) if(auto* ControllerPose=Grips[I].Wand.Get()){
            const double Sign=I?1.:-1.;
            ControllerPose->SetRelativeLocationAndRotation(FVector(50,Sign*19,101),FRotator(8,-Sign*12,0));
            (I?RightWand:LeftWand)->SetVisibility(true);
        }
    }
#endif
    if(Lost){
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
        LostFocus=HeldClick=false;return;
    }
    if(PanelInput(PC,Down(6),Down(7),Down(4),Down(5),Down(2)||Click)){ReleasePillows();HeldClick=Click;return;}
#if WITH_EDITOR
    if(TestPillows())return;
#endif
    if(Just(EKeys::P))ResetPillows();
    for(int I=0;I<2;++I){
        auto& G=Grips[I];
        auto* Wand=G.Wand.Get();
        Grip(G,Down(4+I),Stereo&&Wand&&Wand->IsTracked(),Wand?Wand->GetComponentTransform():FTransform::Identity);
    }
    if(Just(EKeys::R))SetRain(Rain?0:LastRain);
    for(int i=0;i<3;i++)if(Just(i==0?EKeys::Eight:i==1?EKeys::Six:EKeys::Seven))
        Slider(i+1,Levels[i+1]>5?5:20);
    if(Just(EKeys::Home)||Just(EKeys::One))Choose(0);
    else if(Just(EKeys::Two))Choose(1);
    else if(Just(EKeys::Three))Choose(2);
    else if(Just(EKeys::Four))Choose(3);
    else if(Just(EKeys::Five))Choose(Railing);
    else if(Just(EKeys::C))Choose((Seat+1)%ViewCount);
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
    if(Click&&!HeldClick){
        using Undercroft::EPad;
        EPad P=Undercroft::Gesture(Axis(1));
        if(P==EPad::Aim && Seat!=Railing)Aiming=true;
        else if(P==EPad::Next)Choose((Seat+1)%ViewCount);
        else if(P==EPad::Home)Choose(0);
        else if(P==EPad::Left||P==EPad::Right)Place(Eyes(),P==EPad::Left?-Snap:Snap);
    }
    HeldClick=Click;
    if(Aiming){
        if(!Pointer->IsTracked()||Dt>.15f){CancelMotion();return;}
        if(Click){Preview(Dt);return;}
        if(CanLand&&Undercroft::Free(Landing,Undercroft::Radius)){
            Anchor=Landing;Seated=false;Place(Anchor,0);
        }
        CancelMotion();return;
    }
    FVector2D Keys(int(Held(EKeys::D))-int(Held(EKeys::A)),int(Held(EKeys::W))-int(Held(EKeys::S)));
    if(!Click){
        // A deliberate pad click owns VR travel. Touch, keyboard and lost tracking cannot move the headset.
        if(Stereo){
            if(Down(2) && LeftAim->IsTracked())Glide(Axis(0),Dt);
        }else Glide(Keys,Dt);
    }
}
