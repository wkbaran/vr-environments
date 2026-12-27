#include "TerraceMovement.h"
#include "Camera/CameraComponent.h"
#include "Components/WidgetComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "EnhancedPlayerInput.h"
#include "InputAction.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Components/AudioComponent.h"
#include "MotionControllerComponent.h"
#include "Widgets/SLeafWidget.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Styling/CoreStyle.h"
#include "Rendering/DrawElements.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/IConsoleManager.h"

namespace
{
constexpr int W=1200,H=880;
constexpr float X0=546,X1=1000,Y0=281,Gap=125;
constexpr int PerchLight=8,Reset=9,Close=10;
constexpr float LightLeft=336,LightRight=670,LightY=799;
float TrackStart(int Index) {return Index==4?LightLeft:X0;}
float TrackEnd(int Index) {return Index==4?LightRight:X1;}
constexpr double PanelCentimetersPerPixel=.066;
int Hit(FVector2D P)
{
    if (P.X<0 || P.X>W || P.Y<0 || P.Y>H) return -1;
    if (P.X>=1060 && P.Y<140) return Close;
    if (P.X>=864 && P.Y>=742 && P.Y<=852) return Reset;
    if (P.X>=291 && P.X<837 && FMath::Abs(P.Y-LightY)<55) return PerchLight;
    for (int I=0;I<4;++I)
    {
        if (P.X>=42 && P.X<469 && FMath::Abs(P.Y-Y0-I*Gap)<54) return I;
        if (P.X>=505 && P.X<1166 && FMath::Abs(P.Y-Y0-19-I*Gap)<61) return I+4;
    }
    return -1;
}
FVector2D Project(const FTransform& Frame,const FTransform& Wand)
{
    const FVector Start=Frame.InverseTransformPosition(Wand.GetLocation());
    const FVector Heading=Frame.InverseTransformVectorNoScale(Wand.GetUnitAxis(EAxis::X));
    if (Start.X<=0 || Heading.X>=-.08) return FVector2D(-1,-1);
    const FVector P=Start-Heading*(Start.X/Heading.X);
    return {W*.5-P.Y,H*.5-P.Z};
}
}

