#include "TerraceMovement.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "EnhancedPlayerInput.h"
#include "GameFramework/Pawn.h"
#include "InputAction.h"
#include "MotionControllerComponent.h"
#include "PhysicsEngine/PhysicsHandleComponent.h"
#include "PhysicalMaterials/PhysicalMaterial.h"

void UTerraceMovement::SetupLounge()
{
    for (auto& Hand:Grips) { Drop(Hand); Hand=FGrip{}; }
    TInlineComponentArray<UMotionControllerComponent*> Wands(Player.Get());
    for (auto* Wand:Wands)
    {
        FName Source=Wand->GetTrackingMotionSource();
        if (Source=="LeftGrip") Grips[0].Wand=Wand;
        if (Source=="RightGrip") Grips[1].Wand=Wand;
    }
    for (auto& Hand:Grips)
    {
        auto* Spring=NewObject<UPhysicsHandleComponent>(Player.Get());
        Spring->RegisterComponent();
        Spring->SetInterpolationSpeed(24.f);
        Spring->SetLinearStiffness(2400.f);
        Spring->SetLinearDamping(84.f);
        Spring->SetAngularStiffness(1150.f);
        Spring->SetAngularDamping(69.f);
        Hand.Spring=Spring;
    }
    if (Pillows.Num()) return;
    auto* Linen=NewObject<UPhysicalMaterial>(this);
    Linen->Friction=.85f; Linen->Restitution=.025f;
    for (TActorIterator<AActor> It(GetWorld());It;++It)
    {
        if (It->ActorHasTag("GasFlame")) HearthLight=It->FindComponentByClass<UPointLightComponent>();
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
    auto* Supports=GetWorld()->SpawnActor<AActor>();
    auto Box=[this,Supports](double X,double Y,double Z,double Dx,double Dy,double Dz,double Yaw=0.)
    {
        auto* C=NewObject<UBoxComponent>(Supports);
        C->SetMobility(EComponentMobility::Static);
        C->SetWorldLocation(Base+FVector(X,Y,Z));
        C->SetWorldRotation(FRotator(0,Yaw,0));
        C->InitBoxExtent(.5*FVector(Dx,Dy,Dz));
        C->SetCollisionObjectType(ECC_WorldStatic);
        C->SetCollisionResponseToAllChannels(ECR_Ignore);
        C->SetCollisionResponseToChannel(ECC_PhysicsBody,ECR_Block);
        C->SetCollisionEnabled(ECollisionEnabled::PhysicsOnly);
        C->SetCanEverAffectNavigation(false);
        C->RegisterComponent();
    };
    if (NewPerch)
    {
        // Independent seat footprints from the same generator as the new FBXs.
        for (const auto& S:Terrace::SeatSupports) Box(S[0],S[1],S[2],S[3],S[4],S[5],S[6]);
        for (const auto& Support:Terrace::PerchSupports) Box(Support[0],Support[1],Support[2],Support[3],Support[4],Support[5]);
        Box(-304,0,105,10,475,210);Box(235,0,52,8,475,104);
        Box(-40,-238,52,548,8,104);Box(-40,238,52,548,8,104);
        UE_LOG(LogTemp,Display,TEXT("Tideglass perch: %d movable pillows and its own collision supports"),Pillows.Num());
        return;
    }
    Box(-35,0,-2,540,487,12); Box(-97,0,4.75,224,300,4);
    Box(-229,0,30,118,234,60); Box(-279,0,84,30,232,60);
    for (int S:{-1,1})
    {
        Box(-233,124*S,45,111,23,86);
        Box(-35,144*S,30,228,96,60);
        Box(-35,184*S,81,227,30,56);
        Box(-159,145*S,43,24,104,82); Box(89,145*S,43,24,104,82);
        Box(-197,192*S,20,42,42,34); Box(-197,192*S,51,17,17,28);
        Box(-35,240*S,104,542,8,208);
        Box(175,201*S,33,71,61,65); Box(-270,198*S,32,62,69,64);
    }
    Box(-300,0,105,10,480,210); Box(230,0,51,7,480,102);
    Box(-29,-124,61,101,57,6);
    Box(-72,0,23,70,115,39);
    Box(-70,0,55,32,32,24); Box(-72,36,46.5,30,33,8);
    Box(-78,-37,44,40,34,3); Box(-83,-40,50,10,10,10);
    Box(-66,-30,49,10,10,9); Box(-47,-43,51,11,11,17);
    Box(118,-69,24,24,24,40); Box(155,65,20,20,20,32); Box(147,140,20,19,19,32);
    UE_LOG(LogTemp,Display,TEXT("Lounge: %d pillows, Vive hands %d/%d, triggers %d/%d"),Pillows.Num(),
        int(Grips[0].Wand.IsValid()),int(Grips[1].Wand.IsValid()),int(GrabLeft!=nullptr),int(GrabRight!=nullptr));
}

void UTerraceMovement::Drop(FGrip& Hand)
{
    if (!Hand.Spring.IsValid()) return;
    auto* Body=Hand.Spring->GetGrabbedComponent();
    if (!IsValid(Body)) return;
    Hand.Spring->ReleaseComponent();
    Body->SetPhysicsLinearVelocity(Body->GetPhysicsLinearVelocity().GetClampedToMaxSize(235.));
    Body->SetPhysicsAngularVelocityInDegrees(Body->GetPhysicsAngularVelocityInDegrees().GetClampedToMaxSize(215.));
}

void UTerraceMovement::ResetPillows()
{
    for(int I=0;I<Pillows.Num();++I) Restore(I);
}

void UTerraceMovement::Restore(int32 I)
{
    if (auto* C=Pillows[I].Get())
    {
        for (auto& Hand:Grips) if (Hand.Spring.IsValid() && Hand.Spring->GetGrabbedComponent()==C) Drop(Hand);
        C->SetSimulatePhysics(false);
        C->SetWorldTransform(Homes[I],false,nullptr,ETeleportType::ResetPhysics);
    }
}

void UTerraceMovement::Grip(FGrip& Hand,bool Pressed,bool Tracked,const FTransform& Pose)
{
    const bool Start=Pressed && !Hand.Pressed;
    Hand.Pressed=Pressed;
    if (!Hand.Spring.IsValid()) return;
    if (!Tracked || !Pressed || Pose.ContainsNaN()) { Drop(Hand);return; }
    auto* Spring=Hand.Spring.Get();
    if (Start)
    {
        double Best=21.;
        UStaticMeshComponent* Target=nullptr;
        for (auto& Ref:Pillows)
        {
            auto* C=Ref.Get();
            if (!C || Grips[0].Spring->GetGrabbedComponent()==C || Grips[1].Spring->GetGrabbedComponent()==C) continue;
            const FTransform T=C->GetComponentTransform();
            const FVector Local=T.InverseTransformPositionNoScale(Pose.GetLocation()).GetAbs();
            const FVector Half=NewPerch ? T.GetScale3D().GetAbs()*C->GetStaticMesh()->GetBounds().BoxExtent : T.GetScale3D()*FVector(45,45,53);
            const double D=(Local-Half).ComponentMax(FVector::ZeroVector).Size()+.11*Local.Size();
            if (D<Best) { Best=D;Target=C; }
        }
        if (!Target) return;
        // Preserve the existing hand-to-pillow offset and wake only the selected throw.
        Hand.Offset=Target->GetComponentTransform().GetRelativeTransform(Pose);
        Target->SetSimulatePhysics(true);Target->WakeAllRigidBodies();
        Spring->GrabComponentAtLocationWithRotation(Target,NAME_None,Target->GetComponentLocation(),Target->GetComponentRotation());
    }
    if (auto* Body=Spring->GetGrabbedComponent())
    {
        const FTransform Goal=Hand.Offset*Pose;
        if (FVector::DistSquared(Body->GetComponentLocation(),Goal.GetLocation())>70.*70.) { Drop(Hand);return; }
        Spring->SetTargetLocationAndRotation(Goal.GetLocation(),Goal.Rotator());
    }
}

void UTerraceMovement::UpdateLounge(UEnhancedPlayerInput* Input)
{
    if (HearthLight && (Effects&2))
    {
        const double T=GetWorld()->GetTimeSeconds();
        HearthLight->SetIntensity(116.+5.*FMath::Sin(4.13*T)+3.*FMath::Sin(7.71*T)+2.*FMath::Sin(11.36*T));
    }
    if (!Input || !Pillows.Num() || PanelOpen || BlockUntilUp) return;
    for (int I=0;I<2;I++)
    {
        auto& Hand=Grips[I];
        auto* Wand=Hand.Wand.Get();
        auto* Action=I==0?GrabLeft.Get():GrabRight.Get();
        bool Tracked=Wand && Wand->IsTracked();
#if !UE_BUILD_SHIPPING
        if (TestingLounge) Tracked=Wand && SimulateTracking;
#endif
        Grip(Hand,Action && Input->GetActionValue(Action).Get<bool>(),Tracked,Wand?Wand->GetComponentTransform():FTransform::Identity);
    }
    for (int32 I=0;I<Pillows.Num();++I)
        if (auto* C=Pillows[I].Get(); C && C->IsSimulatingPhysics())
        {
            const FVector P=C->GetComponentLocation()-Base;
            if (P.Z< -24 || P.X>253 || P.X< -312 || FMath::Abs(P.Y)>252) Restore(I);
        }
}

#if !UE_BUILD_SHIPPING
void UTerraceMovement::TestLounge(UEnhancedPlayerInput* Input)
{
    auto Check=[&](bool Ok,const TCHAR* Label){
        if (!Ok) ++Failures;
        UE_LOG(LogTemp,Display,TEXT("LOUNGE %s %s"),Ok?TEXT("PASS"):TEXT("FAIL"),Label);
    };
    if (!Step)
    {
        Check(Pillows.Num()==(NewPerch?4:10) && Grips[0].Wand.IsValid() && Grips[1].Wand.IsValid() && GrabLeft && GrabRight && HearthLight,TEXT("fixture and both controllers"));
        if (Failures) { FPlatformMisc::RequestExitWithStatus(false,1);return; }
        if (NewPerch) Picked=0;
        else for (int I=0;I<Homes.Num();I++) if ((Homes[I].GetLocation()-Base-FVector(-32,136,76)).Size()<2.) Picked=I;
        if (Picked<0) {FPlatformMisc::RequestExitWithStatus(false,1);return;}
        Began=GetWorld()->GetTimeSeconds();Step=1;
    }
    auto* C=Pillows[Picked].Get();
    double Time=GetWorld()->GetTimeSeconds()-Began;
    const FVector Home=Homes[Picked].GetLocation();
    const FVector Up=NewPerch?Home+FVector(0,0,80):Base+FVector(-32,136,144);
    const FVector Over=Base+(NewPerch?FVector(102,72,138):FVector(24,15,138));
    FVector D=C->GetComponentLocation()-Base;
    auto Hold=[&](int I,FVector Goal){
        Grips[I].Wand->SetWorldLocationAndRotation(Goal,FRotator::ZeroRotator);
        Input->InjectInputForAction(I==0?GrabLeft.Get():GrabRight.Get(),FInputActionValue(true));
    };
    SimulateTracking=true;
    if (Time<.45) Hold(1,Home);
    else if (Time<1.25) Hold(1,FMath::Lerp(Home,Up,(Time-.45)/.8));
    else if (Time<2.55) Hold(1,FMath::Lerp(Up,Over,FMath::Min(1.,(Time-1.25)/1.1)));
    if (Step==1 && Time>2.42)
    {
        Check(Grips[1].Spring->GetGrabbedComponent()==C && (C->GetComponentLocation()-Over).Size()<14.,TEXT("right trigger lifts and carries"));
        Step=2;
    }
    if (Step==2 && Time>4.35)
    {
        UE_LOG(LogTemp,Display,TEXT("Lounge drop %s"),*D.ToString());
        Check(!Grips[1].Spring->GetGrabbedComponent() && D.Z>9 && D.Z<37 && C->GetPhysicsLinearVelocity().Size()<20,TEXT("release and floor settling"));
        Step=3;
    }
    if (Step==3)
    {
        Hold(0,C->GetComponentLocation());
        if (Time>4.75)
        {
            Check(Grips[0].Spring->GetGrabbedComponent()==C,TEXT("left trigger regrabs"));
            SimulateTracking=false; Step=4;
        }
    }
    else if (Step==4)
    {
        Check(!Grips[0].Spring->GetGrabbedComponent(),TEXT("tracking loss drops"));
        C->SetWorldLocation(Base+FVector(320,0,100),false,nullptr,ETeleportType::TeleportPhysics);
        Step=5;
    }
    else if (Step==5)
    {
        Check(C->GetComponentLocation().Equals(Home,.1) && !C->IsSimulatingPhysics(),TEXT("out of bounds recovery"));
        C->SetWorldLocation(Base+(NewPerch?FVector(-183,11,131):FVector(-218,0,131)),false,nullptr,ETeleportType::TeleportPhysics);
        C->SetSimulatePhysics(true);C->SetPhysicsLinearVelocity(FVector::ZeroVector);
        Step=6;
    }
    else if (Step==6 && Time>7.5)
    {
        // Test the contact against the actual seat plane. A flat linen pillow
        // comes to rest with its pivot about 9 cm above the cushion.
        const double Bottom=C->Bounds.Origin.Z-C->Bounds.BoxExtent.Z-Base.Z;
        const FVector Local=(D-FVector(-193.5734,5.4635,0)).RotateAngleAxis(-18.,FVector::UpVector);
        const double Speed=C->GetPhysicsLinearVelocity().Size();
        UE_LOG(LogTemp,Display,TEXT("Sofa pillow %s bottom %.2f speed %.2f"),*D.ToString(),Bottom,Speed);
        const bool OnSeat=NewPerch ? FMath::Abs(Local.X)<53.534 && FMath::Abs(Local.Y)<77.4
            && FMath::Abs(Bottom-53.5)<5. && D.Z>53.5 : D.Z>66 && D.Z<94;
        Check(OnSeat && Speed<20,TEXT("drop onto sofa settles above the seat"));
        UE_LOG(LogTemp,Display,TEXT("LOUNGE COMPLETE failures=%d"),Failures);
        FPlatformMisc::RequestExitWithStatus(false,Failures?1:0);Step=7;
    }
}
#endif
