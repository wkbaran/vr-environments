#include "TerraceMovement.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "UnrealClient.h"
#include "Components/TextRenderComponent.h"
#include "AudioDeviceManager.h"
#include "AudioMixerDevice.h"
#include "AudioThread.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/LocalPlayer.h"
#include "Engine/Engine.h"
#include "IXRTrackingSystem.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "EnhancedPlayerInput.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "Materials/MaterialInterface.h"
#include "MotionControllerComponent.h"
#include "Modules/ModuleManager.h"

IMPLEMENT_MODULE(FDefaultModuleImpl, TerraceMotion)
DEFINE_LOG_CATEGORY_STATIC(LogTerrace, Log, All);

using Terrace::EPad;
// Only touch the world's mixer. The default Windows playback and communications
// devices are independent, and the microphone is not an output candidate.
struct FTerraceAudioRoute
{
    Audio::FDeviceId MixerId;
    FString PriorId, RequestedId;
    bool OwnsRoute=false;
    explicit FTerraceAudioRoute(Audio::FDeviceId Id) : MixerId(Id) {}

    // All mutable route state lives on the audio thread. Requests finish asynchronously.
    template<class TPlatform>
    void Reconcile(TPlatform& Platform, bool Restore)
    {
        auto* Cache=Platform.GetDeviceInfoCache();
        if (!Cache) return;
        const auto Outputs=Cache->GetAllActiveOutputDevices();
        const auto Current=Platform.GetPlatformDeviceInfo();
        const auto Find=[&](const FString& Id) {
            return Outputs.FindByPredicate([&](const auto& D){ return D.DeviceId==Id; });
        };
        const auto* Strap=Outputs.FindByPredicate([](const auto& D){
            return !D.DeviceId.IsEmpty() && D.Name.Contains(TEXT("Beyond Audio Strap"),ESearchCase::IgnoreCase);
        });
        if (!Restore && Strap)
        {
            if (Current.DeviceId==Strap->DeviceId) return;
            if (Platform.RequestDeviceSwap(Strap->DeviceId,false,TEXT("Terrace VR headset")))
            {
                if (!OwnsRoute) PriorId=Current.DeviceId;
                RequestedId=Strap->DeviceId;
                OwnsRoute=true;
                UE_LOG(LogTerrace,Display,TEXT("VR mixer requested %s"),*Strap->Name);
            }
            return;
        }
        if (!OwnsRoute) return;
        // Respect an automatic backend failover or a later user selection.
        if (Current.DeviceId!=RequestedId && Find(Current.DeviceId))
        {
            OwnsRoute=false;
            return;
        }
        const auto* Prior=Restore ? Find(PriorId) : nullptr;
        const auto Default=Cache->FindDefaultOutputDevice();
        const FString Target=Prior ? Prior->DeviceId : (Default.IsSet() ? Default->DeviceId : FString());
        // Empty ID is Unreal's normal system-default route.
        if (Platform.RequestDeviceSwap(Target,false,TEXT("Terrace VR output fallback")))
            OwnsRoute=false;
    }
};

void UTerraceMovement::UpdateVRAudio(bool Active)
{
    const double Now=FPlatformTime::Seconds();
    if (!Active && !VRRoute) return;
    if (Active && VRRoute && Now<NextDeviceCheck) return;
    if (Active)
    {
        auto* Mixer=FAudioDeviceManager::GetAudioMixerDeviceFromWorldContext(GetWorld());
        if (!Mixer) return;
        if (!VRRoute || VRRoute->MixerId!=Mixer->DeviceID)
            VRRoute=MakeShared<FTerraceAudioRoute,ESPMode::ThreadSafe>(Mixer->DeviceID);
        NextDeviceCheck=Now+2.;
    }
    FAudioThread::RunCommandOnAudioThread([Route=VRRoute,Restore=!Active](){
        auto* Manager=FAudioDeviceManager::Get();
        if (!Manager) return;
        auto* Mixer=static_cast<Audio::FMixerDevice*>(Manager->GetAudioDeviceRaw(Route->MixerId));
        if (auto* Platform=Mixer ? Mixer->GetAudioMixerPlatform() : nullptr)
            Route->Reconcile(*Platform,Restore);
    });
    if (!Active) VRRoute.Reset();
}

void UTerraceMovement::Deinitialize()
{
    if(PanelDirty) SaveMix();
    UpdateVRAudio(false);
    Super::Deinitialize();
}

