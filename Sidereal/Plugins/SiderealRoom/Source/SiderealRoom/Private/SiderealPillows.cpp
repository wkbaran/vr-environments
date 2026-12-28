#include "SiderealControls.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "MotionControllerComponent.h"
#include "PhysicsEngine/PhysicsHandleComponent.h"
#include "PhysicalMaterials/PhysicalMaterial.h"

void ASiderealPawn::SetupLounge()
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
        if (!It->ActorHasTag("LoosePillow")){
            // FBX reimport can restore a convex hull across an entire group.
            // Only the explicit room supports below may block the throws.
            if(auto* Part=It->FindComponentByClass<UStaticMeshComponent>()){
                if(Part->GetStaticMesh() && Part->GetStaticMesh()->GetPathName().StartsWith(TEXT("/Game/Sidereal/Meshes/"))){
                    UE_LOG(LogTemp,Display,TEXT("Sidereal render part %s collision %d"),*Part->GetStaticMesh()->GetName(),int(Part->GetCollisionEnabled()));
                    Part->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                }
            }
            continue;
        }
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
    #include "Supports.inl"
    UE_LOG(LogTemp,Display,TEXT("Sidereal loose pillows %d, hand poses %d/%d"),Pillows.Num(),
        int(Grips[0].Wand.IsValid()),int(Grips[1].Wand.IsValid()));
}
void ASiderealPawn::Drop(FGrip& GripState)
{
    if (!GripState.Spring.IsValid()) return;
    auto* Body=GripState.Spring->GetGrabbedComponent();
    if (!IsValid(Body)) return;
    GripState.Spring->ReleaseComponent();
    Body->SetPhysicsLinearVelocity(Body->GetPhysicsLinearVelocity().GetClampedToMaxSize(235.));
    Body->SetPhysicsAngularVelocityInDegrees(Body->GetPhysicsAngularVelocityInDegrees().GetClampedToMaxSize(215.));
}


void ASiderealPawn::ReleasePillows()
{
    for (auto& G:Grips) { Drop(G); G.Pressed=true; }
}
void ASiderealPawn::ResetPillows()
{
    ReleasePillows();
    for (int32 I=0;I<Pillows.Num();++I) if (auto* C=Pillows[I].Get())
    {
        C->SetSimulatePhysics(false);
        C->SetWorldTransform(Homes[I],false,nullptr,ETeleportType::ResetPhysics);
    }
}
void ASiderealPawn::Grip(FGrip& GripState,bool Pressed,bool Tracked,const FTransform& Pose)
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
static TAutoConsoleVariable<int32> CVarTestPillows(TEXT("sidereal.TestPillows"),0,TEXT("Run the loose pillow test in desktop PIE"));
bool ASiderealPawn::TestPillows()
{
    if (TestStart<0) {
        if (!CVarTestPillows.GetValueOnGameThread() || Stereo || Pillows.Num()==0 || Pillows.Num()!=Homes.Num()) return false;
        CVarTestPillows.AsVariable()->Set(0,ECVF_SetByConsole);
        ResetPillows();
        TestStart=GetWorld()->GetTimeSeconds();
        TestGrabbed=Pillows.Num()==4;
        int32 Propped=0;
        for(const FTransform& Home:Homes) if(Home.GetLocation().X<0 && FMath::Abs(Home.GetUnitAxis(EAxis::Z).Z)<.45) ++Propped;
        TestGrabbed &= Propped==3;
    }
    const double T=GetWorld()->GetTimeSeconds()-TestStart;
    for(int I=0; I<Pillows.Num(); ++I) {
        const double D=T-I*1.8;
        if(D<0 || D>=1.8) continue;
        auto& G=Grips[I%2];
        FTransform Pose=Homes[I];
        Pose.AddToTranslation(FVector(0,0,28*FMath::Clamp((D-.1)*2.,0.,1.)));
        Grip(G,D>.05 && D<.9,true,Pose);
        if(D>.70 && D<.86) UE_LOG(LogTemp,Display,TEXT("Pillow %d held %d lift %.1f"),I,int(G.Spring->GetGrabbedComponent()==Pillows[I].Get()),Pillows[I]->GetComponentLocation().Z-Homes[I].GetLocation().Z);
        if(D>.70 && D<.86)TestGrabbed &= G.Spring->GetGrabbedComponent()==Pillows[I].Get()
            && FMath::Abs(Pillows[I]->GetComponentLocation().Z-Homes[I].GetLocation().Z-28.)<6.;
    }
    if(T>1.8*Pillows.Num()+.4) {
        for(int I=0;I<Pillows.Num();++I) {
            auto* C=Pillows[I].Get();
            UE_LOG(LogTemp,Display,TEXT("Throw %d simulated=%d height=%.2f speed=%.2f"),I,int(C->IsSimulatingPhysics()),C->GetComponentLocation().Z,C->GetPhysicsLinearVelocity().Size());
            // Once released a propped pillow can tip onto its broad face.
            const FVector P=C->GetComponentLocation();
            const bool Bed=Homes[I].GetLocation().X<0;
            const bool Resting=Bed ? (P.Z>=57. && P.Z<75. && P.X>=-175. && P.X<-98. && FMath::Abs(P.Y)<100.) :
                FMath::Abs(P.Z-Homes[I].GetLocation().Z)<3.;
            TestGrabbed &= C->IsSimulatingPhysics() && Resting && C->GetPhysicsLinearVelocity().Size()<12.;
        }
        for(auto& G:Grips) TestGrabbed &= !G.Spring->GetGrabbedComponent();
        ResetPillows();
        for(int I=0;I<Pillows.Num();++I){
            const bool Reset=Pillows[I]->GetComponentTransform().Equals(Homes[I],.01);
            UE_LOG(LogTemp,Display,TEXT("Pillow %d reset %d"),I,int(Reset));
            TestGrabbed &= Reset;
        }
        UE_LOG(LogTemp,Display,TEXT("Sidereal pillow test %s"),TestGrabbed?TEXT("PASS"):TEXT("FAIL"));
        TestStart=-1;
    }
    return true;
}
#endif
