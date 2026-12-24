#include "AmayaControls.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "MotionControllerComponent.h"
#include "PhysicsEngine/PhysicsHandleComponent.h"
#include "PhysicalMaterials/PhysicalMaterial.h"

void AAmayaPawn::SetupLounge()
{
    for (auto& GripState:Grips) { Drop(GripState); GripState=FGrip{}; }
    TInlineComponentArray<UMotionControllerComponent*> Wands(this);
    for (auto* Wand:Wands)
    {
        FName Source=Wand->GetTrackingMotionSource();
        if (Source=="LeftGrip") Grips[0].Wand=Wand;
        if (Source=="RightGrip") Grips[1].Wand=Wand;
    }
    for (auto& GripState:Grips)
    {
        auto* Spring=NewObject<UPhysicsHandleComponent>(this);
        Spring->RegisterComponent();
        Spring->SetInterpolationSpeed(24.f);
        Spring->SetLinearStiffness(2400.f);
        Spring->SetLinearDamping(84.f);
        Spring->SetAngularStiffness(1150.f);
        Spring->SetAngularDamping(69.f);
        GripState.Spring=Spring;
    }
    if (Pillows.Num()) return;
    auto* Linen=NewObject<UPhysicalMaterial>(this);
    Linen->Friction=.85f; Linen->Restitution=.025f;
    for (TActorIterator<AActor> It(GetWorld());It;++It)
    {
        if (!It->ActorHasTag("LoosePillow")) continue;
        UStaticMeshComponent* C=It->FindComponentByClass<UStaticMeshComponent>();
        if (!C) continue;
        Pillows.Add(C); Homes.Add(C->GetComponentTransform());
        C->SetCollisionObjectType(ECC_PhysicsBody);
        C->SetCollisionResponseToAllChannels(ECR_Ignore);
        C->SetCollisionResponseToChannel(ECC_PhysicsBody,ECR_Block);
        C->SetCollisionResponseToChannel(ECC_WorldStatic,ECR_Block);
        C->SetCollisionEnabled(ECollisionEnabled::PhysicsOnly);
        C->SetPhysMaterialOverride(Linen);
        C->SetMassOverrideInKg(NAME_None,.68f,true);
        C->SetLinearDamping(1.45f); C->SetAngularDamping(5.25f);
        C->SetUseCCD(true);
        C->SetMaxDepenetrationVelocity(NAME_None,68.f);
        C->SetPhysicsMaxAngularVelocityInDegrees(280.f);
    }
    if (!Pillows.Num()) return;
    // Only pillows interact with these simplified supports. The Vive pawn keeps its
    // existing floor, seat offsets and movement bounds. No scenery needs mesh collision.
    Supports=GetWorld()->SpawnActor<AActor>();
    auto Box=[this](double X,double Y,double Z,double Dx,double Dy,double Dz,double Yaw=0.)
    {
        auto* C=NewObject<UBoxComponent>(Supports.Get());
        C->SetMobility(EComponentMobility::Static);
        C->SetWorldLocation(FVector(X,Y,Z));
        C->SetWorldRotation(FRotator(0,Yaw,0));
        C->InitBoxExtent(.5*FVector(Dx,Dy,Dz));
        C->SetCollisionObjectType(ECC_WorldStatic);
        C->SetCollisionResponseToAllChannels(ECR_Ignore);
        C->SetCollisionResponseToChannel(ECC_PhysicsBody,ECR_Block);
        C->SetCollisionEnabled(ECollisionEnabled::PhysicsOnly);
        C->SetCanEverAffectNavigation(false);
        C->RegisterComponent();
    };
    Box(-230,0,-5,480,580,10);Box(-230,0,270,480,580,10);
    Box(-465,0,132,10,580,270);Box(5,0,132,10,580,270);
    for (int S:{-1,1}) Box(-230,S*285,132,480,10,270);
    Box(-274,-60,24.765,60.96,193.04,49.53);Box(-313,-60,38.5,15.3,198.5,77);
    Box(-250,228,23,81.3,58,46);Box(-71,259,39.6,114,42,79.2);
    Box(-46.5,-32.5,24.765,61,253,49.53);Box(-10.5,-32.5,29.45,15.5,252.4,58.9);
    Box(-9,-32.5,62,18,395,6.4);
    for (double Y:{-195.,130.}) Box(-39,Y,32,78,70,64);
    Box(-38,-203,84,32,32,40);Box(-38,128,89,35,35,50);
    Box(-159.5,-25.48,22.225,58,124,44.45);
    Box(-159.5,-49.88,52,41,41,15);Box(-159.5,6,46,36,40,3.1);
    UE_LOG(LogTemp,Display,TEXT("Amayadori loose pillows %d, hand poses %d/%d"),Pillows.Num(),
        int(Grips[0].Wand.IsValid()),int(Grips[1].Wand.IsValid()));
}
void AAmayaPawn::Drop(FGrip& GripState)
{
    if (!GripState.Spring.IsValid()) return;
    auto* Body=GripState.Spring->GetGrabbedComponent();
    if (!IsValid(Body)) return;
    GripState.Spring->ReleaseComponent();
    Body->SetPhysicsLinearVelocity(Body->GetPhysicsLinearVelocity().GetClampedToMaxSize(235.));
    Body->SetPhysicsAngularVelocityInDegrees(Body->GetPhysicsAngularVelocityInDegrees().GetClampedToMaxSize(215.));
}