void UTerraceMovement::CancelVRGesture()
{
    Pad=EPad::Idle;
    CanLand=false;
    LastAim=-1.;
    if (Trail) Trail->SetVisibility(false);
    if (PanelOpen) ShowPanel(false);
    Dragging=Highlight=-1;
    Cursor={-1,-1};
    KeyFocus=MenuDown=BlockUntilUp=false;
    MixDirection=0;
    WaitForRelease=false;
    if (MixText) MixText->SetVisibility(false);
    for (int32 I=0;I<2;++I)
    {
        Drop(Grips[I]);
        Grips[I].Pressed=TriggerDown[I]=false;
    }
}

bool UTerraceMovement::VRInputBlocked(bool Active,bool Focused,UEnhancedPlayerInput* Input,APlayerController* PC)
{
    if (!Active && !WasVR) return false;
    // Also discard an aim when leaving stereo, before a synthetic release can land it.
    if (Active!=WasVR || !Focused)
    {
        if (Active!=WasVR || NeutralFrames==0) CancelVRGesture();
        WasVR=Active;
        NeutralFrames=Active ? 2 : 0;
        return true;
    }
    if (NeutralFrames==0) return false;
    // OpenXR can supply an empty frame before held actions are synchronized again.
    const auto Down=[Input](const UInputAction* Action){
        return Action && Input->GetActionValue(Action).Get<bool>();
    };
    bool Held=Down(MenuLeft)||Down(MenuRight)||Down(LeftPress)||Down(RightPress)||
              Down(GrabLeft)||Down(GrabRight)||Down(MixLeft)||Down(MixRight);
    for (const FKey& Key : {EKeys::W,EKeys::A,EKeys::S,EKeys::D,EKeys::Q,EKeys::E,EKeys::C,EKeys::Home,
        EKeys::F,EKeys::N,EKeys::P,EKeys::SpaceBar,EKeys::LeftMouseButton,EKeys::M,EKeys::Tab,EKeys::Enter,EKeys::Up,EKeys::Down,EKeys::Left,EKeys::Right,
        EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight})
        Held |= PC->IsInputKeyDown(Key);
    NeutralFrames=Held ? 2 : NeutralFrames-1;
    return true;
}