class STerracePanel final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(STerracePanel) {}
        SLATE_ARGUMENT(UTerraceMovement*, Controller)
    SLATE_END_ARGS()
    void Construct(const FArguments& In) { Owner=In._Controller; }
    FVector2D ComputeDesiredSize(float) const override {return FVector2D(W,H);}
    int32 OnPaint(const FPaintArgs&,const FGeometry& G,const FSlateRect&,FSlateWindowElementList& Out,
        int32 Z,const FWidgetStyle&,bool) const override
    {
        const auto* S=Owner.Get();
        if (!S) return Z;
        auto Hex=[](const TCHAR* C){return FLinearColor::FromSRGBColor(FColor::FromHex(C));};
        const auto Ink=Hex(TEXT("0D1B29")),Card=Hex(TEXT("182D3F")),Hover=Hex(TEXT("214659"));
        const auto Text=Hex(TEXT("F3F4EE")),Sub=Hex(TEXT("A5BFCC")),Teal=Hex(TEXT("64E0CF")),Gold=Hex(TEXT("FFC18A"));
        auto Geo=[&](float x,float y,float w,float h){return G.ToPaintGeometry(FVector2f(w,h),FSlateLayoutTransform(FVector2f(x,y)));};
        auto Box=[&](float x,float y,float w,float h,float r,FLinearColor C){
            const FSlateRoundedBoxBrush Brush(FLinearColor::White,r);
            FSlateDrawElement::MakeBox(Out,++Z,Geo(x,y,w,h),&Brush,ESlateDrawEffect::None,C);
        };
        auto Label=[&](float x,float y,const FString& A,int Size,FLinearColor C,bool Bold=false){
            const auto Font=FCoreStyle::GetDefaultFontStyle(Bold?TEXT("Bold"):TEXT("Regular"),Size);
            FSlateDrawElement::MakeText(Out,++Z,Geo(x,y,W-x,80),A,Font,ESlateDrawEffect::None,C);
        };
        auto Line=[&](TArray<FVector2f> P,float Width,FLinearColor C){
            FSlateDrawElement::MakeLines(Out,++Z,G.ToPaintGeometry(),MoveTemp(P),ESlateDrawEffect::None,C,true,Width);
        };
        Box(2,2,1196,876,45,Hex(TEXT("426476")));
        Box(5,5,1190,870,42,Ink);
        Box(51,46,76,76,20,Card);
        for (int I=0;I<3;I++) {
            float X=78+I*16,Y=65+(I==1?0:9);
            Line({{X,Y},{X-11,Y+25}},6,Teal);
        }
        Label(153,46,TEXT("Tideglass"),42,Text,true);
        Label(416,65,TEXT("PERCH"),19,Sub,true);
        Box(1071,43,82,82,41,S->Highlight==Close?Hover:Card);
        Line({{1097,69},{1127,99}},5,Text); Line({{1127,69},{1097,99}},5,Text);
        Box(49,153,1102,2,1,Hex(TEXT("345061")));
        Label(58,175,TEXT("SCENE"),21,Teal,true);
        Label(521,175,TEXT("SOUND"),21,Gold,true);
        const TCHAR* Scene[]={TEXT("Rain"),TEXT("Firepit"),S->NewPerch?TEXT("Plant motion"):TEXT("Palm motion"),TEXT("Sea spray")};
        const TCHAR* Audio[]={TEXT("Rain"),TEXT("Fire"),TEXT("Breeze"),TEXT("Surf")};
        for (int I=0;I<4;I++)
        {
            const float Y=Y0+I*Gap;
            const bool Checked=(S->Effects & (1<<I))!=0;
            Box(48,Y-51,415,103,19,S->Highlight==I?Hover:Card);
            Box(76,Y-24,48,48,10,Checked?Teal:Sub);
            if (Checked) Line({{86,Y},{97,Y+11},{115,Y-11}},6,Ink);
            else Box(80,Y-20,40,40,7,Card);
            Label(150,Y-25,Scene[I],30,Text);
            if (S->Highlight==I+4) Box(500,Y-51,662,109,18,Card);
            const bool Muted=(I==0 || I==3) && !Checked;
            Label(526,Y-47,Muted ? (I==0 ? TEXT("Rain  (off)") : TEXT("Surf  (off)")) : Audio[I],27,Muted ? Sub : Text);
            const float P=X0+(X1-X0)*S->Levels[I]/20.f;
            Box(X0,Y+21,X1-X0,13,6,Hex(TEXT("456071")));
            if (P>X0) Box(X0,Y+21,P-X0,13,6,Muted ? Sub : Gold);
            Box(P-20,Y+7,40,40,20,S->Dragging==I?Teal:Text);
            Label(1032,Y-1,FString::Printf(TEXT("%d%%"),10*S->Levels[I]),25,Gold,true);
        }
        Box(49,732,1102,2,1,Hex(TEXT("345061")));
        if (S->Highlight==PerchLight) Box(48,750,788,98,19,Card);
        Label(63,775,TEXT("Light strength"),24,Text,true);
        const float LightX=LightLeft+(LightRight-LightLeft)*S->Levels[4]/20.f;
        Box(LightLeft,LightY-6,LightRight-LightLeft,13,6,Hex(TEXT("456071")));
        if (LightX>LightLeft) Box(LightLeft,LightY-6,LightX-LightLeft,13,6,Gold);
        Box(LightX-20,LightY-20,40,40,20,S->Dragging==4?Teal:Text);
        Label(711,775,FString::Printf(TEXT("%d%%"),10*S->Levels[4]),24,Gold,true);
        Box(874,757,278,86,20,S->Highlight==Reset?Hover:Card);
        Label(904,776,TEXT("Reset defaults"),23,Text,true);
        if (S->Cursor.X>0 && S->Cursor.X<W && S->Cursor.Y>0 && S->Cursor.Y<H)
        {
            float x=S->Cursor.X,y=S->Cursor.Y;
            Box(x-16,y-16,32,32,16,Ink);
            Box(x-12,y-12,24,24,12,Text);
            Box(x-7,y-7,14,14,7,Teal);
        }
        return Z;
    }
