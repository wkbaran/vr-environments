#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/GameModeBase.h"
#include "AmayaControls.generated.h"

class UCameraComponent;
class UMotionControllerComponent;
class UInputAction;

UCLASS()
class AAmayaMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AAmayaMode();
};

UCLASS()
class AAmayaPawn : public APawn
{
    GENERATED_BODY()
public:
    AAmayaPawn();
    virtual void Tick(float Dt) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    virtual void FaceRotation(FRotator, float) override {}
    friend class SAmayaPanel;
private:
    UPROPERTY() TObjectPtr<UCameraComponent> Camera;
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> LeftWand;
    UPROPERTY() TObjectPtr<class UStaticMeshComponent> RightWand;
    double Lift=0.;
    double MonitorUntil=0.;
    FVector PreviousHead=FVector::ZeroVector;
    void PlaceTracked(const FVector& Head, double Heading);
    void AlignStart();
    UPROPERTY() TObjectPtr<UMotionControllerComponent> LeftAim;
    UPROPERTY() TObjectPtr<UMotionControllerComponent> Pointer;
    UPROPERTY() TObjectPtr<class UWidgetComponent> Panel;
    UPROPERTY() TObjectPtr<class UInstancedStaticMeshComponent> Trail;
    UPROPERTY() TObjectPtr<class UMaterialInterface> Good;
    UPROPERTY() TObjectPtr<class UMaterialInterface> Bad;
    UPROPERTY() TArray<TObjectPtr<UInputAction>> Actions;
    struct FSound {TWeakObjectPtr<class UAudioComponent> C; float Base; int Index; float Tail;};
    struct FLight {TWeakObjectPtr<class UPointLightComponent> C; float Base;};
    TArray<FSound> Sounds;
    TArray<FLight> Lights;
    struct FDaySource {TWeakObjectPtr<class ULightComponent> C; float Base; FLinearColor Color;};
    TArray<FDaySource> DaySources;
    TWeakObjectPtr<class UExponentialHeightFogComponent> Mist;
    FLinearColor MistBase;
    TArray<TWeakObjectPtr<class UMaterialInstanceDynamic>> Horizon;
    static constexpr int Dusk=18*60+45;
    int Minutes=Dusk;
    void SetHour(int Value);
    void ApplyDaylight();
    void ApplySpill(float Bright);
    TArray<TWeakObjectPtr<class UMaterialInstanceDynamic>> RainMats, Lamps;
    // Master, roof, forest, eaves, lanterns. Unit steps of five percent.
    int Levels[5]={20,20,20,20,20};
    int Seat=0, Speed=1, Turn=1, Mode=0;
    // Per mille keeps a fine drag independent of the old five-percent save format.
    int Rain=1000, LastRain=1000;
    bool LightsOut=false, BlockGlide=false;
    struct FFilm {
        TWeakObjectPtr<UMaterialInstanceDynamic> Mat;
        float Absorb, Drain;
        bool bLeaf;
        float Initial=0, Goal=0, Epoch=0;
    };
    TArray<FFilm> Films;
    // Rain exposure at the last slider change, in seconds of full rainfall.
    float LeafExposure=0.f;
    void ToggleLights();
    void ResetDefaults();
#if WITH_EDITOR
    bool Review(float Dt);
#endif
    bool Ready=false, Stereo=false, Seated=true;
    bool Open=false, MenuHeld=false, Block=false, KeyFocus=true, Confirm=false;
    bool Trigger[2]={}, HeldClick=false, Aiming=false, CanLand=false;
    int Highlight=0, Drag=-1, Hand=1, Align=0;
    FVector2D Cursor={-1,-1}, Anchor={0,0}, Landing={0,0};
    FVector StableOrigin=FVector::ZeroVector,StableDirection=FVector::ForwardVector;
    double SaveAt=0, ConfirmUntil=0;
    bool Dirty=false, LostFocus=false;
    struct FGrip
    {
        TWeakObjectPtr<UMotionControllerComponent> Wand;
        TWeakObjectPtr<class UPhysicsHandleComponent> Spring;
        FTransform Offset;
        bool Pressed=false;
    };
    FGrip Grips[2];
    TArray<TWeakObjectPtr<class UStaticMeshComponent>> Pillows;
    TArray<FTransform> Homes;
    TWeakObjectPtr<AActor> Supports;
    void SetupLounge();
    void Grip(FGrip& GripState,bool Pressed,bool Tracked,const FTransform& Pose);
    void Drop(FGrip& GripState);
    void ReleasePillows();
    void ResetPillows();
#if WITH_EDITOR
    double TestStart=-1;
    bool TestGrabbed=false;
    bool TestPillows();
#endif
    void InitRoom(APlayerController*);
    void Load();
    void Save();
    void Changed();
    void ApplyLevels();
    void ApplyRain(bool Initial=false);
    void SetRain(int Value);
    void ShowPanel(bool Show);
    void Redraw();
    void Activate(int I,int Step=1);
    void Slider(int I,int Value);
    bool PanelInput(APlayerController*,bool LeftMenu,bool RightMenu,bool LeftHeld,bool RightHeld);
    void Place(FVector2D P,double DeltaYaw);
    void Choose(int Index);
    void Glide(FVector2D Axis,float Dt);
    void Preview(float Dt);
    void CancelMotion();
    FVector2D Eyes() const;
};
