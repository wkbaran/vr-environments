#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/GameModeBase.h"
#include "UndercroftControls.generated.h"

class UCameraComponent;
class UMotionControllerComponent;
class UInputAction;

UCLASS()
class AUndercroftMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AUndercroftMode();
};

UCLASS()
class AUndercroftPawn : public APawn
{
    GENERATED_BODY()
public:
    static constexpr int32 MaxRain=1250;
    static constexpr int32 Railing=4, ViewCount=5;
    AUndercroftPawn();
    virtual void Tick(float Dt) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    virtual void FaceRotation(FRotator, float) override {}
    friend class SUndercroftPanel;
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
    TArray<TWeakObjectPtr<class UMaterialInstanceDynamic>> RainMats, Lamps;
    // Five percent steps. Keep channel order aligned with Items and LevelIndex.
    int Levels[11]={20,20,20,20,20,20,20,20,20,20,20};
    int LevelLimit(int I) const {return I==4?30:I==7?25:20;}
    UPROPERTY() TObjectPtr<class UAudioComponent> WindLoop;
    bool LightsOut=false;
    void ToggleLights();
    void ResetDefaults();
    void CheckPanel(bool& Ok);
    int Seat=0, Speed=1, Turn=1;
    TWeakObjectPtr<class UExponentialHeightFogComponent> RainHaze;
    TWeakObjectPtr<class UMaterialInstanceDynamic> StormSky;
    float Haze=0.f,LastDepth=-1.f,HazeStep=0.f;
    void UpdateRainHaze(float Dt,bool Initial=false);
    int Rain=1000, LastRain=1000;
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
    TArray<TPair<TWeakObjectPtr<AActor>, FVector>> Express, Shuttle;
    TWeakObjectPtr<UAudioComponent> Rail;
    TWeakObjectPtr<class UPointLightComponent> PassingLight;
    TArray<TPair<TWeakObjectPtr<AActor>, FVector>> Couriers;
    TArray<TWeakObjectPtr<AActor>> Fans;
    float RailGain = 0.f;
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
    bool PanelInput(APlayerController*,bool LeftMenu,bool RightMenu,bool LeftHeld,bool RightHeld,bool PadHeld);
    void Place(FVector2D P,double DeltaYaw);
    void Choose(int Index);
    void Glide(FVector2D Axis,float Dt);
    void Preview(float Dt);
    void CancelMotion();
    FVector2D Eyes() const;
};