#if !UE_BUILD_SHIPPING
void UTerraceMovement::TestVRGuard(UEnhancedPlayerInput* Input,APlayerController* PC)
{
    auto Expect=[this](bool Ok,const TCHAR* Label){
        if (!Ok) ++Failures;
        UE_LOG(LogTerrace,Display,TEXT("VRCheck %s %s"),Ok?TEXT("PASS"):TEXT("FAIL"),Label);
    };
    auto Blocked=[&](bool Focus){ return VRInputBlocked(true,Focus,Input,PC); };
    if (FParse::Param(FCommandLine::Get(),TEXT("TerraceArcCheck")))
    {
        ++Step;
        if (Step==1)
        {
            Player->SetActorLocationAndRotation(Base+FVector(50.,-635.,0.),FRotator::ZeroRotator);
            Camera->SetRelativeLocationAndRotation(FVector(0,0,145),FRotator(-29.,-90.,0.));
        }
        Testing=SimulateTracking=true;
        const bool Obstacle=Step>77;
        const double Yaw=Obstacle ? 124. : -102.+FMath::Clamp(Step-34,0,38)*.62;
        if (Step==78)
        {
            Camera->SetRelativeLocationAndRotation(FVector(0,0,145),FRotator(-31.,124.,0.));
        }
        const FVector Hand=FVector(50.,-635.,103.)+FRotator(0.,Obstacle ? 124. : -90.,0.).RotateVector(FVector(42.,16.,0.));
        Pointer->SetWorldLocationAndRotation(Base+Hand,FRotator(Obstacle ? -18. : -4.,Yaw,0.));
        Preview(1.f/90.f);
        if (Step==32 || Step==50 || Step==51 || Step==52 || Step==69 || Step==96)
        {
            const auto Filename=FPaths::Combine(FPaths::ProjectSavedDir(),FString::Printf(TEXT("Arc%d.png"),Step));
            FScreenshotRequest::RequestScreenshot(Filename,false,false);
            UE_LOG(LogTerrace,Display,TEXT("AIM FRAME %d valid %d dest %s"),Step,int(CanLand),*Landing.ToString());
        }
        if (Step==102) FPlatformMisc::RequestExitWithStatus(false,0);
        return;
    }

    if (++Step<8) return;
    if (Step==8)
    {
        // Exercise the real component, arc, landing and visibility paths without XR hardware.
        const FTransform OldPointer=Pointer->GetComponentTransform();
        Testing=SimulateTracking=true;
        Trail->SetVisibility(false);
        const FVector TestOrigin(50.,-650.,110.);
        auto Aim=[&](double Yaw)
        {
            Pointer->SetWorldLocationAndRotation(Base+TestOrigin,FRotator(0.,Yaw,0.));
            Preview(1.f/90.f);
        };
        Aim(-90.);
        const FVector2D Center=Landing;
        Expect(CanLand && Trail->GetInstanceCount()>32 && Trail->IsVisible(),TEXT("clear teleport lane"));
        double MaxError=0.;
        for(int32 I=0; I<30; ++I)
        {
            Aim(-90.+(I%2 ? .17 : -.17));
            MaxError=FMath::Max(MaxError,(Landing-Center).Size());
        }
        Expect(CanLand && MaxError<.24,TEXT("damp alternating 0.17 degree tremor to under 2.4 mm"));
        Aim(-83.);
        Expect((Landing-Center).Size()>15.,TEXT("intentional turn responds in one frame"));
        Terrace::FArc Shown;
        Shown.Trace(StableOrigin,StableDirection,NewPerch);
        Expect(Shown.Valid==CanLand && (Landing-FVector2D(Shown.Path.Last())).Size()<.01,TEXT("marker and destination agree"));
        SimulateTracking=false;
        Preview(1.f/90.f);
        Expect(!CanLand && !Trail->IsVisible(),TEXT("tracking loss cancels teleport"));
        SimulateTracking=true;
        Aim(-90.);
        Expect(CanLand && (Landing-Center).Size()<.01,TEXT("tracking recovery resets filter"));
        Pointer->SetWorldLocationAndRotation(Base+FVector(50.,-650.,110.),FRotator(-5.,124.,0.));
        Preview(1.f/90.f);
        Expect(!CanLand && Trail->GetMaterial(0)==Bad,TEXT("island blocks teleport"));
        Pointer->SetWorldTransform(OldPointer);
        Testing=SimulateTracking=CanLand=false;
        Trail->SetVisibility(false);

        Expect(!VRRoute && !VRInputBlocked(false,false,Input,PC),TEXT("desktop bypass"));
        Blocked(true); Blocked(true); Blocked(true);
        Expect(!Blocked(true),TEXT("focused input"));
        ShowPanel(true);
        Dragging=2; CanLand=true; Pad=EPad::Aim; Trail->SetVisibility(true);
        Grips[0].Pressed=true; MixDirection=1;
        const auto Before=Anchor;
        Expect(Blocked(false) && !PanelOpen && Dragging==-1 && !CanLand && Pad==EPad::Idle &&
               !Trail->IsVisible() && !Grips[0].Pressed && MixDirection==0 && Anchor==Before,
               TEXT("dashboard cancels without moving"));
        Expect(Blocked(false),TEXT("unfocused input suppressed"));
        Input->InjectInputForAction(RightPress,FInputActionValue(true));
        return;
    }
    if (Step==9)
    {
        Expect(Blocked(true) && NeutralFrames==2 && Input->GetActionValue(RightPress).Get<bool>(),TEXT("held click blocks re-entry"));
        return;
    }
    Expect(Blocked(true) && Blocked(true) && !Blocked(true),TEXT("fresh input after release"));
    VRInputBlocked(false,false,Input,PC);
    struct FOutput {FString DeviceId, Name;};
    struct FTestMixer
    {
        FOutput Speakers{TEXT("base"),TEXT("Speakers (Realtek)")};
        FOutput Strap{TEXT("hmd"),TEXT("Speakers (Beyond Audio Strap)")};
        TArray<FOutput> Devices;
        FOutput Current=Speakers;
        int32 Requests=0;
        FTestMixer* GetDeviceInfoCache(){return this;}
        TArray<FOutput> GetAllActiveOutputDevices(){return Devices;}
        FOutput GetPlatformDeviceInfo(){return Current;}
        TOptional<FOutput> FindDefaultOutputDevice(){return Speakers;}
        bool RequestDeviceSwap(const FString& Id,bool,const TCHAR*){
            ++Requests;
            Current=Id==Strap.DeviceId?Strap:Speakers;
            return true;
        }
    } Fake;
    FTerraceAudioRoute Route(0);
    Fake.Devices.Add(Fake.Speakers);
    Route.Reconcile(Fake,false);
    Expect(!Fake.Requests,TEXT("no strap leaves default alone"));
    Fake.Devices.Add(Fake.Strap);
    Route.Reconcile(Fake,false);
    Route.Reconcile(Fake,false);
    Expect(Fake.Requests==1 && Fake.Current.DeviceId==TEXT("hmd"),TEXT("connect once"));
    Fake.Devices.Pop();
    Route.Reconcile(Fake,false);
    Expect(Fake.Current.DeviceId==TEXT("base"),TEXT("disconnect fallback"));
    Fake.Devices.Add(Fake.Strap);
    Route.Reconcile(Fake,false);
    Expect(Fake.Current.DeviceId==TEXT("hmd"),TEXT("reconnect"));
    Route.Reconcile(Fake,true);
    Expect(Fake.Current.DeviceId==TEXT("base"),TEXT("restore on VR exit"));
    UE_LOG(LogTerrace,Display,TEXT("VR CHECK COMPLETE failures=%d"),Failures);
    FPlatformMisc::RequestExitWithStatus(false,Failures?1:0);
}
#endif