private:
    TWeakObjectPtr<UTerraceMovement> Owner;
};

void UTerraceMovement::SetupPanel()
{
    for (auto& Group:Visuals) Group.Reset();
    // A replacement pawn can call SetupPanel twice in the same world.
    for (auto& Old:PerchLights) if (auto* Light=Old.Key.Get()) Light->SetIntensity(Old.Value);
    PerchLights.Reset();
    for (TActorIterator<AActor> It(GetWorld());It;++It)
    {
        if (It->ActorHasTag("PerchV3") || It->ActorHasTag("PerchDownlight"))
            if (auto* Light=It->FindComponentByClass<ULocalLightComponent>())
                PerchLights.Add(Light,Light->Intensity);
        auto* C=It->FindComponentByClass<UStaticMeshComponent>();
        if (!C || !C->GetStaticMesh() || !C->IsVisible() || It->IsHidden() || C->bHiddenInGame) continue;
        const FName Mesh=C->GetStaticMesh()->GetFName();
        if (C->GetMaterial(0) && (C->GetMaterial(0)->GetFName()=="M_Catchment" || C->GetMaterial(0)->GetFName()=="M_PerchGutterWater"))
            Gutter=C->CreateDynamicMaterialInstance(0);
        if (Mesh=="SM_RainDepthLayers" || Mesh=="SM_EaveDrips" ||
            Mesh=="SM_RainSplashes" || Mesh=="SM_RainVolume") Visuals[0].Add(C);
        if (C->GetMaterial(0) && (C->GetMaterial(0)->GetFName()=="M_HearthJets" || C->GetMaterial(0)->GetFName()=="M_PerchFlame")) Visuals[1].Add(C);
        if (Mesh=="SM_Areca" || It->ActorHasTag("PerchPlantMotion")) Visuals[2].Add(C);
        if ((Mesh=="SM_Spindrift" || Mesh=="SM_SpindriftHQ") && It->ActorHasTag("SaltSpray")) Visuals[3].Add(C);
    }
    UE_LOG(LogTemp,Display,TEXT("Tideglass panel: effects %d %d %d %d, buttons %d/%d"),Visuals[0].Num(),
        Visuals[1].Num(),Visuals[2].Num(),Visuals[3].Num(),int(MenuLeft!=nullptr),int(MenuRight!=nullptr));
    ApplyVisuals();
    ApplyPerchLighting();
}

void UTerraceMovement::ApplyPerchLighting()
{
    // Never accumulate gain on a dimmed fixture. Fire and sky stay independent.
    const float Gain=Levels[4]*.1f;
    for (const auto& Fixture:PerchLights)
        if (auto* Light=Fixture.Key.Get()) Light->SetIntensity(Fixture.Value*Gain);
    for (TActorIterator<AActor> It(GetWorld());It;++It)
        if (It->ActorHasTag("PerchDimmer"))
            if (auto* Mesh=It->FindComponentByClass<UStaticMeshComponent>())
                Mesh->SetCustomPrimitiveDataFloat(12,Gain-1.f);
}

