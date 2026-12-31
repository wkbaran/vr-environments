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
constexpr float X0=650,X1=1012,Y0=222,Gap=80;
constexpr int Reset=8,Close=9,RainControl=10,MasterControl=11,LampControl=12,SeatControl=13,
    TurnControl=14,GlideControl=15,DarkControl=16,CenterControl=17,ExitControl=18;
constexpr float RainStart=X0,RainEnd=X1;
constexpr double PanelCentimetersPerPixel=.066;
constexpr int Sliders[]={4,5,6,7, RainControl, MasterControl, LampControl};
constexpr int Rows[]={0,1,2,3,SeatControl,TurnControl,GlideControl};
constexpr int Buttons[]={DarkControl,CenterControl,Reset,ExitControl};
int Hit(FVector2D P)
{
    if (P.X<0 || P.X>W || P.Y<0 || P.Y>H) return -1;
    if (P.X>=1060 && P.Y<140) return Close;
    for(int I=0;I<4;++I)
        if(P.Y>=758 && P.Y<=848 && P.X>=48+282*I && P.X<=306+282*I) return Buttons[I];
    for(int I=0;I<7;++I)
    {
        if (P.X>=42 && P.X<583 && FMath::Abs(P.Y-Y0-I*Gap)<37) return Rows[I];
        if (P.X>=614 && P.X<1166 && FMath::Abs(P.Y-Y0-I*Gap)<40) return Sliders[I];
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
        Label(153,46,TEXT("Rain City 2"),42,Text,true);
        Label(484,65,S->DesktopPanel?TEXT("TAB   /   ARROWS   /   ENTER      /      M TO CLOSE"):TEXT("POINT AND SQUEEZE TO SELECT"),17,Sub,true);
        Box(1071,43,82,82,41,S->Highlight==Close?Hover:Card);
        Line({{1097,69},{1127,99}},5,Text); Line({{1127,69},{1097,99}},5,Text);
        Box(49,144,1102,2,1,Hex(TEXT("345061")));
        Label(57,151,TEXT("TERRACE  &  VIEW"),17,Teal,true);
        Label(638,151,TEXT("SOUND  &  ATMOSPHERE"),17,Gold,true);
        const TCHAR* Names[]={TEXT("Rain"),TEXT("Firepit"),TEXT("Palm motion"),TEXT("Flying cabs"),TEXT("View"),TEXT("Snap turn"),TEXT("Glide speed")};
        const TCHAR* Views[]={TEXT("Home"),TEXT("Left sofa"),TEXT("Rail"),TEXT("Right sofa")};
        const TCHAR* Turns[]={TEXT("15°"),TEXT("30°"),TEXT("45°")};
        const TCHAR* Rates[]={TEXT("Slow"),TEXT("Normal"),TEXT("Brisk")};
        const TCHAR* Values[]={Views[S->View],Turns[S->Turn],Rates[S->Glide]};
        const TCHAR* Audio[]={TEXT("Rain"),TEXT("Fire"),TEXT("Breeze"),TEXT("City"),TEXT("Rain intensity"),TEXT("Master volume"),TEXT("Lamps")};
        const int Amount[]={S->Levels[0],S->Levels[1],S->Levels[2],S->Levels[3],(S->Effects&1)?S->RainSteps:0,S->Master,S->Lamp};
        for (int I=0;I<7;I++)
        {
            const float Y=Y0+I*Gap;
            Box(48,Y-34,526,68,16,S->Highlight==Rows[I]?Hover:Card);
            Label(72,Y-20,Names[I],23,Text);
            const bool On=!!(S->Effects&(1<<I));
            Label(365,Y-20,I<4?(On?TEXT("On"):TEXT("Off")):Values[I-4],23,I<4&&!On?Sub:Teal,true);
            if(I>=4) Line({{536,Y-8},{544,Y},{536,Y+8}},3,Sub);
            if (S->Highlight==Sliders[I]) Box(615,Y-36,546,74,16,Card);
            const bool Muted=(I<2&&!On)||(I==6&&S->Night);
            Label(640,Y-36,Audio[I],20,Muted?Sub:Text);
            if(I<4) Label(914,Y-32,TEXT("Max 200%"),15,Sub);
            const float P=X0+(X1-X0)*Amount[I]/20.f;
            const auto Tint=Muted?Sub:(I==4?Teal:Gold);
            Box(X0,Y+12,X1-X0,9,4,Hex(TEXT("456071")));
            if (P>X0) Box(X0,Y+12,P-X0,9,4,Tint);
            Box(P-14,Y+2,28,28,14,S->Dragging==I?Teal:Text);
            Label(1045,Y-13,Muted?FString(TEXT("Off")):FString::Printf(TEXT("%d%%"),(I<4?10:5)*Amount[I]),21,Tint,true);
        }
        Box(49,745,1102,2,1,Hex(TEXT("345061")));
        const TCHAR* Titles[]={S->Night?TEXT("Lights on"):TEXT("Lights out"),TEXT("Recenter view"),TEXT("Reset defaults"),S->ExitArmed?TEXT("Confirm exit"):TEXT("Exit")};
        for(int I=0;I<4;++I){
            Box(48+282*I,764,258,76,18,S->Highlight==Buttons[I]?Hover:Card);
            Label(80+282*I,783,Titles[I],21,(I==3&&S->ExitArmed)?Gold:Text,true);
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
    RainLayers.Reset();LampFaces.Reset();FireReflections.Reset();
    for (TActorIterator<AActor> It(GetWorld());It;++It)
    {
        if(It->ActorHasTag("DimmableLamp"))
            if(auto* L=It->FindComponentByClass<UPointLightComponent>())
                if(!WarmLights.Contains(L)) WarmLights.Add(L,L->Intensity);
        auto* C=It->FindComponentByClass<UStaticMeshComponent>();
        if (!C || !C->GetStaticMesh() || !C->IsVisible() || It->IsHidden() || C->bHiddenInGame) continue;
        const FName Mesh=C->GetStaticMesh()->GetFName();
        if (C->GetMaterial(0) && C->GetMaterial(0)->GetFName()=="M_Catchment")
            Gutter=C->CreateDynamicMaterialInstance(0);
        if (It->ActorHasTag("RainCurtain") || Mesh=="SM_RainDepthLayers" || Mesh=="SM_EaveDrips" ||
            Mesh=="SM_RainSplashes" || Mesh=="SM_RainVolume") {
            Visuals[0].Add(C);
            if (auto* Mat=C->CreateDynamicMaterialInstance(0)) RainLayers.Add(Mat);
        }
        if (C->GetMaterial(0) && C->GetMaterial(0)->GetFName()=="M_Rainwood")
            if (auto* Mat=C->CreateDynamicMaterialInstance(0)) RainLayers.Add(Mat);
        if (const auto* Material=C->GetMaterial(0)){
            const FName Name=Material->GetFName();
            if (Name=="M_HearthJets" || Name=="M_HearthRing96") Visuals[1].Add(C);
        }
        // The service is a single mesh. The tea and glaze share the two light circuits.
        if(Mesh=="SM_CeladonR4"){
            for(int32 I=0; I<C->GetNumMaterials(); ++I){
                auto* Tea=C->GetMaterial(I);
                if(Tea && (Tea->GetFName()=="M_TeaSencha" || Tea->GetFName()=="M_TeaCeladon")){
                    if(auto* Mat=C->CreateDynamicMaterialInstance(I)){
                        LampFaces.Add(Mat);
                        FireReflections.Add(Mat);
                    }
                }
            }
        }
        if(It->ActorHasTag("LampDiffuser"))
            if(auto* Mat=C->CreateDynamicMaterialInstance(0)) LampFaces.Add(Mat);
        if(It->ActorHasTag("ReflectsBurner"))
            if(auto* Mat=C->CreateDynamicMaterialInstance(0)) FireReflections.Add(Mat);
        if (Mesh=="SM_Areca" || Mesh=="SM_ArecaBay" || Mesh=="SM_ArecaRain") Visuals[2].Add(C);
        if (It->ActorHasTag("AirTaxiWest") || It->ActorHasTag("AirTaxiEast")) Visuals[3].Add(C);
    }
    UE_LOG(LogTemp,Display,TEXT("Rain City panel: effects %d %d %d %d, buttons %d/%d"),Visuals[0].Num(),
        Visuals[1].Num(),Visuals[2].Num(),Visuals[3].Num(),int(MenuLeft!=nullptr),int(MenuRight!=nullptr));
    ApplyVisuals();
}

void UTerraceMovement::ApplyVisuals()
{
    for (int I=0;I<4;I++)
        for (auto& Ref:Visuals[I])
            if (auto* C=Ref.Get())
            {
                const bool Enabled=(Effects&(1<<I))!=0;
                if (I==2) C->SetEvaluateWorldPositionOffset(Enabled);
                else C->SetVisibility(Enabled);
            }
    const float Rain=(Effects&1)?RainSteps*.05f:0.f;
    if (Gutter) Gutter->SetScalarParameterValue(TEXT("RainAmount"),Rain);
    for (auto& Layer:RainLayers) if (auto* Mat=Layer.Get()) Mat->SetScalarParameterValue(TEXT("RainAmount"),Rain);
    const float Dim=Night?0.f:.05f*Lamp;
    for(auto& Pair:WarmLights) if(auto* C=Pair.Key.Get()) C->SetIntensity(Pair.Value*Dim);
    for(auto& Ref:LampFaces) if(auto* Mat=Ref.Get()) Mat->SetScalarParameterValue(TEXT("LampGain"),Dim);
    for(auto& Ref:FireReflections) if(auto* Mat=Ref.Get()) Mat->SetScalarParameterValue(TEXT("Burner"),(Effects&2)?1.f:0.f);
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

void UTerraceMovement::SelectControl(int32 Index,int32 Direction)
{
    if(Index!=ExitControl) ExitArmed=false;
    if(Index==Close){ShowPanel(false);return;}
    if(Index==ExitControl){
        if(!ExitArmed){ExitArmed=true;DrawPanel();return;}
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
        Turn=Glide=1;Lamp=Master=20;Night=0;Effects=15;RainSteps=20;
        for(auto& V:Levels) V=10;
    }
    else return;
    ApplyVisuals();ApplyLevels();SaveMix();DrawPanel();
}

void UTerraceMovement::SetSlider(int32 Index,double X)
{
    ExitArmed=false;
    if(Index==5||Index==6){
        int32& V=Index==5?Master:Lamp;
        V=FMath::Clamp(FMath::RoundToInt(20.*(X-X0)/(X1-X0)),0,20);
        if(Index==6){Night=0;ApplyVisuals();}else ApplyLevels();
        PanelDirty=true;DrawPanel();return;
    }
    if(Index==4){
        const int32 Steps=FMath::Clamp(FMath::RoundToInt(20.*(X-RainStart)/(RainEnd-RainStart)),0,20);
        if(Steps==((Effects&1)?RainSteps:0))return;
        if(Steps){RainSteps=Steps;Effects|=1;}else Effects&=~1;
        ApplyVisuals();ApplyLevels();PanelDirty=true;DrawPanel();return;
    }
    const int32 NewValue=FMath::Clamp(FMath::RoundToInt(20.*(X-X0)/(X1-X0)),0,20);
    if (Levels[Index]==NewValue) return;
    Levels[Index]=NewValue;ApplyLevels();PanelDirty=true;DrawPanel();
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
    if (!PanelOpen && PC->WasInputKeyJustPressed(EKeys::R)) SelectControl(0);
    if (!PanelOpen && !BlockUntilUp) return false;
    if (BlockUntilUp && !Held[0] && !Held[1] && !Down(LeftPress) && !Down(RightPress) && !Down(MixLeft) && !Down(MixRight))
        BlockUntilUp=false;
    if (!PanelOpen || BlockUntilUp) return true;
    auto Key=[PC](FKey K){return PC->WasInputKeyJustPressed(K);};
    if (Key(EKeys::Up)||Key(EKeys::Down)||Key(EKeys::Tab))
    {
        static constexpr int Order[]={0,1,2,3,SeatControl,TurnControl,GlideControl,4,5,6,7,RainControl,MasterControl,LampControl,DarkControl,CenterControl,Reset,ExitControl,Close};
        constexpr int Count=UE_ARRAY_COUNT(Order);
        int N=Key(EKeys::Up)?0:Count-1;
        for(int I=0;I<Count;++I) if(Order[I]==Highlight) N=I;
        Highlight=Order[(N+(Key(EKeys::Up)?Count-1:1))%Count];
        KeyFocus=true;Dragging=-1;Cursor={-1,-1};DrawPanel();
    }
    if(KeyFocus && (Key(EKeys::Left)||Key(EKeys::Right))){
        const int D=Key(EKeys::Right)?1:-1;
        const int Values[]={Levels[0],Levels[1],Levels[2],Levels[3],(Effects&1)?RainSteps:0,Master,Lamp};
        for(int I=0;I<7;++I) if(Highlight==Sliders[I]){
            SetSlider(I,X0+(Values[I]+D)*(X1-X0)/20.);return true;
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
    const int I=Dragging>=0?Sliders[Dragging]:Hit(P);
    if (!Cursor.Equals(P,.45) || Highlight!=I) { Cursor=P;Highlight=I;DrawPanel(); }
    if (Press[ActiveHand] && Dragging<0)
    {
        for(int J=0;J<7;++J) if(I==Sliders[J]){
            Dragging=J;SetSlider(J,P.X);return true;
        }
        SelectControl(I);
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
            || !FMath::IsNearlyEqual(Amount,Enabled ? RainSteps*.05f : 0.f)) return false;
        for(auto& Ref:RainLayers){
            float Value=-1;
            auto* Mat=Ref.Get();
            if(!Mat || !Mat->GetScalarParameterValue(FMaterialParameterInfo(TEXT("RainAmount")),Value)
                || !FMath::IsNearlyEqual(Value,Amount)) return false;
        }
        for (auto& Mesh:Visuals[0]) if (!Mesh.IsValid() || Mesh->IsVisible()!=Enabled) return false;
        int32 Sources=0;
        for (auto& Layer:Layers) if (Layer.Channel==0)
        {
            ++Sources;
            const float Expected=Enabled ? Layer.BaseGain*Levels[0]*.1f*FMath::Sqrt(.05f*RainSteps) : 0.f;
            if (!FMath::IsNearlyEqual(Layer.Audio->VolumeMultiplier,Expected,1.e-6f)) return false;
            if (!Enabled && Layer.Audio->IsPlaying()) return false;
            if (Enabled && GetWorld()->AllowAudioPlayback() && !Layer.Audio->IsPlaying()) return false;
        }
        return Sources==6;
    };
    SimulateTracking=true;
    switch (++Step)
    {
        case 1:
            Check(MenuLeft && MenuRight && LeftAim && Pointer && Visuals[0].Num()>=5 && Visuals[1].Num()==1 && Visuals[2].Num()==2 && Visuals[3].Num()==2,TEXT("buttons, pointers, scene groups"));
            if (Failures) {FPlatformMisc::RequestExitWithStatus(false,1);return;}
            Press(MenuRight);break;
        case 2:Check(PanelOpen && Panel,TEXT("open"));Press(MenuRight);break;
        case 3:Check(PanelOpen,TEXT("held menu stays open"));Aim(180,Y0);break;
        case 4:
            Check(Effects==14 && Levels[0]==10 && RainMatches(false),TEXT("rain off stops gutter, drops, curtains and six rain sources"));
            SetSlider(0,X0+(X1-X0)*.35);
            Check(Levels[0]==7 && RainMatches(false),TEXT("rain stays off during slider change"));
            SelectControl(0);
            Check(Levels[0]==7 && RainMatches(true),TEXT("rain resumes at saved level"));
            SetSlider(4,(RainStart+RainEnd)*.5);
            Check(RainSteps==10 && RainMatches(true) && Levels[0]==7,TEXT("half intensity with independent rain volume"));
            SetSlider(4,RainStart);Check(RainMatches(false),TEXT("intensity zero pauses"));
            SelectControl(0);Check(RainSteps==10 && RainMatches(true),TEXT("rain intensity restored"));
            SelectControl(0);
            break;
        case 5:Aim(150,Y0+Gap,true);Press(RightPress);break;
        case 6:
            for(auto& Ref:FireReflections){
                float Value=-1;
                Check(Ref.IsValid() && Ref->GetScalarParameterValue(FMaterialParameterInfo(TEXT("Burner")),Value) && Value==0,TEXT("reflected burner turns off with the fire"));
            }
            for(auto& L:Layers) if(L.Channel==1) Check(!L.Audio->IsPlaying()&&!L.Audio->VolumeMultiplier,TEXT("fire switch silences burner"));
            Check(!HearthLight->IsVisible() && Levels[1]==10 && View==0,TEXT("left pointer switches flame without seat change"));break;
        case 7:Aim(X0,Y0+Gap);break;
        case 8:Check(Levels[1]==0,TEXT("mute from slider"));Aim(X1,Y0+Gap+85);break;
        case 9:Check(Levels[1]==20 && Levels[2]==10,TEXT("drag capture and maximum"));break;
        case 10:Aim(160,Y0+Gap*2);break;
        case 11:Check(Effects==8,TEXT("stop palm motion"));break;
        case 12:Aim(150,Y0+Gap*3);break;
        case 13:
        {
            int32 Muted=0;
            for (auto& Layer:Layers) if (Layer.Weather==EWeather::Taxi && !Layer.Audio->IsPlaying() &&
                Layer.Audio->VolumeMultiplier==0.f) ++Muted;
            Check(!Visuals[3][0]->IsVisible() && Effects==0 && Muted==2,TEXT("hide cabs and mute both fans"));break;
        }
        case 14:Aim(X0+(X1-X0)*.25,Y0+3*Gap,true);break;
        case 15:Check(Levels[3]==5,TEXT("city slider"));break;
        case 16:Aim(730,795);break;
        case 17:Check(Effects==15 && RainMatches(true) && Levels[1]==10 && Levels[3]==10 && HearthLight->IsVisible(),TEXT("reset"));break;
        case 18:Press(MenuLeft);Press(RightPress);break;
        case 19:Check(!PanelOpen && View==0,TEXT("close and suppress click"));Press(RightPress);break;
        case 20:Check(View==0,TEXT("wait for release"));break;
        case 22:Press(MenuLeft);break;
        case 23:break;
        case 24:Aim(1114,80);break;
        case 25:Check(!PanelOpen && View==0,TEXT("close button"));break;
        case 27:Press(RightPress);break;
        // The menu is polled before locomotion. Inspect the result on the following tick.
        case 29:Check(View==1,TEXT("normal controls restored"));
            SelectControl(TurnControl);SelectControl(GlideControl,-1);
            Check(SnapAngle()==45 && GlideRate()==32,TEXT("45 degree snap and slow glide"));
            SelectControl(TurnControl);SelectControl(GlideControl,-1);
            Check(SnapAngle()==15 && GlideRate()==86,TEXT("15 degree snap and brisk glide"));
            SelectControl(DarkControl);
            Check(Night && WarmLights.Num()>=3 && LampFaces.Num()>=1 && HearthLight->IsVisible(),TEXT("night lighting independent of burner"));
            for(auto& Pair:WarmLights) Check(Pair.Key.IsValid() && Pair.Key->Intensity==0,TEXT("interior light off"));
            SetSlider(6,(X0+X1)*.5);Check(!Night && Lamp==10,TEXT("lamp dimmer"));
            SetSlider(5,X0);bool Silent=true;
            for(auto& L:Layers) Silent&=L.Audio->VolumeMultiplier==0;
            Check(Master==0 && Silent,TEXT("master mute all layers"));
            ShowPanel(true);SelectControl(ExitControl);
            Check(PanelOpen&&ExitArmed,TEXT("confirm before exiting"));
            SelectControl(Reset);
            Check(!ExitArmed&&Master==20&&Lamp==20&&!Night&&GlideRate()==56&&SnapAngle()==30,TEXT("restore defaults"));
            SelectControl(SeatControl);Check(View==2&&!PanelOpen,TEXT("view cycle to rail"));
            ShowPanel(true);SelectControl(CenterControl);Check(View==2&&!PanelOpen,TEXT("recenter at rail"));
            Check(RainLayers.Num()>=5,TEXT("weather materials connected"));
            UE_LOG(LogTemp,Display,TEXT("PANEL COMPLETE failures=%d"),Failures);
            FPlatformMisc::RequestExitWithStatus(false,Failures?1:0);break;
    }
}
#endif