TStatId UTerraceMovement::GetStatId() const
{
    RETURN_QUICK_DECLARE_CYCLE_STAT(UTerraceMovement, STATGROUP_Tickables);
}
bool UTerraceMovement::DoesSupportWorldType(EWorldType::Type Type) const
{
    return Type==EWorldType::Game || Type==EWorldType::PIE;
}

bool UTerraceMovement::Setup(APlayerController* PC,APawn* Pawn)
{
    auto* LS=ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer());
    auto* Bindings=Cast<UEnhancedInputComponent>(Pawn->InputComponent);
    Camera=Pawn->FindComponentByClass<UCameraComponent>();
    if (!LS || !Bindings || !Camera || !PC->PlayerInput) return false;
    TInlineComponentArray<UMotionControllerComponent*> Hands(Pawn);
    for (auto* Hand: Hands) if (Hand->GetTrackingMotionSource()==FName(TEXT("RightAim"))) Pointer=Hand;
    for (auto* Hand: Hands) if (Hand->GetTrackingMotionSource()==FName(TEXT("LeftAim"))) LeftAim=Hand;
    if (!Pointer) return false;
    const auto Load=[](const TCHAR* Name)
    {
        return LoadObject<UInputAction>(nullptr,*(FString(TEXT("/Game/Retreat/Movement/IA_Terrace"))+Name));
    };
    LeftAxis=Load(TEXT("Left2D")); RightAxis=Load(TEXT("Right2D"));
    LeftPress=Load(TEXT("LeftClick")); RightPress=Load(TEXT("RightClick"));
    GrabLeft=Load(TEXT("LeftHold")); GrabRight=Load(TEXT("RightHold"));
    MixLeft=Load(TEXT("LeftMix")); MixRight=Load(TEXT("RightMix"));
    MenuLeft=Load(TEXT("LeftMenu")); MenuRight=Load(TEXT("RightMenu"));
    auto* Context=LoadObject<UInputMappingContext>(nullptr,TEXT("/Game/Retreat/Movement/IMC_Terrace"));
    Good=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Retreat/Movement/M_Landing"));
    Bad=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Retreat/Movement/M_Blocked"));
    UStaticMesh* Cube=LoadObject<UStaticMesh>(nullptr,TEXT("/Engine/BasicShapes/Cube.Cube"));
    if (!LeftAxis || !RightAxis || !LeftPress || !RightPress || !Context || !Good || !Bad || !Cube)
    {
        UE_LOG(LogTerrace,Error,TEXT("Missing movement inputs or marker assets"));return false;
    }
    // Remove only the old locomotion callbacks, on this pawn in this level.
    TArray<uint32> Remove;
    for (const auto& B: Bindings->GetActionEventBindings())
    {
        const UInputAction* Input=B->GetAction();
        if (Input && (Input->GetFName()==TEXT("IA_Move") || Input->GetFName()==TEXT("IA_Turn") ||
            Input->GetFName()==TEXT("IA_Menu_Toggle_Left") || Input->GetFName()==TEXT("IA_Menu_Toggle_Right")))
            Remove.Add(B->GetHandle());
    }
    for (uint32 H: Remove) Bindings->RemoveBindingByHandle(H);
    LS->AddMappingContext(Context,50);
    Player=Pawn;
    Base=FVector::ZeroVector;
    NewPerch=GetWorld()->GetMapName().EndsWith(TEXT("L_Xpedition"));
    TrackingLift=0.;
    // PIE runs in the editor process and does not receive the standalone -nohmd flag.
    // Let the headset own the view in VR Preview even when its pose is still settling.
    const bool DesktopPIE=GetWorld()->WorldType==EWorldType::PIE && GEngine && !GEngine->IsStereoscopic3D()
        && (!GEngine->XRSystem.IsValid() || !GEngine->XRSystem->IsHeadTrackingAllowedForWorld(*GetWorld()));
    DesktopLook=NewPerch && (DesktopPIE || (!GIsEditor && FParse::Param(FCommandLine::Get(),TEXT("nohmd"))));
    if (DesktopLook)
    {
        PC->SetInputMode(FInputModeGameOnly().SetConsumeCaptureMouseDown(false));
        PC->bShowMouseCursor=false;
        Camera->bUsePawnControlRotation=false;
        Camera->SetRelativeLocationAndRotation(FVector(0,0,130),FRotator(-6,0,0));
    }
    SetupLounge();
    Trail=NewObject<UInstancedStaticMeshComponent>(Pawn);
    Trail->SetMobility(EComponentMobility::Movable);
    Trail->SetAbsolute(true,true,true);
    Trail->SetWorldLocation(Base);
    Trail->SetStaticMesh(Cube);Trail->SetCastShadow(false);
    Trail->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Trail->SetCanEverAffectNavigation(false);
    Trail->SetVisibility(false);
    Trail->RegisterComponent();
    Pad=EPad::Idle;CanLand=false;
    Choose(0);
    // The template can still have its desktop camera transform at BeginPlay.
    // Let OpenXR write an actual head pose before anchoring the eyes in VR.
    StartFrames=!DesktopLook && GEngine && GEngine->XRSystem.IsValid() ? 2 : 0;