void UTerraceMovement::ApplyVisuals()
{
    for (int I=0;I<4;I++)
        for (auto& Ref:Visuals[I])
            if (auto* C=Ref.Get())
            {
                const bool Enabled=(Effects&(1<<I))!=0;
                if (I==2) C->SetEvaluateWorldPositionOffset(Enabled || C->GetOwner()->ActorHasTag("SaltFoliage"));
                else C->SetVisibility(Enabled);
            }
    if (Gutter) Gutter->SetScalarParameterValue(TEXT("RainAmount"),(Effects&1) ? 1.f : 0.f);
    // CPD 8..11 on weathered vegetation only. This runs on menu changes,
    // never per frame. Store the dry fraction at the transition so a second
    // change halfway through drying cannot make a leaf flash.
    const float Now = GetWorld()->GetTimeSeconds();
    const float Dry = (Effects&1) ? 0.f : 1.f;
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        if (!It->ActorHasTag("SaltFoliage")) continue;
        auto* Plant = It->FindComponentByClass<UStaticMeshComponent>();
        if (!Plant) continue;
        const auto& Data = Plant->GetCustomPrimitiveData().Data;
        if (Data.Num() <= 11 || Data[8] != Dry)
        {
            float Initial = Dry;
            if (Data.Num() > 11)
                Initial = Data[8]+(Data[9]-Data[8])*FMath::Exp(-FMath::Max(0.f,Now-Data[10])/(Data[8]>.5f ? 12.f : 1.85f));
            Plant->SetCustomPrimitiveDataFloat(8, Dry);
            Plant->SetCustomPrimitiveDataFloat(9, Initial);
            Plant->SetCustomPrimitiveDataFloat(10, Now);
        }
        Plant->SetCustomPrimitiveDataFloat(11, (Effects&4) ? 0.f : 1.f);
    }
    if (HearthLight) HearthLight->SetVisibility((Effects&2)!=0);
}

void UTerraceMovement::DrawPanel()
{
    if (Panel)
    {
        if (auto Content=Panel->GetSlateWidget()) Content->Invalidate(EInvalidateWidgetReason::Paint);
        Panel->RequestRenderUpdate();
    }
}

void UTerraceMovement::ShowPanel(bool Open)
{
    if (Open==PanelOpen) return;
    PanelOpen=Open;
    BlockUntilUp=true;
    CanLand=false;Pad=Terrace::EPad::Idle;Trail->SetVisibility(false);
    MixDirection=0;WaitForRelease=false;
    if (MixText) MixText->SetVisibility(false);
    Highlight=Dragging=-1;KeyFocus=false;Cursor={-1,-1};
    if (!Open)
    {
        if (PanelDirty) SaveMix();
        PanelDirty=false;
        if (Panel) { Panel->SetVisibility(false); Panel->SetComponentTickEnabled(false); }
        return;
    }
    for (auto& Hand:Grips) Drop(Hand);
    if (!Panel)
    {
        Panel=NewObject<UWidgetComponent>(Player.Get());
        Panel->SetMobility(EComponentMobility::Movable);
        Panel->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Panel->SetCanEverAffectNavigation(false);Panel->SetCastShadow(false);
        Panel->SetDrawSize(FVector2D(W,H));Panel->SetPivot(FVector2D(.5,.5));
        Panel->SetBlendMode(EWidgetBlendMode::Masked);
        // Compensate for the terrace's fixed night exposure without changing the level.
        Panel->SetTintColorAndOpacity(FLinearColor(6,6,6,1));
        Panel->SetWindowFocusable(false);
        Panel->SetBackgroundColor(FLinearColor::Transparent);
        Panel->SetManuallyRedraw(true);
        Panel->SetWorldScale3D(FVector(PanelCentimetersPerPixel));
        Panel->RegisterComponent();
        if (FSlateApplication::IsInitialized() && FApp::CanEverRender())
            Panel->SetSlateWidget(SNew(STerracePanel).Controller(this));
    }
    FRotator Look=Camera->GetComponentRotation();
    Look.Roll=0;Look.Pitch=FMath::Clamp(Look.Pitch-4.,-18.,10.);
    const FVector At=Camera->GetComponentLocation()+Look.Vector()*107.;
    Panel->SetWorldLocationAndRotation(At,(-Look.Vector()).Rotation());
    Panel->SetComponentTickEnabled(true);Panel->SetVisibility(true);DrawPanel();
}

void UTerraceMovement::SelectControl(int32 Index)
{
    if (Index==Close) {ShowPanel(false);return;}
    if (Index<0 || Index>Reset) return;
    if (Index<4) Effects^=1<<Index;
    else if (Index==Reset)
    {
        Effects=15;
        for (auto& V:Levels) V=10;
        ApplyPerchLighting();
    }
    else return;
    ApplyVisuals();
    if (Index==0 || Index==3 || Index==Reset) ApplyLevels();
    SaveMix();DrawPanel();
}

