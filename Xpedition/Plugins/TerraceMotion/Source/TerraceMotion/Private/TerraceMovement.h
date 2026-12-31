#pragma once
#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "TerracePlan.h"
#include "TerraceMovement.generated.h"

class UInputAction;
class UCameraComponent;
class UMotionControllerComponent;
class UInstancedStaticMeshComponent;
class UMaterialInterface;
UCLASS()
class UTerraceMovement : public UTickableWorldSubsystem
{
    GENERATED_BODY()
public:
    virtual void Tick(float Seconds) override;
    virtual void Deinitialize() override;
    virtual TStatId GetStatId() const override;
    virtual bool DoesSupportWorldType(EWorldType::Type Type) const override;
private:
    UPROPERTY(Transient) TObjectPtr<UInputAction> MixLeft;
    UPROPERTY(Transient) TObjectPtr<UInputAction> MixRight;
    UPROPERTY(Transient) TObjectPtr<class UTextRenderComponent> MixText;
    // Preserve the original four quick-adjust channels and their order.
    enum EBus { WaterBus, DriveBus, AirBus, MusicBus, BrownBus, FlexBus, BusCount };
    struct FLayer
    {
        TWeakObjectPtr<class UAudioComponent> Audio;
        int32 Channel;
        float BaseGain;
    };
    TArray<FLayer> Layers;
    static constexpr int32 DefaultLevels[BusCount]={100,65,60,100,80,45};
    static constexpr int32 DefaultMaster=75;
    int32 Levels[BusCount]={};
    int32 Master=DefaultMaster, Lamp=100, Turn=1, Glide=1;
    double NextFlex=0.;
    int32 LastFlex=INDEX_NONE;
    void ResetMix();
    double SaveAt=0., ConfirmUntil=0.;
    bool DesktopPanel=false, LostPad[2]={false,false};
    double GlideRate() const { return Glide==0 ? 32. : Glide==1 ? 56. : 86.; }
    double SnapAngle() const { return 15.*(Turn+1); }
    void ResetPillows();
    int32 SliderBus(int32 Id) const;
    int32 SliderValue(int32 Id) const;
    void MarkMixDirty();
    void LoadMix();
    float SourceGain(const FLayer& Layer) const;
    TMap<TWeakObjectPtr<class ULightComponent>,float> Fixtures;
    TArray<TWeakObjectPtr<class UMaterialInstanceDynamic>> LampFaces;
    TSet<TWeakObjectPtr<class ULightComponent>> DisplayLights;
#if !UE_BUILD_SHIPPING
    void CabinReview();
#endif
    int32 Effects=7;
    void SaveMix();
    UPROPERTY(Transient) TObjectPtr<UInputAction> MenuLeft;
    UPROPERTY(Transient) TObjectPtr<UInputAction> MenuRight;
    UPROPERTY(Transient) TObjectPtr<UMotionControllerComponent> LeftAim;
    UPROPERTY(Transient) TObjectPtr<class UWidgetComponent> Panel;
    TArray<TWeakObjectPtr<class UStaticMeshComponent>> Visuals[4];
    UPROPERTY(Transient) TObjectPtr<class UMaterialInstanceDynamic> Gutter;
    void SetupPanel();
    void ApplyVisuals();
    void ShowPanel(bool Open);
    void DrawPanel();
    void SelectControl(int32 Index,int32 Direction=1);
    void SetSlider(int32 Index,double X);
    bool PanelInput(class UEnhancedPlayerInput* Input,APlayerController* PC);
    bool PanelOpen=false,MenuDown=false,BlockUntilUp=false,PanelDirty=false;
    bool TriggerDown[2]={false,false};
    int32 ActiveHand=1,Dragging=-1,Highlight=-1;
    FVector2D Cursor=FVector2D(-1,-1);
    bool KeyFocus=false;
    friend class STerracePanel;
public:
    void ToggleTerracePanel() {if (Ready) ShowPanel(!PanelOpen);}
private:
    float NextMix=0,HideMix=0;
    int32 MixDirection=0;
    bool WaitForRelease=false;
    void SetupWeather();
    void ApplyLevels();
    void UpdateWeather(float Time);
    float NextWeather=0;
    bool Mix(class UEnhancedPlayerInput* Input,APlayerController* PC,FVector2D L,FVector2D R,bool Left,bool Right);
#if !UE_BUILD_SHIPPING
    bool TestingMix=false;
    bool TestingPanel=false;
    void TestPanel(class UEnhancedPlayerInput* Input);
    void TestMix(class UEnhancedPlayerInput* Input);
#endif
    struct FGrip
    {
        TWeakObjectPtr<UMotionControllerComponent> Wand;
        TWeakObjectPtr<class UPhysicsHandleComponent> Spring;
        FTransform Offset;
        bool Pressed=false;
    };
    FGrip Grips[2];
    UPROPERTY(Transient) TObjectPtr<UInputAction> GrabLeft;
    UPROPERTY(Transient) TObjectPtr<UInputAction> GrabRight;
    TArray<TWeakObjectPtr<class UStaticMeshComponent>> Pillows;
    TArray<FTransform> Homes;
    void SetupLounge();
    void UpdateLounge(class UEnhancedPlayerInput* Input);
    void Grip(FGrip& Hand, bool Pressed, bool Tracked, const FTransform& Pose);
    void Drop(FGrip& Hand);
    void Restore(int32 Index);
#if !UE_BUILD_SHIPPING
    void TestLounge(class UEnhancedPlayerInput* Input);
    bool TestingLounge=false;
    double Began=0;
    int32 Picked=INDEX_NONE;
#endif
    UPROPERTY(Transient) TObjectPtr<APawn> Player;
    UPROPERTY(Transient) TObjectPtr<UCameraComponent> Camera;
    UPROPERTY(Transient) TObjectPtr<UMotionControllerComponent> Pointer;
    UPROPERTY(Transient) TObjectPtr<UInstancedStaticMeshComponent> Trail;
    UPROPERTY(Transient) TObjectPtr<UMaterialInterface> Good;
    UPROPERTY(Transient) TObjectPtr<UMaterialInterface> Bad;
    UPROPERTY(Transient) TObjectPtr<UInputAction> LeftAxis;
    UPROPERTY(Transient) TObjectPtr<UInputAction> RightAxis;
    UPROPERTY(Transient) TObjectPtr<UInputAction> LeftPress;
    UPROPERTY(Transient) TObjectPtr<UInputAction> RightPress;
    TSharedPtr<struct FTerraceAudioRoute,ESPMode::ThreadSafe> VRRoute;
    double NextDeviceCheck=0.;
    bool WasVR=false;
    int32 NeutralFrames=0;
    void UpdateVRAudio(bool Active);
    void CancelVRGesture();
    bool VRInputBlocked(bool Active,bool Focused,UEnhancedPlayerInput* Input,APlayerController* PC);
#if !UE_BUILD_SHIPPING
    void TestVRGuard(UEnhancedPlayerInput* Input,APlayerController* PC);
#endif
    bool Setup(APlayerController* PC, APawn* Pawn);
    void Place(FVector2D P,double Height,double RotationDelta);
    void Choose(int32 I);
    void AlignStart(bool Tracked);
    int32 StartFrames=0, SmokeFrame=0;
    double TrackingLift=0.;
    bool DesktopLook=false;
    void Walk(FVector2D Direction,float Seconds);
    void Preview(float Seconds);
    FVector StableOrigin=FVector::ZeroVector;
    FVector StableDirection=FVector::ForwardVector;
    FVector2D Eyes() const;
    FVector Base=FVector::ZeroVector;
    FVector2D Anchor=FVector2D::ZeroVector;
    int32 View=0;
    bool NewPerch=false;
    bool Seated=true, CanLand=false, Ready=false;
    FVector2D Landing=FVector2D::ZeroVector;
    Terrace::EPad Pad=Terrace::EPad::Idle;
    float LastAim=0;
#if !UE_BUILD_SHIPPING
    bool Testing=false;
    double BeforeReverseY=0.;
    bool SimulateTracking=false;
    int32 Step=0,Failures=0;
    void TestFrame(class UEnhancedPlayerInput* Input);
#endif
    bool HasAim() const;
};