#if !UE_BUILD_SHIPPING
    Testing=FParse::Param(FCommandLine::Get(),TEXT("TerraceTest")) && !GIsEditor && FParse::Param(FCommandLine::Get(),TEXT("nohmd"));
    TestingLounge=FParse::Param(FCommandLine::Get(),TEXT("LoungeTest")) && !GIsEditor && FParse::Param(FCommandLine::Get(),TEXT("nohmd"));
    TestingMix=FParse::Param(FCommandLine::Get(),TEXT("WeatherTest")) && !GIsEditor && FParse::Param(FCommandLine::Get(),TEXT("nohmd"));
    TestingPanel=FParse::Param(FCommandLine::Get(),TEXT("PanelTest")) && !GIsEditor && FParse::Param(FCommandLine::Get(),TEXT("nohmd"));
#endif
    SetupWeather();
    SetupPanel();
    UE_LOG(LogTerrace,Display,TEXT("Terrace ready. %d Vive bindings, %d original movement callbacks retired. Bridge floor clearance %.1f cm."),Context->GetMappings().Num(),Remove.Num(),Terrace::Radius);
    return true;
}

FVector2D UTerraceMovement::Eyes() const
{
    return FVector2D(Camera->GetComponentLocation()-Base);
}
void UTerraceMovement::Place(FVector2D P,double Height,double RotationDelta)
{
    if (FMath::Abs(RotationDelta)>1. || (Eyes()-P).Size()>12.)
        for (auto& Hand:Grips) Drop(Hand);
    // Rotate the tracking origin around the eyes, preserving the tracked Z offset.
    const FVector2D Offset=Eyes()-FVector2D(Player->GetActorLocation()-Base);
    const FVector2D Origin=P-Offset.GetRotated(RotationDelta);
    FRotator R=Player->GetActorRotation();R.Yaw+=RotationDelta;
    Player->SetActorLocationAndRotation(Base+FVector(Origin,Height+TrackingLift),R,false,nullptr,ETeleportType::TeleportPhysics);
}
void UTerraceMovement::AlignStart(bool Tracked)
{
    if (!StartFrames) return;
    // A resting headset can initially report a zero-height inverted pose.
    // Keep the preview visible and anchor again once upright and tracked.
    if (StartFrames<0)
    {
        if (!Tracked || Camera->GetUpVector().Z<.65) {StartFrames=-12;return;}
        if (++StartFrames==0) Choose(0);
        return;
    }
    if (!Tracked) {StartFrames=2;return;}
    if (--StartFrames==0)
    {
        Choose(0);
        if (NewPerch && Camera->GetUpVector().Z<0.) StartFrames=-12;
        UE_LOG(LogTerrace,Display,TEXT("Back couch aligned. Eyes %s, yaw %.2f"),*Eyes().ToString(),Camera->GetComponentRotation().Yaw);
    }
}
void UTerraceMovement::Choose(int32 I)
{
    StartFrames=0;
    const auto& V=Terrace::ViewAt(I,NewPerch);
    if (NewPerch && !DesktopLook && GEngine && GEngine->XRSystem.IsValid())
    {
        const double RawZ=Camera->GetComponentLocation().Z-Player->GetActorLocation().Z;
        TrackingLift=RawZ<75. || RawZ>230. ? 130.-RawZ : 0.;
        UE_LOG(LogTerrace,Display,TEXT("Seat %d tracked height %.1f lift %.1f"),I,RawZ,TrackingLift);
    }
    if (DesktopLook) Camera->SetRelativeRotation(FRotator(I==5?-12:-6,0,0));
    View=I;Anchor=FVector2D(V.X,V.Y);Seated=I!=2 && I!=5;
    Place(Anchor,I==5 ? 85. : 0.,V.Yaw-Camera->GetComponentRotation().Yaw);
}
void UTerraceMovement::Walk(FVector2D Direction,float Seconds)
{
    const double Amount=Direction.Size();
    if (Amount<.26) return;
    if (Seated || View==5)
    {
        const int32 Leaving=View;
        // Leave the cushion in one step, never traverse the seat or the table.
        const auto& V=Terrace::ViewAt(Leaving,NewPerch);
        const FVector2D Exit(V.ExitX,V.ExitY);
        if (Terrace::Free(Exit,Terrace::Radius,NewPerch))
        {
            if (View==5) View=0; Seated=false;Anchor=Exit;Place(Exit,Terrace::Floor(Exit,NewPerch),0);
        }
        return;
    }
    // Tracked head motion can cross the clearance boundary between frames.
    // Keep a valid floor contact even while leaning. Apply only the allowed
    // stick displacement to the eyes, never a correction to the physical lean.
    const FVector2D Head=Eyes();
    const FVector2D From=Terrace::Slide(Anchor,Head-Anchor,NewPerch);
    const FVector2D Axis=FVector2D(Direction.Y,Direction.X).GetSafeNormal().GetRotated(Camera->GetComponentRotation().Yaw);
    const double Speed=GlideRate()*FMath::Clamp((Amount-.26)/.74,0.,1.);
    Anchor=Terrace::Slide(From,Axis*(Speed*FMath::Clamp(Seconds,0.f,.05f)),NewPerch);
    Place(Head+(Anchor-From),Terrace::Floor(Anchor,NewPerch),0);
}
bool UTerraceMovement::HasAim() const
{
#if !UE_BUILD_SHIPPING
    if (Testing) return SimulateTracking;
#endif
    return IsValid(Pointer) && Pointer->IsTracked();
}
void UTerraceMovement::Preview(float Seconds)
{
    CanLand=false;
    if (!HasAim())
    {
        Trail->SetVisibility(false);
        return;
    }
    const FVector Origin=Pointer->GetComponentLocation()-Base;
    const FVector Direction=Pointer->GetForwardVector();
    // Restart on each press, tracking recovery, hitch or discontinuity. Filter the
    // ray, never the impact. Every shown point must come from the same trace.
    const double Travel=(Origin-StableOrigin).Size();
    const double TurnDelta=(Direction-StableDirection).Size();
    if (!Trail->IsVisible() || Seconds<=0.f || Seconds>.10f || Travel>12. || TurnDelta>.18)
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
        StableDirection=FMath::Lerp(StableDirection,Direction,Response((TurnDelta-.004)/.033)).GetSafeNormal();
    }
    Terrace::FArc Arc;
    Arc.Trace(StableOrigin,StableDirection,NewPerch);
    CanLand=Arc.Valid;
    UE_LOG(LogTerrace,VeryVerbose,TEXT("Aim from %s to %s valid %d"),*Arc.Path[0].ToString(),*Arc.Path.Last().ToString(),int(CanLand));
    Landing=FVector2D(Arc.Path.Last());
    TArray<FTransform> Parts;
    Parts.Reserve(Arc.Path.Num()+32);
    auto Segment=[&](FVector Start,FVector End,double Width)
    {
        const FVector D=End-Start;
        Parts.Emplace(D.Rotation(),(Start+End)*.5,FVector(D.Size()+.06,Width,Width)*.01);
    };
    const FVector EyesAt=Camera->GetComponentLocation()-Base;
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
            A.Z=Terrace::Floor(FVector2D(A),NewPerch)+1.6;B.Z=Terrace::Floor(FVector2D(B),NewPerch)+1.6;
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
void UTerraceMovement::Tick(float Seconds)
{
    Super::Tick(Seconds);
    UWorld* W=GetWorld();
    if (!W || !W->HasBegunPlay()) return;
    const FString MapName = W->GetMapName();
    if (!MapName.EndsWith(TEXT("L_Xpedition"))) return;
    APlayerController* PC=W->GetFirstPlayerController();
    if (!PC || !PC->IsLocalController() || !PC->GetPawn()) return;
    if (!Ready || Player!=PC->GetPawn()) {Ready=Setup(PC,PC->GetPawn());if (!Ready) return;}
    auto* Input=Cast<UEnhancedPlayerInput>(PC->PlayerInput);
    if (!Input || !Camera || !Trail) return;
    if (StartFrames && GEngine && GEngine->XRSystem.IsValid())
    {
        auto& XR=*GEngine->XRSystem;
        AlignStart(XR.IsHeadTrackingAllowedForWorld(*W) && XR.HasValidTrackingPosition());
    }
    if (PanelDirty && W->GetTimeSeconds()>=SaveAt) SaveMix();
    if (W->GetTimeSeconds()>=NextWeather) UpdateWeather(W->GetTimeSeconds());
    const bool Stereo=GEngine && GEngine->XRSystem.IsValid() && GEngine->IsStereoscopic3D()
        && !FParse::Param(FCommandLine::Get(),TEXT("nohmd"));
    UpdateVRAudio(Stereo);
    // Opt-in installed desktop smoke test. Never move an active headset.
    if (DesktopLook && !Stereo && FParse::Param(FCommandLine::Get(),TEXT("XpeditionSmoke")))
    {
        const FString Dir=FPaths::ProjectSavedDir()/TEXT("Review");
        if (++SmokeFrame==160 || SmokeFrame==270)
            FScreenshotRequest::RequestScreenshot(Dir/(SmokeFrame==160?TEXT("CabinHome.png"):TEXT("CabinPanel.png")),false,false);
        if (SmokeFrame==190) ShowPanel(true);
        if (SmokeFrame==290){
            const FString Result=FString::Printf(TEXT("%s view=%d panel=%d pillows=%d sources=%d fixtures=%d materials=%d"),
                *MapName,View,int(PanelOpen),Pillows.Num(),Layers.Num(),Fixtures.Num(),LampFaces.Num());
            FFileHelper::SaveStringToFile(Result,*(Dir/TEXT("CabinSmoke.txt")));
            FPlatformMisc::RequestExitWithStatus(false,0);
        }
        return;
    }
#if !UE_BUILD_SHIPPING
    if (DesktopLook && (FParse::Param(FCommandLine::Get(),TEXT("CabinReview")) ||
        FParse::Param(FCommandLine::Get(),TEXT("CabinCheck")) || FParse::Param(FCommandLine::Get(),TEXT("CabinReload"))))
    {CabinReview();return;}
    if (FParse::Param(FCommandLine::Get(),TEXT("TerraceVRCheck")) && !GIsEditor && FParse::Param(FCommandLine::Get(),TEXT("nohmd")))
    {
        TestVRGuard(Input,PC);
        return;
    }
#endif
    if (VRInputBlocked(Stereo,FApp::UseVRFocus() && FApp::HasVRFocus(),Input,PC))
    {
        UpdateLounge(nullptr); // animation only, no grab or other input
        return;
    }
    const bool InPanel=PanelInput(Input,PC);
#if !UE_BUILD_SHIPPING
    if (TestingPanel) TestPanel(Input);
#endif
    UpdateLounge(Input);
    FVector2D L=Input->GetActionValue(LeftAxis).Get<FVector2D>();
    FVector2D R=Input->GetActionValue(RightAxis).Get<FVector2D>();
    bool Click=Input->GetActionValue(RightPress).Get<bool>();
    bool Move=Input->GetActionValue(LeftPress).Get<bool>();
#if !UE_BUILD_SHIPPING
    if (TestingMix) TestMix(Input);
#endif
    if(Stereo){
        auto ReadyPad=[this](int Hand,bool Pressed,bool Tracked){
            if(!Tracked) LostPad[Hand]=true;
            else if(!Pressed) LostPad[Hand]=false;
            return Pressed && !LostPad[Hand];
        };
        Move=ReadyPad(0,Move,LeftAim && LeftAim->IsTracked());
        if(!HasAim() || LostPad[1]) CanLand=false;
        Click=ReadyPad(1,Click,HasAim());
    }
    const bool Mixing=!InPanel && Mix(Input,PC,L,R,Move,Click);
    if (Mixing)
    {
        CanLand=false;Trail->SetVisibility(false);Pad=EPad::Idle;
        Click=false;Move=false;
    }
    // Keyboard equivalents are also useful in desktop Play.
    const auto Held=[&](FKey Key){return PC->IsInputKeyDown(Key);};
    if(!InPanel && !Mixing){
        if(PC->WasInputKeyJustPressed(EKeys::P)) ResetPillows();
        if(PC->WasInputKeyJustPressed(EKeys::N)){Effects^=2;ApplyVisuals();SaveMix();}
        if(PC->WasInputKeyJustPressed(EKeys::F)) Choose(View);
        const FKey Views[]={EKeys::F1,EKeys::F2,EKeys::F3,EKeys::F4,EKeys::F5,EKeys::F6};
        for(int I=0;I<6;++I) if(PC->WasInputKeyJustPressed(Views[I])) Choose(I);
    }
    if (DesktopLook && !Stereo && !InPanel && !Mixing)
    {
        float DX=0, DY=0;
        PC->GetInputMouseDelta(DX,DY);
        const double Rate=80.*FMath::Min(Seconds,.05f);
        const double Yaw=.13*DX+Rate*(int(Held(EKeys::Right))-int(Held(EKeys::Left)));
        const double Pitch=.13*DY+Rate*(int(Held(EKeys::Up))-int(Held(EKeys::Down)));
        if (Yaw!=0. || Pitch!=0.)
        {
            FRotator Look=Camera->GetRelativeRotation();
            Look.Pitch=FMath::Clamp(Look.Pitch+Pitch,-85.,85.);
            Camera->SetRelativeRotation(Look);
            if (Yaw!=0.) Place(Eyes(),Player->GetActorLocation().Z-Base.Z,Yaw);
        }
    }
    const FVector2D Keyboard(int(Held(EKeys::D))-int(Held(EKeys::A)),int(Held(EKeys::W))-int(Held(EKeys::S)));
    if (!Keyboard.IsNearlyZero()) {Move=true;L=Keyboard;}
    if (!Click && (Held(EKeys::Q)||Held(EKeys::E)||Held(EKeys::C)||Held(EKeys::Home)))
    {
        Click=true;R=FVector2D(int(Held(EKeys::E))-int(Held(EKeys::Q)),-int(Held(EKeys::Home)));
    }
    if (InPanel || Mixing)
    {
        CanLand=false;Trail->SetVisibility(false);Pad=EPad::Idle;
        Click=false;Move=false;
    }
    // Never pull the user back to the couch after deliberate input.
    if (InPanel || Click || Move) StartFrames=0;
    if (Click && Pad==EPad::Idle)
    {
        Pad=Terrace::Gesture(R);
        if (Pad==EPad::Left || Pad==EPad::Right)
            Place(Eyes(),Player->GetActorLocation().Z-Base.Z-TrackingLift,Pad==EPad::Left ? -SnapAngle() : SnapAngle());
        else if (Pad==EPad::Next) Choose((View+1)%6);
        else if (Pad==EPad::Home) Choose(0);
    }
    if (Click && Pad==EPad::Aim)
    {
        Preview(Seconds); LastAim=W->GetTimeSeconds();
    }
    // Preserve a simultaneous walk on seat/snap release. Teleport owns its release frame.
    const bool ReleasingAim=!Click && Pad==EPad::Aim;
    if (!Click && Pad!=EPad::Idle)
    {
        if (Pad==EPad::Aim && CanLand && HasAim() && W->GetTimeSeconds()-LastAim<.15 && Terrace::Free(Landing,Terrace::Radius,NewPerch))
        {
            View=0;Seated=false;Anchor=Landing;Place(Landing,Terrace::Floor(Landing,NewPerch),0);
        }
        CanLand=false;Trail->SetVisibility(false);Pad=EPad::Idle;
    }
    if (!Click && Move && !ReleasingAim) Walk(L,Seconds);
    // Constrain the floor anchor only. Tracked head motion must never black out the view.
#if !UE_BUILD_SHIPPING
    if (Testing) TestFrame(Input);
    if (TestingLounge) TestLounge(Input);
#endif
}

#if !UE_BUILD_SHIPPING
void UTerraceMovement::TestFrame(UEnhancedPlayerInput* Input)
{
    if (++Step<10) return;
    if (Step<=15) {
        int I=Step-10;Choose(I);const auto& V=Terrace::PerchViews[I];
        if(!Terrace::Free({V.ExitX,V.ExitY},Terrace::Radius,true) || (Eyes()-FVector2D(V.X,V.Y)).Size()>1.) ++Failures;
    } else if (Step==16) {
        Choose(0);
        Camera->SetRelativeLocation(FVector(0,0,104.86));
    } else {
        if (GetWorld()->GetFirstPlayerController()->PlayerCameraManager->bEnableFading || !Seated) ++Failures;
        Camera->SetRelativeLocation(FVector(0,0,130));
        Choose(0); ShowPanel(true); if(!Panel || Layers.Num()!=12 || Pillows.Num()<4) ++Failures;
        ShowPanel(false);
        UE_LOG(LogTemp,Display,TEXT("XPEDITION TEST failures=%d pillows=%d layers=%d"),Failures,Pillows.Num(),Layers.Num());
        Testing=false;
    }
}
#endif