void UTerraceMovement::SetSlider(int32 Index,double X)
{
    const int32 NewValue=FMath::Clamp(FMath::RoundToInt(20.*(X-TrackStart(Index))/(TrackEnd(Index)-TrackStart(Index))),0,20);
    if (Levels[Index]==NewValue) return;
    Levels[Index]=NewValue;
    if (Index==4) ApplyPerchLighting(); else ApplyLevels();
    PanelDirty=true;DrawPanel();
}

bool UTerraceMovement::PanelInput(UEnhancedPlayerInput* Input,APlayerController* PC)
{
    auto Down=[Input](UInputAction* A){return A && Input->GetActionValue(A).Get<bool>();};
    const bool Left=Down(MenuLeft),Right=Down(MenuRight);
    const bool Toggle=Left || Right || PC->IsInputKeyDown(EKeys::M);
    const bool Held[]={Down(GrabLeft),Down(GrabRight)};
    const bool Press[]={Held[0]&&!TriggerDown[0],Held[1]&&!TriggerDown[1]};
    TriggerDown[0]=Held[0];TriggerDown[1]=Held[1];
    const bool Change=(Toggle&&!MenuDown);
    MenuDown=Toggle;
    if (Change)
    {
        ActiveHand=Left?0:1;
        ShowPanel(!PanelOpen);return true;
    }
    if (!PanelOpen && !BlockUntilUp) return false;
    if (BlockUntilUp && !Held[0] && !Held[1] && !Down(LeftPress) && !Down(RightPress) && !Down(MixLeft) && !Down(MixRight))
        BlockUntilUp=false;
    if (!PanelOpen || BlockUntilUp) return true;
    auto Key=[PC](FKey K){return PC->WasInputKeyJustPressed(K);};
    if (Key(EKeys::Up)||Key(EKeys::Down)||Key(EKeys::Tab))
    {
        Highlight=(Highlight+(Key(EKeys::Up)?Close:1))%(Close+1);
        KeyFocus=true;Cursor={-1,-1};DrawPanel();
    }
    if (KeyFocus && Highlight>=4 && Highlight<=PerchLight && (Key(EKeys::Left)||Key(EKeys::Right)))
    {
        const int I=Highlight-4;
        SetSlider(I,TrackStart(I)+(Levels[I]+(Key(EKeys::Right)?1:-1))*(TrackEnd(I)-TrackStart(I))/20.);
    }
    if (KeyFocus && Key(EKeys::Enter)) {SelectControl(Highlight);return true;}
    FVector2D Aim[2]={{-1,-1},{-1,-1}};
    UMotionControllerComponent* Wands[]={LeftAim.Get(),Pointer.Get()};
    bool Tracked[2]={false,false};
    for (int I=0;I<2;I++)
    {
        Tracked[I]=Wands[I] && Wands[I]->IsTracked();
#if !UE_BUILD_SHIPPING
        if (TestingPanel) Tracked[I]=Wands[I] && SimulateTracking;
#endif
        if (Tracked[I]) Aim[I]=Project(Panel->GetComponentTransform(),Wands[I]->GetComponentTransform());
    }
    if (Dragging<0)
    {
        if (Press[0] || Press[1]) {ActiveHand=Press[0]?0:1;KeyFocus=false;}
        else if (Hit(Aim[ActiveHand])<0 && Hit(Aim[1-ActiveHand])>=0) ActiveHand=1-ActiveHand;
    }
    if (KeyFocus) return true;
    const FVector2D P=Aim[ActiveHand];
    if (Dragging>=0)
    {
        if (!Held[ActiveHand] || !Tracked[ActiveHand])
        {
            Dragging=-1;
            if (PanelDirty) SaveMix();
            PanelDirty=false;
        }
        else if (P.Y>=0 && P.Y<=H) SetSlider(Dragging,P.X);
    }
    const int I=Dragging>=0?Dragging+4:Hit(P);
    if (!Cursor.Equals(P,.45) || Highlight!=I) { Cursor=P;Highlight=I;DrawPanel(); }
    if (Press[ActiveHand] && Dragging<0)
    {
        if (I>=4 && I<=PerchLight) {Dragging=I-4;SetSlider(Dragging,P.X);}
        else SelectControl(I);
    }
    return true;
}

