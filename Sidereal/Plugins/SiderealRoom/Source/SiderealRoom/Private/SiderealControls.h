#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/GameModeBase.h"
#include "SiderealControls.generated.h"

class UCameraComponent;
class UMotionControllerComponent;
class UInputAction;

UCLASS()
class ASiderealMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ASiderealMode();
};

UCLASS()
class ASiderealPawn : public APawn
{
    GENERATED_BODY()
public:
    static constexpr int32 Port=4, ViewCount=5, DestinationButton=16, NightButton=5;
    ASiderealPawn();
    virtual void Tick(float Dt) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;
    virtual void FaceRotation(FRotator, float) override {}
    friend class SSiderealPanel;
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
    struct FSound {TWeakObjectPtr<class UAudioComponent> C; float Base; int Index; };
    struct FLight {TWeakObjectPtr<class UPointLightComponent> C; float Base;};
    TArray<FSound> Sounds;
    TArray<FLight> Lights;
    TArray<TWeakObjectPtr<class UMaterialInstanceDynamic>> SkyMats, Lamps;
    static constexpr int Defaults[5]={15,16,13,12,10};
    int Levels[5]={15,16,13,12,10};
    int Seat=0, Speed=1, Turn=1;
    int Sky=800, Cabin=800, Transit=2;
    // Keep one active texture set in the shader, with all waypoints resident.
    UPROPERTY() TArray<TObjectPtr<class UTexture2D>> Plates;
    TWeakObjectPtr<class UMaterialInstanceDynamic> Plot;
    TWeakObjectPtr<class UMaterialInstanceDynamic> Notebook;
    UPROPERTY() TArray<TObjectPtr<class UTexture2D>> Spreads;
    int Destination=0, ActiveSky=-1;
    float Shutter=1.f;
    void LoadPlates();
    void SetSky(int Index);
    void AdvanceSky(float Dt);
    double Passage=0.;
    TWeakObjectPtr<class UMaterialInstanceDynamic> Survey;
    bool Night=false;
    float Fade=0.f, NextFlex=0.f, NextCheck=0.f;
    int LastFlex=-1;
    TWeakObjectPtr<AActor> Scanner;
    void UpdateLight();
    void ShipTick(float Dt);
    bool Ready=false, Stereo=false, Seated=true;
    bool Open=false, MenuHeld=false, Block=false, KeyFocus=true, Confirm=false;
    bool Trigger[2]={}, HeldClick=false, Aiming=false, CanLand=false;
    int Highlight=0, Drag=-1, Hand=1, Align=0;
    FVector2D Cursor={-1,-1}, Anchor={0,0}, Landing={0,0};
    FVector StableOrigin=FVector::ZeroVector,StableDirection=FVector::ForwardVector;
    double SaveAt=0, ConfirmUntil=0;
    bool Dirty=false, LostFocus=false, GlideBlocked=false;
    bool AllowGlide(bool Down,bool Tracked);
    bool ReviewControls();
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
    TArray<TWeakObjectPtr<class UMaterialInstanceDynamic>> Receivers;
    FVector LastCushion[4]={FVector(0,0,-999),FVector(0,0,-999),FVector(0,0,-999),FVector(0,0,-999)};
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
    void Dimmer(bool IsSky,int Value);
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
