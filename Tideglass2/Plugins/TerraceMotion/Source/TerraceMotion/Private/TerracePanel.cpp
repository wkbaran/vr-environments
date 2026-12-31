#include "TerraceMovement.h"
#include "Camera/CameraComponent.h"
#include "Components/WidgetComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "EngineUtils.h"
#include "Kismet/KismetSystemLibrary.h"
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
constexpr int Reset=8,Close=9,RainControl=10,MasterControl=11,LampControl=12,SeatControl=13,
    TurnControl=14,GlideControl=15,DarkControl=16,CenterControl=17,ExitControl=18,PillowControl=19;
constexpr double PanelCentimetersPerPixel=.066;
// Rows, pointer hit tests and keyboard navigation use the same order and geometry.
constexpr int LeftRows[]={SeatControl,CenterControl,TurnControl,GlideControl,0,RainControl,1,LampControl,DarkControl,2,3};
constexpr int AudioRows[]={MasterControl,4,20,21,5,6,7};
constexpr int Buttons[]={PillowControl,Reset,ExitControl,Close};
// Slider indices 0..5 match the mixer buses. The other three have different ranges.
constexpr int Sliders[]={4,5,6,7,20,21,MasterControl,RainControl,LampControl};
constexpr int MasterSlider=6,RainSlider=7,LampSlider=8;
constexpr float X0=648,X1=1020,RainStart=297,RainEnd=471;
constexpr float Y0=173,Gap=85;
constexpr float LeftY(int I){return 161.f+I*51.f+(I>=4?43.f:0.f);}
constexpr float StartX(int I){return I>=RainSlider?RainStart:X0;}
constexpr float EndX(int I){return I>=RainSlider?RainEnd:X1;}
constexpr int SliderMax(int I){return I==RainSlider?1000:I==MasterSlider?20:40;}
int SliderIndex(int Id){
    for(int I=0;I<UE_ARRAY_COUNT(Sliders);++I) if(Sliders[I]==Id) return I;
    return -1;
}
int Hit(FVector2D P)
{
    if(P.X<0 || P.X>W || P.Y<0 || P.Y>H) return -1;
    if(P.X>=1060 && P.Y<105) return Close;
    if(P.Y>=766 && P.Y<=848)
        for(int I=0;I<4;++I) if(P.X>=48+282*I && P.X<=306+282*I) return Buttons[I];
    if(P.X>=42 && P.X<588)
        for(int I=0;I<UE_ARRAY_COUNT(LeftRows);++I)
            if(FMath::Abs(P.Y-LeftY(I))<=24 && (SliderIndex(LeftRows[I])<0 || P.X>=RainStart-22)) return LeftRows[I];
    if(P.X>=620 && P.X<1166)
        for(int I=0;I<UE_ARRAY_COUNT(AudioRows);++I) if(FMath::Abs(P.Y-Y0-I*Gap)<36) return AudioRows[I];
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
        Box(49,27,64,64,17,Card);
        for(int I=0;I<3;++I){
            float X=72+I*14,Y=41+(I==1?0:8);
            Line({{X,Y},{X-10,Y+23}},5,Teal);
        }
        Label(136,24,TEXT("Tideglass2"),37,Text,true);
        Label(470,44,S->DesktopPanel?TEXT("TAB   /   ARROWS   /   ENTER       M TO CLOSE"):TEXT("POINT AND SQUEEZE TO SELECT"),16,Sub,true);
        Box(1084,24,67,67,34,S->Highlight==Close?Hover:Card);
        Line({{1105,45},{1130,70}},4,Text);Line({{1130,45},{1105,70}},4,Text);
        Box(49,104,1102,2,1,Hex(TEXT("345061")));
        Label(53,109,TEXT("VIEW & MOVEMENT"),16,Teal,true);
        Label(53,356,TEXT("ROOM & WEATHER"),16,Teal,true);
        Label(641,109,TEXT("SOUND"),16,Gold,true);
        Label(819,109,TEXT("100%  =  ORIGINAL MIX"),15,Sub,true);
        auto Track=[&](int I,float Y,bool Muted){
            const float A=StartX(I),B=EndX(I),T=A+(B-A)*S->SliderValue(I)/SliderMax(I);
            const auto Tint=Muted?Sub:(I>=RainSlider?Teal:Gold);
            Box(A,Y-4,B-A,8,4,Hex(TEXT("456071")));
            if(T>A) Box(A,Y-4,T-A,8,4,Tint);
            if(I<MasterSlider||I==LampSlider) Box((A+B)*.5f-1,Y-8,2,16,1,Text);
            Box(T-11,Y-11,22,22,11,S->Dragging==I?Teal:Text);
            int Percent=I==RainSlider?(S->SliderValue(I)?FMath::Max(1,(S->SliderValue(I)+5)/10):0):S->SliderValue(I)*5;
            Label(B+25,Y-17,FString::Printf(TEXT("%d%%"),Percent),18,Tint,true);
        };
        const TCHAR* Names[]={TEXT("View"),TEXT("Recenter view"),TEXT("Snap turn"),TEXT("Glide speed"),
            TEXT("Rain"),TEXT("Rain intensity"),TEXT("Fire"),TEXT("Room lighting"),TEXT("Lights out"),TEXT("Plant motion"),TEXT("Sea spray")};
        const TCHAR* Views[]={TEXT("Home"),TEXT("Left sofa"),TEXT("Rail"),TEXT("Right sofa")};
        const TCHAR* Turns[]={TEXT("15\u00b0"),TEXT("30\u00b0"),TEXT("45\u00b0")};
        const TCHAR* Rates[]={TEXT("Slow"),TEXT("Normal"),TEXT("Brisk")};
        const TCHAR* Values[]={Views[S->View],TEXT(""),Turns[S->Turn],Rates[S->Glide]};
        for(int I=0;I<UE_ARRAY_COUNT(LeftRows);++I){
            const float Y=LeftY(I);
            const int Id=LeftRows[I],Slider=SliderIndex(Id);
            Box(48,Y-23,537,46,12,S->Highlight==Id?Hover:Card);
            Label(67,Y-17,Names[I],19,Text);
            if(Slider>=0){Track(Slider,Y,Id==LampControl&&S->Night);continue;}
            if(I<4){
                Label(369,Y-17,Values[I],19,Teal,true);
                Line({{545,Y-7},{552,Y},{545,Y+7}},3,Sub);
            }else{
                const bool Enabled=Id==DarkControl?S->Night!=0:(S->Effects&(1<<Id))!=0;
                Label(439,Y-17,Enabled?TEXT("On"):TEXT("Off"),18,Enabled?Teal:Sub,true);
                Box(506,Y-12,49,24,12,Enabled?Teal:Sub);
                Box(Enabled?534:509,Y-9,18,18,9,Ink);
            }
        }
        const TCHAR* Audio[]={TEXT("Master volume"),TEXT("Roof rain"),TEXT("Exterior rain"),TEXT("Eaves & runoff"),
            TEXT("Fire volume"),TEXT("Breeze"),TEXT("Surf")};
        for(int I=0;I<UE_ARRAY_COUNT(AudioRows);++I){
            const float Y=Y0+I*Gap;
            const int Id=AudioRows[I],Slider=SliderIndex(Id);
            if(S->Highlight==Id) Box(619,Y-33,536,70,13,Hover);
            const bool Muted=(I>0&&!S->Master)||(I>=1&&I<=3&&!(S->Effects&1))||
                (I==4&&!(S->Effects&2));
            Label(639,Y-32,Audio[I],19,Muted?Sub:Text);
            if(I>0) Label(949,Y-28,Muted?TEXT("Paused"):TEXT("Max 200%"),15,Sub);
            Track(Slider,Y+15,Muted);
        }
        Box(49,748,1102,2,1,Hex(TEXT("345061")));
        const TCHAR* Titles[]={TEXT("Reset pillows"),TEXT("Reset defaults"),S->ExitArmed?TEXT("Confirm exit"):TEXT("Exit"),TEXT("Close")};
        for(int I=0;I<4;++I){
            Box(48+282*I,768,258,76,18,S->Highlight==Buttons[I]?Hover:Card);
            Label(48+282*I+(I==3?88:I==2&&!S->ExitArmed?99:35),786,Titles[I],20,(I==2&&S->ExitArmed)?Gold:Text,true);
        }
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
    Coals.Reset();RainLayers.Reset();LampFaces.Reset();FireReflections.Reset();
    // A replacement pawn can call SetupPanel twice in the same world.
    for (auto& Old:WarmLights) if (auto* Light=Old.Key.Get()) Light->SetIntensity(Old.Value);
    WarmLights.Reset();
    for (TActorIterator<AActor> It(GetWorld());It;++It)
    {
        if (It->ActorHasTag("PerchV3") || It->ActorHasTag("PerchDownlight"))
            if (auto* Light=It->FindComponentByClass<ULocalLightComponent>())
                WarmLights.Add(Light,Light->Intensity);
        auto* C=It->FindComponentByClass<UStaticMeshComponent>();
        if (!C || !C->GetStaticMesh() || !C->IsVisible() || It->IsHidden() || C->bHiddenInGame) continue;
        const FName Mesh=C->GetStaticMesh()->GetFName();
        if (C->GetMaterial(0) && (C->GetMaterial(0)->GetFName()=="M_Catchment" || C->GetMaterial(0)->GetFName()=="M_PerchGutterWater"))
            Gutter=C->CreateDynamicMaterialInstance(0);
        if (Mesh=="SM_RainDepthLayers" || Mesh=="SM_EaveDrips" ||
            Mesh=="SM_RainSplashes" || Mesh=="SM_RainVolume" || It->ActorHasTag("StormBand")){
            Visuals[0].Add(C);
            if(Mesh=="SM_EaveDrips") DripMesh=C;
            if(auto* Mat=C->CreateDynamicMaterialInstance(0)) RainLayers.Add(Mat);
        }
        if(Mesh=="SM_PerchTea" || Mesh=="SM_PerchCeramic" || Mesh=="SM_PerchGlass"){
            if(auto* Mat=C->CreateDynamicMaterialInstance(0)){
                LampFaces.Add(Mat);
                FireReflections.Add(Mat);
            }
        }
        if(Mesh=="SM_FireEmber" || Mesh=="SM_FireCharcoal") Coals.Add(C->CreateDynamicMaterialInstance(0));
        if (C->GetMaterial(0) && (C->GetMaterial(0)->GetFName()=="M_HearthJets" || C->GetMaterial(0)->GetFName()=="M_PerchFlame")) Visuals[1].Add(C);
        if (Mesh=="SM_Areca" || It->ActorHasTag("PerchPlantMotion")) Visuals[2].Add(C);
        if ((Mesh=="SM_Spindrift" || Mesh=="SM_SpindriftHQ") && It->ActorHasTag("SaltSpray")) Visuals[3].Add(C);
    }
    UE_LOG(LogTemp,Display,TEXT("Tideglass panel: effects %d %d %d %d, buttons %d/%d"),Visuals[0].Num(),
        Visuals[1].Num(),Visuals[2].Num(),Visuals[3].Num(),int(MenuLeft!=nullptr),int(MenuRight!=nullptr));
    ApplyVisuals();

}

