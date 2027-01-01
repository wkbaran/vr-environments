#include "SiderealControls.h"
#include "Misc/FileHelper.h"
#include "Engine/Texture2D.h"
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

namespace Sidereal {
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
FString File() {return FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/(FParse::Param(FCommandLine::Get(),TEXT("SiderealReview"))?TEXT("SiderealReviewSettings.ini"):TEXT("SiderealSettings.ini")));}
constexpr const TCHAR* Items[]={TEXT("Master"),TEXT("Brown"),TEXT("Thrum"),TEXT("Airflow"),TEXT("Flex")};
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


ASiderealMode::ASiderealMode(){DefaultPawnClass=ASiderealPawn::StaticClass();}
ASiderealPawn::ASiderealPawn(){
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
void ASiderealPawn::Load(){
    FConfigFile Config;
    Config.Read(Sidereal::File());
    auto Read=[&](const TCHAR* K,int V,int Hi){int N=V; Config.GetInt(TEXT("Room"),K,N);return FMath::Clamp(N,0,Hi);};
    Destination=Read(TEXT("Destination"),0,3);
    Transit=Read(TEXT("Transit"),2,3);
    Sky=Read(TEXT("Sky"),800,1000);
    Cabin=Read(TEXT("Cabin"),800,1000);
    Night=Read(TEXT("Night"),0,1)!=0;
    Fade=Night?1.f:0.f;
    for(int i=0;i<5;++i) Levels[i]=Read(Sidereal::Items[i],Defaults[i],20);
    Seat=0;
    Speed=Read(TEXT("Speed"),1,2);Turn=Read(TEXT("Turn"),1,2);
}
void ASiderealPawn::Save(){
    FConfigFile Config;
    auto Write=[&](const TCHAR* K,int N){Config.SetString(TEXT("Room"),K,*FString::FromInt(N));};
    Write(TEXT("Destination"),Destination);
    Write(TEXT("Transit"),Transit);
    Write(TEXT("Night"),Night?1:0);
    Write(TEXT("Sky"),Sky);Write(TEXT("Cabin"),Cabin);
    for(int i=0;i<5;++i)Write(Sidereal::Items[i],Levels[i]);
    Write(TEXT("Speed"),Speed);Write(TEXT("Turn"),Turn);
    const FString Path=Sidereal::File();
    Dirty=!(Config.Write(Path+TEXT(".tmp")) && IFileManager::Get().Move(*Path,*(Path+TEXT(".tmp")),true));
    SaveAt=GetWorld()->GetTimeSeconds()+2;
    if(Dirty)UE_LOG(LogTemp,Warning,TEXT("Sidereal settings save failed: %s"),*Path);
}
void ASiderealPawn::Changed(){Dirty=true; SaveAt=GetWorld()->GetTimeSeconds()+.3; Redraw();}
void ASiderealPawn::EndPlay(const EEndPlayReason::Type Reason){
    ReleasePillows();
    if(Supports.IsValid())Supports->Destroy();
    if(Dirty)Save();
    Super::EndPlay(Reason);
}
void ASiderealPawn::ApplyLevels(){
    for(auto& S:Sounds)if(auto* C=S.C.Get()){
        const float Gain=S.Base*Levels[0]*Levels[S.Index]/400.f;
        C->SetVolumeMultiplier(Gain);
        if(S.Index!=4 && Gain>0.f && !C->IsPlaying()) C->Play();
    }
    UpdateLight();
}
void ASiderealPawn::Dimmer(bool IsSky,int Value){
    int& V=IsSky?Sky:Cabin;
    int Next=FMath::Clamp(Value,0,1000);
    if(V==Next && (IsSky || !Night))return;
    if(!IsSky)Night=false;
    V=Next;
    UpdateLight();Changed();
}
void ASiderealPawn::UpdateLight(){
    const float T=Fade*Fade*(3.f-2.f*Fade);
    const float Bright=(1.f-T)*Cabin/800.f;
    const float Space=(1.f-.42f*T)*Sky/800.f*Shutter*Shutter*(3.f-2.f*Shutter);
    for(auto& L:Lights)if(auto* C=L.C.Get())C->SetIntensity(L.Base*(C->GetOwner()->ActorHasTag("Starlight") ? Space:Bright));
    for(auto& L:Lamps)if(auto* M=L.Get())M->SetScalarParameterValue(TEXT("Cabin"),Bright);
    for(auto& L:SkyMats)if(auto* M=L.Get())M->SetScalarParameterValue(TEXT("Astronomy"),Space);
}
void ASiderealPawn::LoadPlates(){
    const TCHAR* Names[]={TEXT("Deep"),TEXT("Veils"),TEXT("Plot"),
        TEXT("Emberfall"),TEXT("EmberfallDust"),TEXT("EmberfallPlot"),
        TEXT("Lacuna"),TEXT("LacunaDust"),TEXT("LacunaPlot"),
        TEXT("Vesper"),TEXT("VesperDust"),TEXT("VesperPlot")};
    for(const TCHAR* Name:Names){
        auto* Plate=LoadObject<UTexture2D>(nullptr,*FString::Printf(TEXT("/Game/Sidereal/Textures/T_%s"),Name));
        if(!Plate)UE_LOG(LogTemp,Error,TEXT("Missing Sidereal survey plate %s"),Name);
        Plates.Add(Plate);
    }
    if(Notebook.IsValid()){
        const TCHAR* Fields[]={TEXT("Deep"),TEXT("Emberfall"),TEXT("Lacuna"),TEXT("Vesper")};
        for(const TCHAR* Field:Fields){
            auto* Page=LoadObject<UTexture2D>(nullptr,*FString::Printf(TEXT("/Game/Sidereal/Textures/T_Log%s"),Field));
            if(!Page)UE_LOG(LogTemp,Error,TEXT("Missing observation log for %s"),Field);
            Spreads.Add(Page);
        }
    }
    SetSky(Destination);
    UE_LOG(LogTemp,Display,TEXT("Sidereal restored site %d"),ActiveSky);
}
void ASiderealPawn::SetSky(int Index){
    const int I=3*Index;
    if(!Survey.IsValid() || !Plot.IsValid() || !Plates.IsValidIndex(I+2) || !Plates[I] || !Plates[I+1] || !Plates[I+2]){
        Destination=FMath::Max(0,ActiveSky);
        ActiveSky=Destination;return;
    }
    Survey->SetTextureParameterValue(TEXT("Atlas"),Plates[I].Get());
    Survey->SetTextureParameterValue(TEXT("Dust"),Plates[I+1].Get());
    Plot->SetTextureParameterValue(TEXT("SurveyChart"),Plates[I+2].Get());
    if(Notebook.IsValid() && Spreads.IsValidIndex(Index) && Spreads[Index])
        Notebook->SetTextureParameterValue(TEXT("FieldLog"),Spreads[Index].Get());
    ActiveSky=Index;
}
void ASiderealPawn::AdvanceSky(float Dt){
    if(ActiveSky==Destination && Shutter==1.f)return;
    // A reversible fade through black avoids double images or a sudden change of scale.
    Shutter=FMath::FInterpConstantTo(Shutter,ActiveSky==Destination?1.f:0.f,FMath::Min(.1f,Dt),1.06f);
    if(Shutter==0.f)SetSky(Destination);
    UpdateLight();
}
void ASiderealPawn::ShipTick(float Dt){
    AdvanceSky(Dt);
    // A soft contact patch follows each prop, including in the shadow-free preset.
    static const FName Centers[]={TEXT("Cushion0"),TEXT("Cushion1"),TEXT("Cushion2"),TEXT("Cushion3")};
    for(int32 I=0;I<UE_ARRAY_COUNT(Centers) && I<Pillows.Num();++I){
        if(!Pillows[I].IsValid())continue;
        FVector P=Pillows[I]->GetComponentLocation();
        // An upright cushion contacts the throw along its lower edge.
        P.Z-=FMath::Max(0.,Pillows[I]->Bounds.BoxExtent.Z-10.);
        if(P.Equals(LastCushion[I],.04)) continue;
        LastCushion[I]=P;
        for(auto& Weak:Receivers)if(auto* Mat=Weak.Get())
            Mat->SetVectorParameterValue(Centers[I],FLinearColor(P.X,P.Y,P.Z,1.f));
    }
    const float Goal=Night?1.f:0.f;
    if(Fade!=Goal){Fade=FMath::FInterpConstantTo(Fade,Goal,Dt,.16f);UpdateLight();}
    const float Now=GetWorld()->GetTimeSeconds();
    static constexpr double Rates[]={0.,.28,1.,2.4};
    Passage+=FMath::Min(Dt,.125f)*Rates[Transit]*(1.-.78*Fade);
    if(Survey.IsValid())Survey->SetScalarParameterValue(TEXT("Passage"),float(Passage));
    if(Now>=NextFlex){
        TArray<int> Eligible;
        for(int i=0;i<Sounds.Num();i++)if(Sounds[i].Index==4&&i!=LastFlex&&Sounds[i].C.IsValid())Eligible.Add(i);
        if(Eligible.Num()&&Levels[4]&&Levels[0]){
            LastFlex=Eligible[FMath::RandRange(0,Eligible.Num()-1)];
            auto* C=Sounds[LastFlex].C.Get();
            C->SetPitchMultiplier(FMath::FRandRange(.89f,1.07f));
            C->Play();
        }
        NextFlex=Now+FMath::FRandRange(64.f,221.f);
    }
    if(Scanner.IsValid()){
        const float Phase=FMath::Fmod(Now,397.f);
        if(Phase>38.f && Phase<91.f) Scanner->SetActorRotation(FRotator(0.,23.*(1.-FMath::Cos((Phase-38.)*.11855)),0.));
    }
}
void ASiderealPawn::InitRoom(APlayerController* PC){
    SetupLounge();
    Load();
    PC->bAutoManageActiveCameraTarget=false;
    PC->SetViewTarget(this);
    Camera->SetFieldOfView(102.f);
    TMap<UMaterialInterface*,UMaterialInstanceDynamic*> Shared;
    for(TActorIterator<AActor> It(GetWorld());It;++It){
        if(It->ActorHasTag("Scanner"))Scanner=*It;
        if(auto* C=It->FindComponentByClass<UAudioComponent>()){
            if(auto* Sound=C->GetSound()){
                FName N=Sound->GetFName();
                int Index=N=="A_Brown"?1:N=="A_Thrum"?2:N=="A_Supply"||N=="A_Return"?3:4;
                Sounds.Add({C,C->VolumeMultiplier,Index});
            }
        }
        if(auto* L=It->FindComponentByClass<UPointLightComponent>())Lights.Add({L,L->Intensity});
        if(auto* C=It->FindComponentByClass<UStaticMeshComponent>()){
            for(int i=0;i<C->GetNumMaterials();i++){
                auto* Surface=C->GetMaterial(i);
                if(!Surface) continue;
                float Value;
                const bool Room=Surface->GetScalarParameterValue(FMaterialParameterInfo(TEXT("Cabin")),Value);
                const bool Space=Surface->GetScalarParameterValue(FMaterialParameterInfo(TEXT("Astronomy")),Value);
                if(!Room&&!Space) continue;
                auto*& M=Shared.FindOrAdd(Surface);
                if(!M){
                    M=UMaterialInstanceDynamic::Create(Surface,this);
                    if(Room)Lamps.Add(M);
                    FLinearColor Centre;
                    if(Surface->GetVectorParameterValue(FMaterialParameterInfo(TEXT("Cushion0")),Centre))Receivers.Add(M);
                    UTexture* Chart=nullptr;
                    if(Surface->GetTextureParameterValue(FMaterialParameterInfo(TEXT("SurveyChart")),Chart))Plot=M;
                    if(Surface->GetTextureParameterValue(FMaterialParameterInfo(TEXT("FieldLog")),Chart))Notebook=M;
                    if(Space)SkyMats.Add(M);
                    if(Surface->GetScalarParameterValue(FMaterialParameterInfo(TEXT("Passage")),Value))Survey=M;
                }
                C->SetMaterial(i,M);
            }
        }
    }
    NextFlex=GetWorld()->GetTimeSeconds()+FMath::FRandRange(33.f,79.f);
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
    LoadPlates();
    ApplyLevels();Choose(Seat);Ready=true;
    UE_LOG(LogTemp,Display,TEXT("Sidereal ready: %d sounds, %d lights, %d dimmable surfaces, %d sky materials"),Sounds.Num(),Lights.Num(),Lamps.Num(),SkyMats.Num());
}
void ASiderealPawn::Preview(float Seconds)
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
    Sidereal::FArc Arc;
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
FVector2D ASiderealPawn::Eyes()const{return FVector2D(Camera->GetComponentLocation());}
void ASiderealPawn::Place(FVector2D P,double Angle){
    if(FMath::Abs(Angle)>10. || FVector2D::Distance(P,Eyes())>20.)ReleasePillows();
    Align=0;MonitorUntil=0.;
    FVector2D Offset=Eyes()-FVector2D(GetActorLocation());
    FRotator R=GetActorRotation();R.Yaw+=Angle;
    SetActorLocationAndRotation(FVector(P-Offset.GetRotated(Angle),Lift),R,false,nullptr,ETeleportType::TeleportPhysics);
}
// Use a single tracking-space sample. The camera component can still contain
// the editor or previous frame's transform on the first VR Preview ticks.
void ASiderealPawn::PlaceTracked(const FVector& Head,double Heading){
    const auto& S=Sidereal::Seats[Seat];
    const FRotator Facing(0.,S.Yaw-Heading,0.);
    // Only the reclined preset and seated-to-standing port view override plausible tracked height.
    const bool Raise=(Seat==Port && Head.Z<145.) || Seat==2;
    Lift=Raise || Head.Z<75. || Head.Z>230. ? S.Z-Head.Z : 0.;
    const FVector2D Origin=Anchor-FVector2D(Facing.RotateVector(Head));
    SetActorLocationAndRotation(FVector(Origin,Lift),Facing,false,nullptr,ETeleportType::TeleportPhysics);
    const FVector Eye=GetActorTransform().TransformPosition(Head);
    UE_LOG(LogTemp,Display,TEXT("Sidereal seat %d aligned. Raw %s, eye %s, yaw %.1f"),Seat,*Head.ToString(),*Eye.ToString(),Heading+Facing.Yaw);
}
void ASiderealPawn::AlignStart(){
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
void ASiderealPawn::Choose(int I){
    static_assert(UE_ARRAY_COUNT(Sidereal::Seats)==ViewCount);
    if(I<0 || I>=ViewCount)return;
    Align=0;
    MonitorUntil=0.;
    Lift=0.;
    ReleasePillows();
    CancelMotion();
    const auto& S=Sidereal::Seats[I];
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
bool ASiderealPawn::AllowGlide(bool Down,bool Tracked){
    // A held pad must return to neutral after tracking loss.
    if(!Down)GlideBlocked=false;
    else if(!Tracked)GlideBlocked=true;
    return Down && Tracked && !GlideBlocked;
}
void ASiderealPawn::Glide(FVector2D Axis,float Dt){
    if(Seat==Port || Axis.ContainsNaN() || Axis.Size()<=.26 || Dt<=0 || Dt>.15f)return;
    if(Seated){
        auto& S=Sidereal::Seats[Seat];
        FVector2D Exit(S.ExitX,S.ExitY);
        if(!Sidereal::Free(Exit,Sidereal::Radius))return;
        Seated=false;Anchor=Exit;Lift=0.;
        if(!Stereo) Camera->SetRelativeLocation(FVector(0,0,155));
        Place(Anchor,0);return;
    }
    const FVector2D Head=Eyes();
    FVector2D Start=Sidereal::Slide(Anchor,Head-Anchor);
    auto Dir=FVector2D(Axis.Y,Axis.X).GetSafeNormal().GetRotated(Camera->GetComponentRotation().Yaw);
    const double Rate=(Speed==0?32.:Speed==1?56.:86.)*FMath::Clamp((Axis.Size()-.26)/.74,0.,1.);
    Anchor=Sidereal::Slide(Start,Dir*(Rate*FMath::Min(Dt,.05f)));
    Place(Head+(Anchor-Start),0);
}
void ASiderealPawn::CancelMotion(){
    Aiming=CanLand=false;
    if(Trail)Trail->SetVisibility(false);
}
#if WITH_EDITOR
// Exercise tracking-space placement and inspect controller scale without a headset.
static TAutoConsoleVariable<int32> CVarReviewWands(TEXT("sidereal.ReviewWands"),0,TEXT("Preview Vive grip poses in desktop PIE"));
#endif
void ASiderealPawn::Tick(float Dt){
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
    ShipTick(Dt);
    if(!Stereo && FParse::Param(FCommandLine::Get(),TEXT("SiderealReview")) && FParse::Param(FCommandLine::Get(),TEXT("RenderOffscreen"))){
        static int32 Frame=0;
        ++Frame;
        if(Frame==1){
            const FString Start=FString::Printf(TEXT("Site=%d Travel=%d Night=%d Sky=%d Cabin=%d Master=%d Speed=%d Turn=%d"),Destination,Transit,int(Night),Sky,Cabin,Levels[0],Speed,Turn);
            FFileHelper::SaveStringToFile(Start,*(FPaths::ProjectSavedDir()/TEXT("ReviewStart.txt")));
            Destination=0;SetSky(0);Passage=0;Transit=2;Night=false;Fade=0;Cabin=Sky=800;ApplyLevels();}
#if WITH_EDITOR
        // Render the actual port view at 24 samples per second, independent of disk speed.
        if(FParse::Param(FCommandLine::Get(),TEXT("SiderealMotionStudy"))){
            if(Frame==1){Choose(Port);Transit=0;}
            if(Frame>=48 && Frame<624){
                Passage=(Frame-48)/24.;
                Survey->SetScalarParameterValue(TEXT("Passage"),float(Passage));
                const FString Name=FString::Printf(TEXT("Motion/Port%04d.png"),Frame-48);
                FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/Name),false,false);
            }
            if(Frame>=630)FPlatformMisc::RequestExit(false);
            return;
        }
#endif
        if(Frame<=35){Passage=0;if(Survey.IsValid())Survey->SetScalarParameterValue(TEXT("Passage"),0.f);}
        if(Frame==38)Choose(1);
        if(Frame==55)Choose(2);
        if(Frame==72)Choose(3);
        if(Frame==89)Choose(Port);
        if(Frame==106){Choose(0);Night=true;Fade=1;UpdateLight();}
        if(Frame==123){Night=false;Fade=0;UpdateLight();Camera->SetRelativeRotation(FRotator(-9,180,0));}
        if(Frame==140){Choose(0);ShowPanel(true);}
        if(Frame==157){ShowPanel(false);Camera->SetRelativeRotation(FRotator(-38,39,0));}
        if(Frame==174){
            const bool ControlsOK=ReviewControls();
            FFileHelper::SaveStringToFile(ControlsOK?TEXT("PASS"):TEXT("FAIL"),*(FPaths::ProjectSavedDir()/TEXT("ReviewControls.txt")));
            UE_LOG(LogTemp,Display,TEXT("Sidereal controls test %s"),ControlsOK?TEXT("PASS"):TEXT("FAIL"));
            Choose(0);
            bool GoodPose=true;
            for(const FVector& Head:{FVector(167,-63,122),FVector(-108,213,0),FVector(0,0,163)}){
                PlaceTracked(Head,117.);
                const auto Eye=GetActorTransform().TransformPosition(Head);
                GoodPose &= FVector2D::Distance(FVector2D(Eye),Anchor)<.01
                    && FMath::Abs(FRotator::NormalizeAxis(GetActorRotation().Yaw+117.-Sidereal::Seats[Seat].Yaw))<.01
                    && FMath::Abs(Eye.Z-(Head.Z<75.?Sidereal::Seats[Seat].Z:Head.Z))<.01;
            }
            Choose(Seat);
            UE_LOG(LogTemp,Display,TEXT("Sidereal origin test %s"),GoodPose?TEXT("PASS"):TEXT("FAIL"));
            bool Ok=Survey.IsValid() && Sounds.Num()==10 && Pillows.Num()==4;
            for(int i=0;i<Port;i++){
                Choose(i); Glide({0.,1.},.02f);
                Ok&=!Seated && Sidereal::Free(Anchor,Sidereal::Radius);
            }
            for(int i=0;i<5;i++)Levels[i]=i*3;
            Night=true;Transit=3;Destination=3;Sky=439;Cabin=721; Save();Destination=0;Night=false;Transit=1;Sky=Cabin=0;for(auto& V:Levels)V=0;Load();
            Ok&=Transit==3&&Sky==439&&Cabin==721&&Night&&Destination==3;Destination=0;
            for(int i=0;i<5;i++)Ok&=Levels[i]==i*3;
            UE_LOG(LogTemp,Display,TEXT("Sidereal mix persistence and seat exits %s"),Ok?TEXT("PASS"):TEXT("FAIL"));
            for(int i=0;i<5;i++)Levels[i]=Defaults[i];
            Night=false;Fade=0;Transit=2;Sky=Cabin=800;ApplyLevels();Choose(0);Save();
        }
        if(Frame==180){Passage=60;Transit=0;}
        if(Frame==195){Passage=0;Camera->SetRelativeLocation(FVector(0,12,129));}
        if(Frame==211){Choose(0);Camera->SetRelativeRotation(FRotator(-27,-56,0));}
        if(Frame==227){Choose(0);Camera->SetRelativeRotation(FRotator(-17,58,0));}
        if(Frame==243){Choose(0);Camera->SetRelativeRotation(FRotator(39,0,0));}
        if(Frame==259){Choose(0);Passage=0;Transit=0;}
        if(Frame==276)Camera->SetRelativeRotation(FRotator(-3.,.1,0.));
        if(Frame==291){Choose(1);Camera->SetRelativeRotation(FRotator(-57.,36.,0.));}
        if(Frame==308){Choose(0);Transit=2;}
        if(Frame==488){Choose(0);Camera->SetRelativeLocationAndRotation(FVector(115,-158,175),FRotator(0,-90,0));}
        if(Frame==508){Choose(0);Camera->SetRelativeLocationAndRotation(FVector(218,129,171),FRotator(11,38,0));}
        if(Frame==528){Choose(0);Camera->SetRelativeLocationAndRotation(FVector(200,-80,121),FRotator(16,32,0));}
        if(Frame==548){Choose(0);Camera->SetRelativeLocationAndRotation(FVector(115,-100,156),FRotator(0,-90,0));}
        if(Frame==568){Choose(0);Passage=0;Transit=0;}
        if(Frame==570 || Frame==630 || Frame==690 || Frame==750){
            const int Target=((Frame-570)/60+1)%4;
            Activate(DestinationButton+Target);
            for(int k=0;k<150;k++)AdvanceSky(.017f);
            bool Ok=Plot.IsValid()&&Survey.IsValid()&&ActiveSky==Target&&Shutter==1.f&&Plates.Num()==12;
            UTexture* Map=nullptr;
            Ok=Ok && Survey->GetTextureParameterValue(FMaterialParameterInfo(TEXT("Atlas")),Map) && Map && Map==Plates[3*Target].Get()
                && Survey->GetTextureParameterValue(FMaterialParameterInfo(TEXT("Dust")),Map) && Map && Map==Plates[3*Target+1].Get()
                && Plot->GetTextureParameterValue(FMaterialParameterInfo(TEXT("SurveyChart")),Map) && Map && Map==Plates[3*Target+2].Get();
            if(Notebook.IsValid()){
                bool PageOK=Spreads.Num()==4 && Spreads[Target] && Notebook->GetTextureParameterValue(FMaterialParameterInfo(TEXT("FieldLog")),Map) && Map==Spreads[Target].Get();
                UE_LOG(LogTemp,Display,TEXT("Sidereal log %d test %s"),Target,PageOK?TEXT("PASS"):TEXT("FAIL"));
                Ok&=PageOK;
            }
            UE_LOG(LogTemp,Display,TEXT("Sidereal site %d test %s"),Target,Ok?TEXT("PASS"):TEXT("FAIL"));
            Choose(0);
        }
        if(Frame==590||Frame==650||Frame==710)Choose(Port);
        if(Frame==610||Frame==670||Frame==730)Choose(3);
        if(Frame==758)Save();
        if(Frame==774){Choose(0);Camera->SetRelativeLocationAndRotation(FVector(67,59,89),FRotator(-38,34,0));}
        if(Frame==793){Choose(0);Camera->SetRelativeLocationAndRotation(FVector(89,81,90),FRotator(-74,0,0));}
        if(Frame==812){Choose(0);Camera->SetRelativeLocationAndRotation(FVector(73,82,72),FRotator(-19,2,0));}
        if(Frame==831){Choose(0);Camera->SetRelativeLocationAndRotation(FVector(122,99,79),FRotator(-34,-144,0));}
        if(Frame==850){Choose(0);Camera->SetRelativeLocationAndRotation(FVector(67,59,89),FRotator(-38,34,0));Night=true;Fade=1;UpdateLight();}
        // Matched views of the bed, including the two returns, and each open spread.
        if(Frame==870){Night=false;Fade=0;UpdateLight();Choose(0);Camera->SetWorldLocationAndRotation(FVector(-93.84,-157.37,161.75),FRotator(-37,130.8,0));}
        if(Frame==885){Choose(0);Camera->SetWorldLocationAndRotation(FVector(-130,161,96),FRotator(-28,-104,0));}
        if(Frame==900){Choose(0);Camera->SetWorldLocationAndRotation(FVector(-124,-154,86),FRotator(-23,110,0));}
        if(Frame==915){Choose(0);Camera->SetWorldLocationAndRotation(FVector(12,-133,112),FRotator(-28,144,0));}
        if(Frame==930){Choose(0);Camera->SetWorldLocationAndRotation(FVector(-101,8,105),FRotator(-32,-30,0));}
        if(Frame==945){Choose(0);Camera->SetWorldLocationAndRotation(FVector(-63,0,99),FRotator(-14,180,0));}
        if(Frame>=960 && Frame<=1005 && Frame%15==0){
            Destination=(Frame-960)/15;SetSky(Destination);Choose(0);
            Camera->SetWorldLocationAndRotation(FVector(127,203.6,82),FRotator(-51,0,0));
        }
        if(Frame==1020){Choose(0);Camera->SetWorldLocationAndRotation(FVector(128,188,64),FRotator(-14,42,0));}
        if(Frame>=1035 && Frame<=1095 && Frame%15==0){
            Destination=0;SetSky(0);Choose(0);Passage=(Frame-1035)*.5;
            Survey->SetScalarParameterValue(TEXT("Passage"),float(Passage));
        }
        if(Frame==769 && FParse::Param(FCommandLine::Get(),TEXT("SiderealTestResume"))){Destination=2; Save();}
        if((Frame>=35 && Frame<=171 && (Frame-35)%17==0)||Frame==192||Frame==208||Frame==224||Frame==240||Frame==256||Frame==273||Frame==288||Frame==306||Frame==504||Frame==524||Frame==544||Frame==564||Frame==789||Frame==808||Frame==827||Frame==846||Frame==865||(Frame>=882&&Frame<=1107&&(Frame-882)%15==0)||(Frame>=586&&Frame<=766&&(Frame-586)%20==0)){
            const FString Dest=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Review")/FString::Printf(TEXT("View%d.png"),Frame));
            FScreenshotRequest::RequestScreenshot(Dest,false,false);
        }
#if WITH_EDITOR
        if(Frame>310)TestPillows();
#endif
        if(Frame>=1113)FPlatformMisc::RequestExit(false);
        return;
    }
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
                    && FMath::Abs(FRotator::NormalizeAxis(GetActorRotation().Yaw+117.-Sidereal::Seats[Seat].Yaw))<.01
                    && FMath::Abs(Eye.Z-(Head.Z<75.?Sidereal::Seats[Seat].Z:Head.Z))<.01;
            }
            Choose(Seat);
            UE_LOG(LogTemp,Display,TEXT("Sidereal origin test %s"),GoodPose?TEXT("PASS"):TEXT("FAIL"));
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
        GlideBlocked=true;ReleasePillows();CancelMotion();if(Open)ShowPanel(false);LostFocus=true;return;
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
    if(Just(EKeys::N))Activate(NightButton);
    if(Just(EKeys::B))Activate(DestinationButton+(Destination+1)%4);
    for(int i=0;i<4;i++)if(Just(i==0?EKeys::Six:i==1?EKeys::Seven:i==2?EKeys::Eight:EKeys::Nine))
        Slider(i+1,Levels[i+1]?0:Defaults[i+1]);
    if(Just(EKeys::Home)||Just(EKeys::One))Choose(0);
    else if(Just(EKeys::Two))Choose(1);
    else if(Just(EKeys::Three))Choose(2);
    else if(Just(EKeys::Four))Choose(3);
    else if(Just(EKeys::Five))Choose(Port);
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
    const bool GlideReady=Stereo&&AllowGlide(Down(2),LeftAim->IsTracked());
    if(Click&&!HeldClick&&Pointer->IsTracked()){
        using Sidereal::EPad;
        EPad P=Sidereal::Gesture(Axis(1));
        if(P==EPad::Aim && Seat!=Port)Aiming=true;
        else if(P==EPad::Next)Choose((Seat+1)%ViewCount);
        else if(P==EPad::Home)Choose(0);
        else if(P==EPad::Left||P==EPad::Right)Place(Eyes(),P==EPad::Left?-Snap:Snap);
    }
    HeldClick=Click;
    if(Aiming){
        if(!Pointer->IsTracked()||Dt>.15f){CancelMotion();return;}
        if(Click){Preview(Dt);return;}
        if(CanLand&&Sidereal::Free(Landing,Sidereal::Radius)){
            Anchor=Landing;Seated=false;Lift=0.;Place(Anchor,0);
        }
        CancelMotion();return;
    }
    FVector2D Keys(int(Held(EKeys::D))-int(Held(EKeys::A)),int(Held(EKeys::W))-int(Held(EKeys::S)));
    if(!Click){
        // A deliberate pad click owns VR travel. Touch, keyboard and lost tracking cannot move the headset.
        if(Stereo){
            if(GlideReady)Glide(Axis(0),Dt);
        }else Glide(Keys,Dt);
    }
}
