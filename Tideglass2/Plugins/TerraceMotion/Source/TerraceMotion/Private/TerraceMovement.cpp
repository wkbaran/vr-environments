#include "TerraceMovement.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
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
#if !UE_BUILD_SHIPPING
#include "UnrealClient.h"
#endif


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
        EKeys::F,EKeys::P,EKeys::N,EKeys::R,EKeys::SpaceBar,EKeys::F1,EKeys::F2,EKeys::F3,EKeys::F4,EKeys::M,EKeys::Tab,EKeys::Enter,EKeys::Up,EKeys::Down,EKeys::Left,EKeys::Right,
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
    if (++Step<8) return;
    if (Step==8)
    {
        for(int Hand=0;Hand<2;++Hand)
            Expect(PadReady(Hand,true,true) && !PadReady(Hand,true,false) && !PadReady(Hand,true,true)
                && !PadReady(Hand,false,true) && PadReady(Hand,true,true),TEXT("lost pad requires fresh press"));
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
    Base=FVector(20000.,0.,-15000.);
    NewPerch=GetWorld()->GetMapName().EndsWith(TEXT("L_Tideglass2"));
    TrackingLift=0.;
    DesktopLook=NewPerch && !GIsEditor && FParse::Param(FCommandLine::Get(),TEXT("nohmd"));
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
    StartFrames=GEngine && GEngine->XRSystem.IsValid() ? 2 : 0;
#if !UE_BUILD_SHIPPING
    Testing=FParse::Param(FCommandLine::Get(),TEXT("TerraceTest")) && !GIsEditor && FParse::Param(FCommandLine::Get(),TEXT("nohmd"));
    TestingLounge=FParse::Param(FCommandLine::Get(),TEXT("LoungeTest")) && !GIsEditor && FParse::Param(FCommandLine::Get(),TEXT("nohmd"));
    TestingMix=FParse::Param(FCommandLine::Get(),TEXT("WeatherTest")) && !GIsEditor && FParse::Param(FCommandLine::Get(),TEXT("nohmd"));
    TestingPanel=FParse::Param(FCommandLine::Get(),TEXT("PanelTest")) && !GIsEditor && FParse::Param(FCommandLine::Get(),TEXT("nohmd"));
#endif
    SetupWeather();
    SetupPanel();
    UE_LOG(LogTerrace,Display,TEXT("Terrace ready. %d Vive bindings, %d original movement callbacks retired."),Context->GetMappings().Num(),Remove.Num());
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
        TrackingLift=RawZ<115. || RawZ>230. ? 130.-RawZ : 0.;
        UE_LOG(LogTerrace,Display,TEXT("Seat %d tracked height %.1f lift %.1f"),I,RawZ,TrackingLift);
    }
    if (DesktopLook) Camera->SetRelativeRotation(FRotator(-6,0,0));
    View=I;Anchor=FVector2D(V.X,V.Y);Seated=I!=2;
    Place(Anchor,Seated ? 5. : Terrace::Floor(Anchor,NewPerch),V.Yaw-Camera->GetComponentRotation().Yaw);
}
void UTerraceMovement::Walk(FVector2D Direction,float Seconds)
{
    const double Amount=Direction.Size();
    if (Amount<.26) return;
    if (Seated)
    {
        // Leave the cushion in one step, never traverse the seat or the table.
        const auto& V=Terrace::ViewAt(View,NewPerch);
        const FVector2D Exit(V.ExitX,V.ExitY);
        if (Terrace::Free(Exit,Terrace::Radius,NewPerch))
        {
            Seated=false;Anchor=Exit;Place(Exit,Terrace::Floor(Exit,NewPerch),0);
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
void UTerraceMovement::Preview()
{
    CanLand=false;
    if (!HasAim())
    {
        Trail->SetVisibility(false);return;
    }
    Terrace::FArc Arc;
    Arc.Trace(Pointer->GetComponentLocation()-Base,Pointer->GetForwardVector(),NewPerch);
    CanLand=Arc.Valid;
    UE_LOG(LogTerrace,VeryVerbose,TEXT("Aim from %s to %s valid %d"),*Arc.Path[0].ToString(),*Arc.Path.Last().ToString(),int(CanLand));
    Landing=FVector2D(Arc.Path.Last());
    TArray<FTransform> Parts;
    auto Segment=[&](FVector Start,FVector End,double Width)
    {
        const FVector D=End-Start;
        Parts.Emplace(D.Rotation(),(Start+End)*.5,FVector(D.Size()+.06,Width,Width)*.01);
    };
    for (int32 I=1;I<Arc.Path.Num();++I) Segment(Arc.Path[I-1],Arc.Path[I],.55);
    const FVector Hit=Arc.Path.Last()+FVector(0,0,1.6);
    if (CanLand)
    {
        for (int32 I=0;I<32;++I)
        {
            FVector A=Hit+FVector(12,0,0).RotateAngleAxis(11.25*I,FVector::UpVector);
            FVector B=Hit+FVector(12,0,0).RotateAngleAxis(11.25*(I+1),FVector::UpVector);
            A.Z=Terrace::Floor(FVector2D(A),NewPerch)+1.6;B.Z=Terrace::Floor(FVector2D(B),NewPerch)+1.6;
            Segment(A,B,1.1);
        }
    }
    else
    {
        Segment(Hit-FVector(5,5,0),Hit+FVector(5,5,0),1.2);
        Segment(Hit-FVector(5,-5,0),Hit+FVector(5,-5,0),1.2);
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
    if (!MapName.EndsWith(TEXT("L_Tideglass")) && !MapName.EndsWith(TEXT("L_Tideglass2")) && !MapName.EndsWith(TEXT("L_RainCity_V2"))) return;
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
    const double Now=W->GetTimeSeconds();
    if(DrainStart>=0.) UpdateDrain(Now);
    if(PanelDirty && Now>=SaveAt) SaveMix();
    if(ExitArmed) CheckExitTimeout(Now);
    if(QuenchTime>=0.){
        const float Heat=FMath::Exp(-float(Now-QuenchTime)*.55f);
        for(auto& Ref:Coals) if(auto* Coal=Ref.Get()) Coal->SetScalarParameterValue(TEXT("CoalHeat"),Heat<.004f?0.f:Heat);
        if(Heat<.004f) QuenchTime=-1.;
    }
    if (W->GetTimeSeconds()>=NextWeather) UpdateWeather(W->GetTimeSeconds());
    const bool Stereo=GEngine && GEngine->XRSystem.IsValid() && GEngine->IsStereoscopic3D()
        && !FParse::Param(FCommandLine::Get(),TEXT("nohmd"));
    UpdateVRAudio(Stereo);
#if !UE_BUILD_SHIPPING
    if(DesktopLook && (FParse::Param(FCommandLine::Get(),TEXT("StormUpgrade")) || FParse::Param(FCommandLine::Get(),TEXT("StormReload")))){
        if(++Step==8) TestUpgrade(FParse::Param(FCommandLine::Get(),TEXT("StormReload")));
        return;
    }
    if(DesktopLook && FParse::Param(FCommandLine::Get(),TEXT("StormReview"))){
        struct FShot {const TCHAR* Name; double X,Y,Z,Pitch,Yaw; int Rain,Mask,Dark,Frames;};
        static const FShot Shots[]={
            {TEXT("Seat"),-183,11,135,-5,18,1000,15,0,120},
            {TEXT("Rail"),188,38,156,-3,18,1000,15,0,60},
            {TEXT("West"),6,-186,135,-5,90,1000,15,0,55},
            {TEXT("East"),-57,186,135,-5,-90,1000,15,0,55},
            {TEXT("Eave"),188,38,156,53,0,1000,15,0,45},
            {TEXT("Drain"),188,38,147,-64,0,1000,15,0,45},
            {TEXT("Storm"),-183,11,135,-5,18,1000,15,0,45},
            {TEXT("Half"),-183,11,135,-5,18,500,15,0,45},
            {TEXT("Dry"),-183,11,135,-5,18,500,14,0,78},
            {TEXT("Tea"),-61,-9,80,-36,20,500,14,0,30},
            {TEXT("Cold"),-47,126,114,-21,26,500,12,0,202},
            {TEXT("DarkTea"),-61,-9,80,-36,20,500,12,1,30},
            {TEXT("Warm"),-47,126,114,-21,26,1000,15,1,40},
            {TEXT("Pillows"),-49,-39,103,-24,176,1000,15,0,42},
            {TEXT("Settings"),-183,11,135,-5,18,600,15,0,52}};
        static int Index=0, Frames=0;
        if(Index>=UE_ARRAY_COUNT(Shots)){FPlatformMisc::RequestExit(false);return;}
        const FShot& S=Shots[Index];
        Camera->SetWorldLocationAndRotation(Base+FVector(S.X,S.Y,S.Z),FRotator(S.Pitch,S.Yaw,0));
        if(!Frames){
            Effects=S.Mask;Night=S.Dark;RainPermille=S.Rain;ApplyVisuals();ApplyLevels();
            if(Index==UE_ARRAY_COUNT(Shots)-1) ShowPanel(true);
        }
        UpdateLounge(nullptr);
        const FString Dir=FPaths::ProjectSavedDir()/TEXT("StormPlay");
        if(++Frames>=S.Frames){
            FScreenshotRequest::RequestScreenshot(Dir/(FString(S.Name)+TEXT(".png")),false,false);
            ++Index; Frames=0;
        }else if(Index==1 && Frames%6==0)
            FScreenshotRequest::RequestScreenshot(Dir/FString::Printf(TEXT("Motion%02d.png"),Frames),false,false);
        return;
    }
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
        Move=PadReady(0,Move,LeftAim && LeftAim->IsTracked());
        const bool Tracked=HasAim();
        if(!Tracked || LostPad[1]) CanLand=false;
        Click=PadReady(1,Click,Tracked);
    }
    const bool Mixing=!InPanel && Mix(Input,PC,L,R,Move,Click);
    if (Mixing)
    {
        CanLand=false;Trail->SetVisibility(false);Pad=EPad::Idle;
        Click=false;Move=false;
    }
    // Keyboard equivalents are also useful in desktop Play.
    const auto Held=[&](FKey Key){return PC->IsInputKeyDown(Key);};
    if (!InPanel && !Mixing)
    {
        if (PC->WasInputKeyJustPressed(EKeys::F)) Choose(View);
        const FKey Keys[]={EKeys::F1,EKeys::F2,EKeys::F3,EKeys::F4};
        for(int I=0;I<4;++I) if(PC->WasInputKeyJustPressed(Keys[I])) Choose(I);
        if (PC->WasInputKeyJustPressed(EKeys::P)) ResetPillows();
        if (PC->WasInputKeyJustPressed(EKeys::N)) {Night=!Night;ApplyVisuals();SaveMix();}
    }
    if (DesktopLook && !InPanel && !Mixing)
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
        else if (Pad==EPad::Next) Choose((View+1)%4);
        else if (Pad==EPad::Home) Choose(0);
    }
    if (Click && Pad==EPad::Aim)
    {
        Preview(); LastAim=W->GetTimeSeconds();
    }
    // Preserve a simultaneous walk on seat/snap release. Teleport owns its release frame.
    const bool ReleasingAim=!Click && Pad==EPad::Aim;
    if (!Click && Pad!=EPad::Idle)
    {
        if (Pad==EPad::Aim && CanLand && HasAim() && W->GetTimeSeconds()-LastAim<.15 && Terrace::Free(Landing,Terrace::Radius,NewPerch))
        {
            Seated=false;Anchor=Landing;Place(Landing,Terrace::Floor(Landing,NewPerch),0);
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
    // Standalone, opt-in test. Inject via the same enhanced actions OpenXR supplies.
    auto Check=[&](bool b,const TCHAR* What)
    {
        if (!b) ++Failures;
        UE_LOG(LogTerrace,Display,TEXT("%s %s. Eyes %s, floor %.2f"),b ? TEXT("PASS"):TEXT("FAIL"),What,*Eyes().ToString(),Player->GetActorLocation().Z-Base.Z);
    };
    auto Right=[&](double X,double Y)
    {
        Input->InjectInputForAction(RightAxis,FInputActionValue(FVector2D(X,Y)));
        Input->InjectInputForAction(RightPress,FInputActionValue(true));
    };
    auto Left=[&](double X,double Y)
    {
        Input->InjectInputForAction(LeftAxis,FInputActionValue(FVector2D(X,Y)));
        Input->InjectInputForAction(LeftPress,FInputActionValue(true));
    };
    auto Near=[&](double X,double Y){return Eyes().Equals(FVector2D(X,Y),.15);};
    if (NewPerch)
    {
        switch (++Step)
        {
        case 1:
        {
            Choose(0);
            const auto& V=Terrace::PerchViews[0];
            Check(Near(V.X,V.Y) && FMath::IsNearlyEqual(Camera->GetComponentRotation().Yaw,V.Yaw,.05),TEXT("oblique primary perch seat"));
            bool Valid=true;
            FRandomStream Rng(3119);
            for (const auto& W:Terrace::PerchViews)
            {
                FVector2D P(W.ExitX,W.ExitY);
                Valid &= Terrace::Free(P,Terrace::Radius,true);
                for (int32 I=0;I<1000;++I)
                {
                    P=Terrace::Slide(P,{Rng.FRandRange(-70.f,70.f),Rng.FRandRange(-70.f,70.f)},true);
                    Valid &= Terrace::Free(P,Terrace::Radius,true) && Terrace::Floor(P,true)==4.;
                }
            }
            Check(Valid,TEXT("four seat exits and 4000 generated collision sweeps"));
            Terrace::FArc NoRail;NoRail.Trace({180,38,114},FVector::ForwardVector,true);
            Check(!NoRail.Valid,TEXT("perch rail rejects outside teleport"));
            Terrace::FArc LandingArc;LandingArc.Trace({100,68,110},FVector(0,-.25,-.968).GetSafeNormal(),true);
            Check(LandingArc.Valid,TEXT("clear perch floor accepts teleport"));
            Check(!Terrace::Free({79,189},Terrace::Radius,true) && !Terrace::Free({-218,-213},Terrace::Radius,true) && !Terrace::Free({-12,15},Terrace::Radius,true),TEXT("firepit, sideboard and table blocked"));
            Check(!Terrace::Free({250,0},Terrace::Radius,true),TEXT("rail blocks controller movement"));
            Right(0,0);break;
        }
        case 2:
            Check(View==1 && Near(Terrace::PerchViews[1].X,Terrace::PerchViews[1].Y),TEXT("seat cycle uses independent chair"));break;
        case 3:Right(0,0);break;
        case 4:
            Check(View==2 && !Seated && Near(Terrace::PerchViews[2].X,Terrace::PerchViews[2].Y),TEXT("open rail view"));break;
        case 5:Right(0,0);break;
        case 6:Check(View==3 && Seated,TEXT("fourth view at sea-side chair"));break;
        case 7:Right(0,-1);break;
        case 8:Check(View==0 && Seated,TEXT("home returns to angled daybed"));
            Camera->SetRelativeLocation(FVector(0,0,103));break;
        case 9:
            Check(!GetWorld()->GetFirstPlayerController()->PlayerCameraManager->bEnableFading,TEXT("low seated eye height stays visible"));
            Camera->SetRelativeLocation(FVector(0,0,130));Left(0,1);break;
        case 10:
            Check(!Seated && Near(Terrace::PerchViews[0].ExitX,Terrace::PerchViews[0].ExitY),TEXT("step out matches freshly generated furniture"));
            UE_LOG(LogTerrace,Display,TEXT("PERCH TEST COMPLETE failures=%d"),Failures);
            FPlatformMisc::RequestExitWithStatus(false,Failures?1:0);break;
        }
        return;
    }
    switch (++Step)
    {
        case 1:
            // SteamVR's room center can be two meters behind the seated viewer.
            Camera->SetRelativeLocationAndRotation(FVector(205,18,130),FRotator(0,32,0));
            StartFrames=2;AlignStart(false);AlignStart(true);
            Check(Near(0,18),TEXT("wait through first tracking frame"));
            AlignStart(true);
            Check(Near(-205,0) && FMath::Abs(Camera->GetComponentRotation().Yaw)<.05 &&
                FMath::IsNearlyEqual(Camera->GetComponentLocation().Z-Base.Z,135.,.05),TEXT("offset startup aligned to back couch"));
            Camera->SetRelativeLocationAndRotation(FVector(0,0,130),FRotator::ZeroRotator);
            AlignStart(true);
            Check(!Near(-205,0),TEXT("subsequent head motion stays free"));
            Choose(0);break;
        case 4:
        {
            Check(Near(-205,0),TEXT("home"));
            bool OK=true;
            for (const auto& V:Terrace::Views) OK &= Terrace::Free({V.ExitX,V.ExitY});
            Check(OK,TEXT("clear exits"));
            FRandomStream Rng(1153);
            FVector2D P(-136,0);
            for (int I=0;I<4000;++I)
            {
                P=Terrace::Slide(P,{Rng.FRandRange(-60.f,60.f),Rng.FRandRange(-60.f,60.f)});
                OK &= Terrace::Free(P) && Terrace::Floor(P)>=4 && Terrace::Floor(P)<=6.75;
            }
            Check(OK,TEXT("4000 wall, rail and furniture sweeps"));
            Check(Terrace::Slide({-136,0},{350,0}).X< -123,TEXT("no table tunneling"));
            Check(Terrace::Slide({0,0},{0,500}).Y<78,TEXT("no sofa entry"));
            Check(Terrace::Slide({0,0},{450,0}).X<=198.5,TEXT("rail limit"));
            FVector2D Travel(-136,0);
            Travel=Terrace::Slide(Travel,{0,140});
            Travel=Terrace::Slide(Travel,{145,0});
            Travel=Terrace::Slide(Travel,{0,-77});
            Travel=Terrace::Slide(Travel,{250,0});
            Check(Travel.X>197 && Terrace::Free(Travel),TEXT("continuous route around table to rail"));
            Check(Terrace::Slide({-136,0},{-300,0}).X> -151,TEXT("main sofa stop"));
            Check(Terrace::Slide({0,0},{0,-340}).Y> -69,TEXT("quilt stop"));
            Check(Terrace::Slide({130,0},{0,-340}).Y> -40,TEXT("floor lamp stop"));
            Check(Terrace::Slide({130,91},{0,340}).Y<153,TEXT("planter stop"));
            Check(!Terrace::Free({-110,242}) && !Terrace::Free({115,222}) && !Terrace::Free({-310,0}),TEXT("side walls and parapet exclusion"));
            Terrace::FArc NoRail;
            NoRail.Trace({160,0,114},FVector::ForwardVector);
            Check(!NoRail.Valid,TEXT("over-rail teleport blocked"));
            Check(!Terrace::Free({155,65}) && !Terrace::Free({118,-69}) && !Terrace::Free({-18,-84}),TEXT("lamps and quilt"));
            Right(0,0);break;
        }
        case 5:Check(Near(-35,-112) && FMath::IsNearlyEqual(Camera->GetComponentRotation().Yaw,90.,.05),TEXT("left sofa square to backrest"));Right(0,0);break;
        case 6:Check(Near(-35,-112),TEXT("one press one stop"));break;
        case 7:Right(0,0);break;
        case 8:Check(Near(184,0) && !Seated,TEXT("rail view"));break;
        case 9:Right(0,0);break;
        case 10:Check(Near(-35,112) && FMath::IsNearlyEqual(Camera->GetComponentRotation().Yaw,-90.,.05),TEXT("right sofa square to backrest"));break;
        case 11:Right(0,-1);break;
        case 12:Check(Near(-205,0),TEXT("home shortcut"));break;
        case 13:Left(0,1);break;
        case 14:Check(Near(-136,0) && !Seated,TEXT("step out"));Left(0,1);break;
        case 15:Check(Eyes().X> -136 && Eyes().X< -123,TEXT("smooth forward"));break;
        case 16:Camera->SetRelativeLocation(FVector(6,8,130));Right(1,0);break;
        case 17:Check(FMath::Abs(Camera->GetComponentRotation().Yaw-30)<.1 && FMath::Abs(Eyes().Y-8)<.1,TEXT("offset pivot turn"));break;
        case 18:Camera->SetRelativeLocation(FVector(0,0,130));Right(0,-1);break;
        case 19:break;
        case 20:SimulateTracking=true;Pointer->SetRelativeLocationAndRotation(FVector(15,0,110),FRotator(-26,0,0));Right(0,1);break;
        case 21:Check(!CanLand && Trail->IsVisible(),TEXT("blocked table arc"));break;
        case 22:Check(Near(-205,0),TEXT("rejected release"));break;
        case 23:Pointer->SetRelativeRotation(FRotator(0,0,0));Right(0,1);break;
        case 24:Check(CanLand && Trail->IsVisible(),TEXT("valid arc and marker"));break;
        case 25:Check(!Seated && Eyes().X>0 && Terrace::Free(Eyes()) && !Trail->IsVisible(),TEXT("release to teleport"));break;
        case 26:Camera->SetRelativeLocation(FVector(230,0,130));break;
        case 27:Check(Terrace::Free(Anchor) && !GetWorld()->GetFirstPlayerController()->PlayerCameraManager->bEnableFading,TEXT("physical lean stays visible with a legal anchor"));Camera->SetRelativeLocation(FVector(0,0,130));break;
        case 28:Check(Terrace::Free(Anchor) && !GetWorld()->GetFirstPlayerController()->PlayerCameraManager->bEnableFading,TEXT("return from lean stays visible"));Right(0,-1);break;
        case 29:break;
        case 30:Right(0,1);break;
        case 31:Check(CanLand,TEXT("target before tracking loss"));SimulateTracking=false;break;
        case 32:
            Check(Near(-205,0),TEXT("tracking loss cancels aim"));
            // Stop 0.05 cm short of the right sofa, then lean another 3 cm.
            Seated=false;Anchor=FVector2D(0,77.45);
            Place(Anchor,Terrace::Floor(Anchor),0);
            Camera->SetRelativeLocation(FVector(0,3,130));
            Left(1,0);break;
        case 33:
            Check(Near(0,80.45) && Terrace::Free(Anchor),TEXT("lean and inward press stay blocked without pushing head"));
            BeforeReverseY=Eyes().Y;
            Left(-1,0);break;
        case 34:
            Check(Eyes().Y<BeforeReverseY && Eyes().Y>77.5 && Terrace::Free(Anchor),TEXT("reverse on first frame while leaning"));
            Left(0,1);break;
        case 35:
            Check(Eyes().X>.01 && Terrace::Free(Anchor),TEXT("tangent glide while leaning"));
            Camera->SetRelativeLocationAndRotation(FVector(4,-6,130),FRotator(0,27,0));
            Right(0,0);break;
        case 36:
            Check(Near(-35,-112) && FMath::IsNearlyEqual(Camera->GetComponentRotation().Yaw,90.,.05) &&
                FMath::IsNearlyEqual(Camera->GetComponentLocation().Z-Base.Z,135.,.05),TEXT("offset headset faces straight across table at seated height"));
            break;
        case 37:Right(0,-1);break;
        case 38:
            Check(Near(-205,0) && FMath::Abs(Camera->GetComponentRotation().Yaw)<.05,TEXT("home faces straight ahead after turn"));
            UE_LOG(LogTerrace,Display,TEXT("TEST COMPLETE failures=%d"),Failures);
            FPlatformMisc::RequestExitWithStatus(false,Failures?1:0);break;
    }
}
#endif