void UTerraceMovement::UpdateDrain(double Now)
{
    if(DrainStart<0.) return;
    const float Age=float(Now-DrainStart);
    for(auto& Ref:RainLayers) if(auto* Mat=Ref.Get()){
        Mat->SetScalarParameterValue(TEXT("DrainAge"),Age);
        if(Age>=1.5f) Mat->SetScalarParameterValue(TEXT("RainAmount"),0.f);
    }
    if(Age>=1.5f){
        DrainStart=-1.;
        for(auto& Ref:Visuals[0]) if(auto* Mesh=Ref.Get()) Mesh->SetVisibility(false);
        ApplyLevels();
    }
}

void UTerraceMovement::ApplyVisuals()
{
    const bool Wet=(Effects&1)!=0;
    const float Rain=Wet?RainPermille*.001f:0.f;
    const float Now=GetWorld()->GetTimeSeconds();
    if(Wet) DrainStart=-1.;
    else if(RainRunning) DrainStart=Now;
    RainRunning=Wet;
    for(auto& Ref:RainLayers) if(auto* Mat=Ref.Get()){
        if(DrainStart<0.) Mat->SetScalarParameterValue(TEXT("RainAmount"),Rain);
        Mat->SetScalarParameterValue(TEXT("DrainAge"),DrainStart<0.?-1.f:float(Now-DrainStart));
    }
    const bool Fire=(Effects&2)!=0;
    if(Fire) QuenchTime=-1.;
    else if(Burning) QuenchTime=Now;
    Burning=Fire;
    for(auto& Ref:Coals) if(auto* M=Ref.Get(); M && QuenchTime<0.) M->SetScalarParameterValue(TEXT("CoalHeat"),Fire?1.f:0.f);
    const float Dim=Night?0.f:.05f*Lamp;
    for(auto& Pair:WarmLights) if(auto* C=Pair.Key.Get()) C->SetIntensity(Pair.Value*Dim);
    for(auto& Ref:LampFaces) if(auto* M=Ref.Get()) M->SetScalarParameterValue(TEXT("LampGain"),Dim);
    for(auto& Ref:FireReflections) if(auto* M=Ref.Get()) M->SetScalarParameterValue(TEXT("Burner"),Fire?1.f:0.f);
    for (int I=0;I<4;I++)
        for (auto& Ref:Visuals[I])
            if (auto* C=Ref.Get())
            {
                const bool Enabled=(Effects&(1<<I))!=0;
                if (I==2) C->SetEvaluateWorldPositionOffset(Enabled || C->GetOwner()->ActorHasTag("SaltFoliage"));
                else C->SetVisibility(Enabled || (I==0 && DrainStart>=0.));
            }
    if (Gutter) Gutter->SetScalarParameterValue(TEXT("RainAmount"),Rain);
    // CPD 8..11 on weathered vegetation only. This runs on menu changes,
    // never per frame. Store the dry fraction at the transition so a second
    // change halfway through drying cannot make a leaf flash.
    const float Dry = 1.f-Rain;
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        if(It->ActorHasTag("PerchDimmer"))
            if(auto* Mesh=It->FindComponentByClass<UStaticMeshComponent>()) Mesh->SetCustomPrimitiveDataFloat(12,Dim-1.f);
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
    PanelOpen=Open;ExitArmed=false;
    if (Open) DesktopPanel=!WasVR && FApp::CanEverRender() && !GEngine->IsStereoscopic3D();
    if(DesktopPanel)
        if(auto* PC=GetWorld()->GetFirstPlayerController()){
            PC->bShowMouseCursor=Open;
            if(Open) PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false).SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
            else PC->SetInputMode(FInputModeGameOnly());
        }
    BlockUntilUp=true;
    CanLand=false;Pad=Terrace::EPad::Idle;Trail->SetVisibility(false);
    MixDirection=0;WaitForRelease=false;
    if (MixText) MixText->SetVisibility(false);
    Highlight=Dragging=-1;KeyFocus=false;Cursor={-1,-1};
    if (!Open)
    {
        if (PanelDirty) SaveMix();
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

void UTerraceMovement::SelectControl(int32 Index,int32 Direction)
{
    if(Index!=ExitControl) ExitArmed=false;
    if(Index==PillowControl){ResetPillows();DrawPanel();return;}
    if(Index==Close){ShowPanel(false);return;}
    if(Index==ExitControl){
        if(!ExitArmed || GetWorld()->GetTimeSeconds()>=ConfirmUntil){ExitArmed=true;ConfirmUntil=GetWorld()->GetTimeSeconds()+5.;DrawPanel();return;}
        ShowPanel(false);
        UKismetSystemLibrary::QuitGame(this,GetWorld()->GetFirstPlayerController(),EQuitPreference::Quit,false);
        return;
    }
    if(Index==SeatControl||Index==CenterControl){
        ShowPanel(false);
        Choose(Index==CenterControl?View:(View+4+Direction)%4);return;
    }
    if(Index==TurnControl) Turn=(Turn+3+Direction)%3;
    else if(Index==GlideControl) Glide=(Glide+3+Direction)%3;
    else if(Index==DarkControl) Night=!Night;
    else if(Index>=0 && Index<4) Effects^=1<<Index;
    else if(Index==Reset){
        Turn=Glide=1;Lamp=Master=20;Night=0;Effects=15;RainPermille=1000;
        for(auto& V:Levels) V=20;
        ResetPillows();Choose(0);
    }
    else return;
    ApplyVisuals();ApplyLevels();SaveMix();DrawPanel();
}

void UTerraceMovement::CheckExitTimeout(double Now)
{
    if(ExitArmed && Now>=ConfirmUntil){ExitArmed=false;DrawPanel();}
}

int32 UTerraceMovement::SliderValue(int32 Index) const
{
    if(Index==MasterSlider) return Master;
    if(Index==LampSlider) return Lamp;
    if(Index==RainSlider) return (Effects&1)?RainPermille:0;
    return Levels[Index];
}

void UTerraceMovement::SetSlider(int32 Index,double X)
{
    const bool Redraw=ExitArmed;
    ExitArmed=false;
    const double U=FMath::Clamp((X-StartX(Index))/(EndX(Index)-StartX(Index)),0.,1.);
    const int Value=FMath::RoundToInt(U*SliderMax(Index));
    if(Value==SliderValue(Index) && !(Index==LampSlider && Night)){
        if(Redraw) DrawPanel();
        return;
    }
    if(Index==MasterSlider) Master=Value;
    else if(Index==LampSlider){Lamp=Value;Night=0;ApplyVisuals();}
    else if(Index==RainSlider){
        if(Value){RainPermille=Value;Effects|=1;}else Effects&=~1;
        ApplyVisuals();
    }
    else Levels[Index]=Value;
    if(Index!=LampSlider) ApplyLevels();
    MarkMixDirty();DrawPanel();
}

bool UTerraceMovement::PanelInput(UEnhancedPlayerInput* Input,APlayerController* PC)
{
    auto Down=[Input](UInputAction* A){return A && Input->GetActionValue(A).Get<bool>();};
    const bool Left=Down(MenuLeft),Right=Down(MenuRight);
    const bool Toggle=Left || Right || PC->IsInputKeyDown(EKeys::M);
    const bool Held[]={Down(GrabLeft),Down(GrabRight)||(PanelOpen&&DesktopPanel&&PC->IsInputKeyDown(EKeys::LeftMouseButton))};
    const bool Press[]={Held[0]&&!TriggerDown[0],Held[1]&&!TriggerDown[1]};
    TriggerDown[0]=Held[0];TriggerDown[1]=Held[1];
    const bool Change=(Toggle&&!MenuDown);
    MenuDown=Toggle;
    if (Change)
    {
        ActiveHand=Left?0:1;
        ShowPanel(!PanelOpen);return true;
    }
    if (!PanelOpen && !BlockUntilUp && PC->WasInputKeyJustPressed(EKeys::R)) SelectControl(0);
    if (!PanelOpen && !BlockUntilUp) return false;
    if (BlockUntilUp && !Held[0] && !Held[1] && !Down(LeftPress) && !Down(RightPress) && !Down(MixLeft) && !Down(MixRight)
        && !PC->IsInputKeyDown(EKeys::LeftMouseButton) && !PC->IsInputKeyDown(EKeys::W)
        && !PC->IsInputKeyDown(EKeys::A) && !PC->IsInputKeyDown(EKeys::S) && !PC->IsInputKeyDown(EKeys::D)
        && !PC->IsInputKeyDown(EKeys::Q) && !PC->IsInputKeyDown(EKeys::E)
        && !PC->IsInputKeyDown(EKeys::C) && !PC->IsInputKeyDown(EKeys::Home))
        BlockUntilUp=false;
    if (!PanelOpen || BlockUntilUp) return true;
    auto Key=[PC](FKey K){return PC->WasInputKeyJustPressed(K);};
    if (Dragging<0 && (Key(EKeys::Up)||Key(EKeys::Down)||Key(EKeys::Tab)))
    {
        constexpr int Count=UE_ARRAY_COUNT(LeftRows)+UE_ARRAY_COUNT(AudioRows)+UE_ARRAY_COUNT(Buttons);
        int Order[Count],Pos=0;
        for(int Id:LeftRows) Order[Pos++]=Id;
        for(int Id:AudioRows) Order[Pos++]=Id;
        for(int Id:Buttons) Order[Pos++]=Id;
        int N=Key(EKeys::Up)?0:Count-1;
        for(int I=0;I<Count;++I) if(Order[I]==Highlight) N=I;
        Highlight=Order[(N+(Key(EKeys::Up)?Count-1:1))%Count];
        KeyFocus=true;Dragging=-1;Cursor={-1,-1};DrawPanel();
    }
    if(KeyFocus && (Key(EKeys::Left)||Key(EKeys::Right))){
        const int D=Key(EKeys::Right)?1:-1;
        const int I=SliderIndex(Highlight);
        if(I>=0){
            const int Increment=I==RainSlider?50:1;
            SetSlider(I,StartX(I)+(SliderValue(I)+Increment*D)*double(EndX(I)-StartX(I))/SliderMax(I));
            return true;
        }
        if (Highlight>=SeatControl&&Highlight<=GlideControl) SelectControl(Highlight,D);
        return true;
    }
    if (KeyFocus && (Key(EKeys::Enter)||Key(EKeys::SpaceBar))) {SelectControl(Highlight);return true;}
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
    if(DesktopPanel){
        FVector Pos,Dir;
        if((Tracked[1]=PC->DeprojectMousePositionToWorld(Pos,Dir)))
            Aim[1]=Project(Panel->GetComponentTransform(),FTransform(Dir.Rotation(),Pos));
        ActiveHand=1;
    }
    if (Dragging<0)
    {
        if ((Press[0]&&Tracked[0]) || (Press[1]&&Tracked[1])) {ActiveHand=Press[0]&&Tracked[0]?0:1;KeyFocus=false;}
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
        }
        else if (P.Y>=0 && P.Y<=H) SetSlider(Dragging,P.X);
    }
    const int I=Dragging>=0?Sliders[Dragging]:Hit(P);
    if (!Cursor.Equals(P,.45) || Highlight!=I) { Cursor=P;Highlight=I;DrawPanel(); }
    if (Press[ActiveHand] && Dragging<0)
    {
        for(int J=0;J<UE_ARRAY_COUNT(Sliders);++J) if(I==Sliders[J]){
            Dragging=J;SetSlider(J,P.X);return true;
        }
        SelectControl(I);
    }
    return true;
}