#if !UE_BUILD_SHIPPING
static FAutoConsoleCommandWithWorld TerraceMenuCommand(
    TEXT("Terrace.Menu"), TEXT("Open or dismiss the terrace settings panel in Play."),
    FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
    {
        if (World && World->IsGameWorld())
            if (auto* Controller=World->GetSubsystem<UTerraceMovement>()) Controller->ToggleTerracePanel();
    }));

void UTerraceMovement::TestPanel(UEnhancedPlayerInput* Input)
{
    auto Check=[&](bool Ok,const TCHAR* What)
    {
        if (!Ok) ++Failures;
        UE_LOG(LogTemp,Display,TEXT("PANEL %s %s"),Ok?TEXT("PASS"):TEXT("FAIL"),What);
    };
    auto Press=[Input](UInputAction* A){Input->InjectInputForAction(A,FInputActionValue(true));};
    auto Aim=[&](double X,double Y,bool Left=false)
    {
        auto* Wand=Left?LeftAim.Get():Pointer.Get();
        const FVector Target=Panel->GetComponentTransform().TransformPosition({0,W*.5-X,H*.5-Y});
        const FVector Start=Camera->GetComponentLocation()+FVector(15,Left?-21:21,-25);
        Wand->SetWorldLocationAndRotation(Start,(Target-Start).Rotation());
        Press(Left?GrabLeft.Get():GrabRight.Get());
    };
    auto RainMatches=[&](bool Enabled)
    {
        float Amount=-1;
        if (!Gutter || !Gutter->GetScalarParameterValue(FMaterialParameterInfo(TEXT("RainAmount")),Amount)
            || Amount!=(Enabled ? 1.f : 0.f)) return false;
        for (auto& Mesh:Visuals[0]) if (!Mesh.IsValid() || Mesh->IsVisible()!=Enabled) return false;
        for (TActorIterator<AActor> It(GetWorld()); It; ++It)
        {
            if (!It->ActorHasTag("SaltFoliage")) continue;
            auto* Plant=It->FindComponentByClass<UStaticMeshComponent>();
            if (!Plant) return false;
            const auto& Data=Plant->GetCustomPrimitiveData().Data;
            if (Data.Num()<=11 || Data[8]!=(Enabled?0.f:1.f) || Data[11]!=((Effects&4)?0.f:1.f)) return false;
        }
        int32 Sources=0;
        for (auto& Layer:Layers) if (Layer.Channel==0)
        {
            ++Sources;
            const float Expected=Enabled ? Layer.BaseGain*Levels[0]*.1f : 0.f;
            if (!FMath::IsNearlyEqual(Layer.Audio->VolumeMultiplier,Expected,1.e-6f)) return false;
            if (!Enabled && Layer.Audio->IsPlaying()) return false;
            if (Enabled && GetWorld()->AllowAudioPlayback() && !Layer.Audio->IsPlaying()) return false;
        }
        return Sources==6;
    };
    auto LightsMatch=[&](int Setting)
    {
        if (Levels[4]!=Setting || PerchLights.Num()!=10) return false;
        for (const auto& Item:PerchLights)
            if (!Item.Key.IsValid() || !FMath::IsNearlyEqual(Item.Key->Intensity,Item.Value*(Setting*.1f),.001f)) return false;
        int Count=0;
        for (TActorIterator<AActor> It(GetWorld());It;++It)
            if (It->ActorHasTag("PerchDimmer"))
            {
                auto* Mesh=It->FindComponentByClass<UStaticMeshComponent>();
                if (!Mesh) return false;
                const auto& Data=Mesh->GetCustomPrimitiveData().Data;
                if (Data.Num()<=12 || !FMath::IsNearlyEqual(Data[12],Setting*.1f-1.f)) return false;
                ++Count;
            }
        return Count==2;
    };
    SimulateTracking=true;
    switch (++Step)
    {
        case 1:
            Check(MenuLeft && MenuRight && LeftAim && Pointer && Visuals[0].Num()==3 && Visuals[1].Num()==1 && Visuals[2].Num()==(NewPerch?1:2) && Visuals[3].Num()==1,TEXT("buttons, pointers, rain without curtains, hearth, plants, spray without mist"));
            if (Failures) {FPlatformMisc::RequestExitWithStatus(false,1);return;}
            Press(MenuRight);break;
        case 2:Check(PanelOpen && Panel,TEXT("open"));Press(MenuRight);break;
        case 3:Check(PanelOpen,TEXT("held menu stays open"));Aim(180,Y0);break;
        case 4:
            Check(Effects==14 && Levels[0]==10 && RainMatches(false),TEXT("rain off stops gutter, drops and six rain sources"));
            SetSlider(0,X0+(X1-X0)*.35);
            Check(Levels[0]==7 && RainMatches(false),TEXT("rain stays off during slider change"));
            SelectControl(0);
            Check(Levels[0]==7 && RainMatches(true),TEXT("rain resumes at saved level"));
            SelectControl(0);
            break;
        case 5:Aim(150,Y0+Gap,true);Press(RightPress);break;
        case 6:Check(!HearthLight->IsVisible() && Levels[1]==10 && View==0,TEXT("left pointer switches flame without seat change"));break;
        case 7:Aim(X0,Y0+Gap);break;
        case 8:Check(Levels[1]==0,TEXT("mute from slider"));Aim(X1,Y0+Gap+85);break;
        case 9:Check(Levels[1]==20 && Levels[2]==10,TEXT("drag capture and maximum"));break;
        case 10:Aim(160,Y0+Gap*2);break;
        case 11:Check(Effects==8,TEXT("stop palm motion"));break;
        case 12:Aim(150,Y0+Gap*3);break;
        case 13:
        {
            int32 Muted=0;
            for (auto& Layer:Layers) if (Layer.Weather==EWeather::Surf && !Layer.Audio->IsPlaying() &&
                Layer.Audio->VolumeMultiplier==0.f) ++Muted;
            Check(!Visuals[3][0]->IsVisible() && Effects==0 && Muted==2,TEXT("hide spray and mute breakers"));break;
        }
        case 14:Aim(X0+(X1-X0)*.25,Y0+3*Gap,true);break;
        case 15:
            Check(Levels[3]==5,TEXT("surf slider"));
            SelectControl(3);
            for (const auto& Layer:Layers)
                if (Layer.Weather==EWeather::Surf)
                    Check(FMath::IsNearlyEqual(Layer.Audio->VolumeMultiplier,.5f*Layer.BaseGain,1.e-6f),TEXT("surf returns at half gain"));
            Check(RainMatches(false) && Visuals[3][0]->IsVisible(),TEXT("surf independent from rain"));
            break;
        case 16:Aim(LightLeft,LightY);break;
        case 17:Check(LightsMatch(0) && Levels[3]==5 && !HearthLight->IsVisible(),TEXT("perch lamps off independently"));Aim(LightRight,LightY);break;
        case 18:Check(LightsMatch(20),TEXT("maximum perch lighting"));break;
        case 19:Aim(1030,790);break;
        case 20:Check(Effects==15 && LightsMatch(10) && RainMatches(true) && Levels[1]==10 && Levels[3]==10 && HearthLight->IsVisible(),TEXT("reset"));break;
        case 21:Press(MenuLeft);Press(RightPress);break;
        case 22:Check(!PanelOpen && View==0,TEXT("close and suppress click"));Press(RightPress);break;
        case 23:Check(View==0,TEXT("wait for release"));break;
        case 25:Press(MenuLeft);break;
        case 26:break;
        case 27:Aim(1114,80);break;
        case 28:Check(!PanelOpen && View==0,TEXT("close button"));break;
        case 30:Press(RightPress);break;
        // The menu is polled before locomotion. Inspect the result on the following tick.
        case 32:Check(View==1,TEXT("normal controls restored"));
            UE_LOG(LogTemp,Display,TEXT("PANEL COMPLETE failures=%d"),Failures);
            FPlatformMisc::RequestExitWithStatus(false,Failures?1:0);break;
    }
}
#endif