void AAmayaPawn::ReleasePillows()
{
    for (auto& G:Grips) { Drop(G); G.Pressed=true; }
}
void AAmayaPawn::ResetPillows()
{
    ReleasePillows();
    for (int32 I=0;I<Pillows.Num();++I) if (auto* C=Pillows[I].Get())
    {
        C->SetSimulatePhysics(false);
        C->SetWorldTransform(Homes[I],false,nullptr,ETeleportType::ResetPhysics);
    }
}
void AAmayaPawn::Grip(FGrip& GripState,bool Pressed,bool Tracked,const FTransform& Pose)
{
    const bool Start=Pressed && !GripState.Pressed;
    GripState.Pressed=Pressed;
    if (!GripState.Spring.IsValid()) return;
    if (!Tracked || !Pressed || Pose.ContainsNaN()) { Drop(GripState);return; }
    auto* Spring=GripState.Spring.Get();
    if (Start)
    {
        double Best=13.;
        UStaticMeshComponent* Target=nullptr;
        for (auto& Ref:Pillows)
        {
            auto* C=Ref.Get();
            if (!C || Grips[0].Spring->GetGrabbedComponent()==C || Grips[1].Spring->GetGrabbedComponent()==C) continue;
            const FTransform T=C->GetComponentTransform();
            const FVector Local=T.InverseTransformPositionNoScale(Pose.GetLocation()).GetAbs();
            const FVector Half=C->GetStaticMesh()->GetBounds().BoxExtent;
            const double D=(Local-Half).ComponentMax(FVector::ZeroVector).Size()+.11*Local.Size();
            if (D<Best) { Best=D;Target=C; }
        }
        if (!Target) return;
        // Preserve the existing hand-to-pillow offset and wake only the selected throw.
        GripState.Offset=Target->GetComponentTransform().GetRelativeTransform(Pose);
        Target->SetSimulatePhysics(true);Target->WakeAllRigidBodies();
        Spring->GrabComponentAtLocationWithRotation(Target,NAME_None,Target->GetComponentLocation(),Target->GetComponentRotation());
    }
    if (auto* Body=Spring->GetGrabbedComponent())
    {
        const FTransform Goal=GripState.Offset*Pose;
        if (FVector::DistSquared(Body->GetComponentLocation(),Goal.GetLocation())>70.*70.) { Drop(GripState);return; }
        Spring->SetTargetLocationAndRotation(Goal.GetLocation(),Goal.Rotator());
    }
}


#if WITH_EDITOR
// Desktop PIE regression check. Exercise both springs and the real Chaos supports.
static TAutoConsoleVariable<int32> CVarTestPillows(TEXT("amaya.TestPillows"),0,TEXT("Run the four-pillow test in desktop PIE"));
bool AAmayaPawn::TestPillows()
{
    if (TestStart<0) {
        if (!CVarTestPillows.GetValueOnGameThread() || Stereo || Pillows.Num()!=4) return false;
        CVarTestPillows.AsVariable()->Set(0,ECVF_SetByConsole);
        ResetPillows();
        TestStart=GetWorld()->GetTimeSeconds();
        TestGrabbed=true;
    }
    const double T=GetWorld()->GetTimeSeconds()-TestStart;
    for(int I=0; I<4; ++I) {
        const double D=T-I*1.8;
        if(D<0 || D>=1.8) continue;
        auto& G=Grips[I%2];
        FTransform Pose=Homes[I];
        Pose.AddToTranslation(FVector(0,0,28*FMath::Clamp((D-.1)*2.,0.,1.)));
        Grip(G,D>.05 && D<.9,true,Pose);
        if(D>.70 && D<.86)TestGrabbed &= G.Spring->GetGrabbedComponent()==Pillows[I].Get()
            && Pillows[I]->GetComponentLocation().Z>Homes[I].GetLocation().Z+12.;
    }
    if(T>7.6) {
        for(int I=0;I<4;++I) {
            auto* C=Pillows[I].Get();
            UE_LOG(LogTemp,Display,TEXT("Throw %d simulated=%d height=%.2f speed=%.2f"),I,int(C->IsSimulatingPhysics()),C->GetComponentLocation().Z,C->GetPhysicsLinearVelocity().Size());
            TestGrabbed &= C->IsSimulatingPhysics() && C->GetComponentLocation().Z>54. && C->GetPhysicsLinearVelocity().Size()<12.;
        }
        for(auto& G:Grips) TestGrabbed &= !G.Spring->GetGrabbedComponent();
        ResetPillows();
        for(int I=0;I<4;++I) TestGrabbed &= Pillows[I]->GetComponentTransform().Equals(Homes[I],.01);
        UE_LOG(LogTemp,Display,TEXT("Amayadori pillow test %s"),TestGrabbed?TEXT("PASS"):TEXT("FAIL"));
        TestStart=-1;
    }
    return true;
}
#endif