#if !UE_BUILD_SHIPPING
void UTerraceMovement::TestUpgrade(bool Reload)
{
    bool GoodState=View==0 && !(Effects&1) && DrainStart<0. && !RainRunning;
    for(auto& L:Layers) if(IsRainBus(L.Channel))
        GoodState &= !L.Audio->IsPlaying() && L.Audio->VolumeMultiplier==0.f;
    for(auto& C:Visuals[0]) GoodState &= C.IsValid() && !C->IsVisible();
    if(!Reload){
        GoodState &= Levels[RoofBus]==0 && Levels[ExteriorBus]==0 && Levels[RunoffBus]==0
            && Levels[SurfBus]==32 && Lamp==36;
        auto Set=[&](int I,double U){SetSlider(I,StartX(I)+U*(EndX(I)-StartX(I)));};
        Set(RainSlider,.6);Set(RoofBus,.125);Set(ExteriorBus,0);Set(RunoffBus,.375);
        Set(FireBus,.175);Set(LampSlider,.2);
        SelectControl(1);SelectControl(DarkControl);SelectControl(0);
    }else{
        GoodState &= Night && Lamp==8 && Levels[FireBus]==7 && !(Effects&2) && RainPermille==600
            && Levels[RoofBus]==5 && Levels[ExteriorBus]==0 && Levels[RunoffBus]==15 && Levels[SurfBus]==32;
        SelectControl(0);
        GoodState &= RainRunning && RainPermille==600 && Levels[ExteriorBus]==0;
        SelectControl(1);SelectControl(DarkControl);
        GoodState &= !Night && Lamp==8 && Levels[FireBus]==7;
    }
    UE_LOG(LogTemp,Display,TEXT("SAVE %s COMPLETE failures=%d"),Reload?TEXT("RELOAD"):TEXT("UPGRADE"),GoodState?0:1);
    FPlatformMisc::RequestExitWithStatus(false,GoodState?0:1);
}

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
            || !FMath::IsNearlyEqual(Amount,Enabled ? RainPermille*.001f : 0.f)) return false;
        for(auto& Ref:RainLayers){
            float Value=-1;
            auto* Mat=Ref.Get();
            if(!Mat || !Mat->GetScalarParameterValue(FMaterialParameterInfo(TEXT("RainAmount")),Value)
                || !FMath::IsNearlyEqual(Value,Amount)) return false;
        }
        for (auto& Mesh:Visuals[0]) if (!Mesh.IsValid() || Mesh->IsVisible()!=Enabled) return false;
        int32 Sources=0;
        for (auto& Layer:Layers) if (IsRainBus(Layer.Channel))
        {
            ++Sources;
            const float Expected=Enabled ? Layer.BaseGain*Levels[Layer.Channel]*.05f*FMath::Sqrt(.001f*RainPermille) : 0.f;
            if (!FMath::IsNearlyEqual(Layer.Audio->VolumeMultiplier,Expected,1.e-6f)) return false;
            if (!Enabled && Layer.Audio->IsPlaying()) return false;
            if (Expected>0.f && GetWorld()->AllowAudioPlayback() && !Layer.Audio->IsPlaying()) return false;
        }
        return Sources==6;
    };
    SimulateTracking=true;
    switch (++Step)
    {
        case 1:
            Check(MenuLeft && MenuRight && LeftAim && Pointer && Visuals[0].Num()>=5 && Visuals[1].Num()==1 && Visuals[2].Num()>=1 && Visuals[3].Num()==1,TEXT("buttons, pointers, scene groups"));
            if (Failures) {FPlatformMisc::RequestExitWithStatus(false,1);return;}
            Press(MenuRight);break;
        case 2:Check(PanelOpen && Panel,TEXT("open"));Press(MenuRight);break;
        case 3:Check(PanelOpen,TEXT("held menu stays open"));Aim(180,LeftY(4));break;
        case 4:
            Check(DrainStart>=0. && DripMesh.IsValid() && DripMesh->IsVisible(),TEXT("last drips stay visible after stop"));
            UpdateDrain(DrainStart+1.6);
            Check(Effects==14 && Levels[0]==20 && RainMatches(false),TEXT("rain off stops gutter, drops, curtains and six rain sources"));
            SetSlider(0,X0+(X1-X0)*.35);
            Check(Levels[0]==14 && RainMatches(false),TEXT("rain stays off during slider change"));
            SelectControl(0);
            Check(Levels[0]==14 && RainMatches(true),TEXT("rain resumes at saved level"));
            SetSlider(RainSlider,(RainStart+RainEnd)*.5);
            Check(RainPermille==500 && RainMatches(true) && Levels[0]==14,TEXT("half intensity with independent rain volume"));
            SetSlider(RainSlider,RainStart);UpdateDrain(DrainStart+1.6);Check(RainMatches(false),TEXT("intensity zero pauses"));
            SelectControl(0);Check(RainPermille==500 && RainMatches(true),TEXT("rain intensity restored"));
            SelectControl(0);
            break;
        case 5:Aim(150,LeftY(6),true);Press(RightPress);break;
        case 6:
            for(auto& Ref:FireReflections){
                float Value=-1;
                Check(Ref.IsValid() && Ref->GetScalarParameterValue(FMaterialParameterInfo(TEXT("Burner")),Value) && Value==0,TEXT("reflected burner turns off with the fire"));
            }
            for(auto& L:Layers) if(L.Channel==1) Check(!L.Audio->IsPlaying()&&!L.Audio->VolumeMultiplier,TEXT("fire switch silences burner"));
            Check(!HearthLight->IsVisible() && Levels[1]==20 && View==0,TEXT("left pointer switches flame without seat change"));break;
        case 7:Aim(X0,Y0+Gap*4);break;
        case 8:Check(Levels[1]==0,TEXT("mute from slider"));Aim(X1,Y0+Gap*5);break;
        case 9:Check(Levels[1]==40 && Levels[2]==20,TEXT("drag capture and maximum"));break;
        case 10:Aim(160,LeftY(9));break;
        case 11:Check(Effects==8,TEXT("stop plant motion"));break;
        case 12:Aim(150,LeftY(10));break;
        case 13:
        {
            int32 Audible=0;
            for(auto& Layer:Layers) if(Layer.Channel==SurfBus && Layer.Audio->VolumeMultiplier>0.f) ++Audible;
            Check(!Visuals[3][0]->IsVisible() && Effects==0 && Audible==2,TEXT("surf remains audible without spray"));break;
        }
        case 14:Aim(X0+(X1-X0)*.25,Y0+6*Gap,true);break;
        case 15:Check(Levels[3]==10,TEXT("surf slider"));break;
        case 16:Aim(450,795);break;
        case 17:Check(Effects==15 && RainMatches(true) && Levels[1]==20 && Levels[3]==20 && HearthLight->IsVisible(),TEXT("reset"));break;
        case 18:Press(MenuLeft);Press(RightPress);break;
        case 19:Check(!PanelOpen && View==0,TEXT("close and suppress click"));Press(RightPress);break;
        case 20:Check(View==0,TEXT("wait for release"));break;
        case 22:Press(MenuLeft);break;
        case 23:break;
        case 24:Aim(1114,80);break;
        case 25:Check(!PanelOpen && View==0,TEXT("close button"));break;
        case 27:Press(RightPress);break;
        // The menu is polled before locomotion. Inspect the result on the following tick.
        case 29:{Check(View==1,TEXT("normal controls restored"));
            SelectControl(TurnControl);SelectControl(GlideControl,-1);
            Check(SnapAngle()==45 && GlideRate()==32,TEXT("45 degree snap and slow glide"));
            SelectControl(TurnControl);SelectControl(GlideControl,-1);
            Check(SnapAngle()==15 && GlideRate()==86,TEXT("15 degree snap and brisk glide"));
            SelectControl(DarkControl);
            Check(Night && WarmLights.Num()>=3 && LampFaces.Num()>=1 && HearthLight->IsVisible(),TEXT("night lighting independent of burner"));
            for(auto& Pair:WarmLights) Check(Pair.Key.IsValid() && Pair.Key->Intensity==0,TEXT("interior light off"));
            SetSlider(LampSlider,(RainStart+RainEnd)*.5);Check(!Night && Lamp==20,TEXT("lamp dimmer"));
            SetSlider(MasterSlider,X0);bool Silent=true;
            for(auto& L:Layers) Silent&=L.Audio->VolumeMultiplier==0;
            Check(Master==0 && Silent,TEXT("master mute all layers"));
            ShowPanel(true);SelectControl(ExitControl);
            Check(PanelOpen&&ExitArmed,TEXT("confirm before exiting"));
            CheckExitTimeout(ConfirmUntil+.1);
            Check(!ExitArmed && PanelOpen,TEXT("exit confirmation expires"));
            SelectControl(Reset);
            Check(View==0,TEXT("defaults return home"));
            Check(!ExitArmed&&Master==20&&Lamp==20&&!Night&&GlideRate()==56&&SnapAngle()==30,TEXT("restore defaults"));
            Choose(1);SelectControl(SeatControl);Check(View==2&&!PanelOpen,TEXT("view cycle to rail"));
            ShowPanel(true);SelectControl(CenterControl);Check(View==2&&!PanelOpen,TEXT("recenter at rail"));
            Check(RainLayers.Num()>=5,TEXT("weather materials connected"));
            Check(Pillows.Num()==4,TEXT("four pillows available"));
            const int PrevView=View;
            auto Set=[&](int I,double Ratio){SetSlider(I,StartX(I)+(EndX(I)-StartX(I))*Ratio);};
            Set(RainSlider,.613);Check(RainPermille==613,TEXT("continuous rain drag"));
            Set(RainSlider,.6);Set(RoofBus,.125);Set(ExteriorBus,0.);Set(RunoffBus,.375);
            Check(RainMatches(true) && Levels[RoofBus]==5 && Levels[ExteriorBus]==0 && Levels[RunoffBus]==15,TEXT("independent roof exterior and runoff at 60 percent"));
            Set(FireBus,.175);Set(LampSlider,.2);
            if(Pillows.Num()==4 && Pillows[0].IsValid()) Pillows[0]->AddWorldOffset(FVector(0,0,6));
            SelectControl(PillowControl);
            Check(Pillows.Num()==4 && Pillows[0].IsValid() && Pillows[0]->GetComponentTransform().Equals(Homes[0],.01) && View==PrevView && Levels[FireBus]==7 && Lamp==8,TEXT("pillow reset leaves view and mix alone"));
            SelectControl(1);SelectControl(DarkControl);
            Check(!HearthLight->IsVisible() && Night && Lamp==8,TEXT("both light sources off"));
            SelectControl(1);
            Check(HearthLight->IsVisible() && Night && Levels[FireBus]==7,TEXT("fire resumes at 35 percent in dark room"));
            SelectControl(DarkControl);
            for(auto& Pair:WarmLights)Check(FMath::IsNearlyEqual(Pair.Key->Intensity,Pair.Value*.4f,.001f),TEXT("room returns to 40 percent"));
            Set(FireBus,0.);
            Check(Visuals[1][0]->IsVisible() && HearthLight->IsVisible(),TEXT("muting fire preserves flame and light"));
            Set(SurfBus,0.);
            Check(Visuals[3][0]->IsVisible(),TEXT("muting surf preserves sea spray"));
            for(int I=0;I<UE_ARRAY_COUNT(AudioRows);++I) Check(Hit({X0,Y0+Gap*I})==AudioRows[I],TEXT("sound hit target"));
            for(int I=0;I<UE_ARRAY_COUNT(LeftRows);++I) Check(Hit({RainStart,LeftY(I)})==LeftRows[I],TEXT("room hit target"));
            ShowPanel(true);
            break;
        }
        case 30:Aim(X0+(X1-X0)*.25,Y0+Gap,true);break;
        case 31:
            Check(Dragging==RoofBus && Levels[RoofBus]==10,TEXT("left drag acquired"));
            SimulateTracking=false;Aim(X1,Y0+Gap,true);break;
        case 32:
            Check(Dragging<0 && Levels[RoofBus]==10 && !PanelDirty,TEXT("tracking loss ends drag at last valid value"));
            Aim(X1,Y0+Gap,true);break;
        case 33:
            Check(Dragging<0 && Levels[RoofBus]==10,TEXT("held trigger cannot restart drag"));
            SetSlider(RoofBus,X0);SetSlider(ExteriorBus,X0);SetSlider(RunoffBus,X0);
            Check(RainMatches(true),TEXT("silent storm remains visible"));
            SetSlider(RoofBus,(X0+X1)*.5);AdjustShortcut(RoofBus,-1);
            Check(Levels[RoofBus]==18 && !Levels[ExteriorBus] && !Levels[RunoffBus],TEXT("group shortcut honors individual mutes"));
            UE_LOG(LogTemp,Display,TEXT("PANEL COMPLETE failures=%d"),Failures);
            FPlatformMisc::RequestExitWithStatus(false,Failures?1:0);break;
    }
}
#endif
