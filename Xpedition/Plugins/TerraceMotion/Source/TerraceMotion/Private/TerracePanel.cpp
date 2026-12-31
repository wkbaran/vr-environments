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
#include "Engine/Engine.h"
#include "Misc/FileHelper.h"
#include "UnrealClient.h"
#include "Kismet/KismetSystemLibrary.h"

namespace
{
constexpr int W=1440,H=1024;
constexpr double PanelCentimetersPerPixel=.066;
enum ECabinControl { SeatControl,CenterControl,TurnControl,GlideControl,LampSlider,DarkControl,
    RippleControl,DisplayControl,MusicControl,MasterSlider,BrownSlider,DriveSlider,AirSlider,FlexSlider,WaterSlider,MusicSlider,
    PillowControl,Reset,ExitControl,Close,CountControls };
constexpr float X0=799,X1=1244, LX0=332,LX1=585;
constexpr float ActionX[]={42,403,764,1080,1398};
float RowY(int I){return I<4 ? 206+74*I : I<9 ? 570+74*(I-4) : 208+105*(I-MasterSlider);}
bool IsSlider(int I){return I==LampSlider || (I>=MasterSlider && I<=MusicSlider);}
int Maximum(int I){return I<=MasterSlider ? 100 : 200;}
int Hit(FVector2D P)
{
    if (P.Y>=910 && P.Y<=996)
        for(int I=0;I<4;++I) if(P.X>=ActionX[I] && P.X<=ActionX[I+1]-12) return PillowControl+I;
    for(int I=0;I<PillowControl;++I){
        const bool Right=I>=MasterSlider;
        if(P.X>=(Right?758:42) && P.X<=(Right?1398:713) && FMath::Abs(P.Y-RowY(I))<=(Right?47:35)) return I;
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
        Box(1,1,W-2,H-2,40,Hex(TEXT("426476")));
        Box(5,5,W-10,H-10,36,Ink);
        for(int I=0;I<3;++I) Line({{67.f+I*16,55.f-6*I},{54.f+I*16,82.f-6*I}},6,Teal);
        Label(131,25,TEXT("Xpedition"),40,Text,true);
        Label(416,49,TEXT("FLIGHT DECK"),19,Sub,true);
        Label(870,48,S->DesktopPanel?TEXT("Click or drag   /   M to close"):TEXT("Point and squeeze to select or drag"),20,Sub);
        Box(42,109,1356,2,1,Hover);
        Label(54,123,TEXT("VIEW & MOVEMENT"),20,Teal,true);
        Label(54,481,TEXT("CABIN"),20,Teal,true);
        Label(778,123,TEXT("SOUND"),20,Gold,true);
        const TCHAR* Names[]={TEXT("View"),TEXT("Recenter view"),TEXT("Snap turn"),TEXT("Glide speed"),
            TEXT("Room lighting"),TEXT(""),TEXT("Ripples"),TEXT("Displays"),TEXT("Music"),
            TEXT("Master volume"),TEXT("Brown noise"),TEXT("Drive thrum"),TEXT("Airflow / whoosh"),
            TEXT("Hull creaks"),TEXT("Water"),TEXT("Music")};
        const TCHAR* Views[]={TEXT("Home"),TEXT("Far sofa"),TEXT("Window"),TEXT("Pilot"),TEXT("Near sofa"),TEXT("Gallery")};
        const TCHAR* Speeds[]={TEXT("Slow"),TEXT("Normal"),TEXT("Brisk")};
        for(int I=0;I<PillowControl;++I)
        {
            const bool Audio=I>=MasterSlider;
            const float Y=RowY(I), X=Audio?758:42;
            const bool Off=(I==WaterSlider && !(S->Effects&1)) || (I==MusicSlider && !(S->Effects&8));
            Box(X,Y-(Audio?47:34),Audio?640:671,Audio?94:68,14,S->Highlight==I?Hover:Card);
            const FString Name=I==DarkControl?((S->Effects&2)?TEXT("Lights out"):TEXT("Lights on")):Names[I];
            Label(X+22,Y-(Audio?44:23),Name+(Off?TEXT("  (off)"):TEXT("")),I==LampSlider?21:26,Off?Sub:Text);
            if(IsSlider(I))
            {

                const int V=S->SliderValue(I);
                const float Start=Audio?X0:LX0, End=Audio?X1:LX1;
                const float Pos=Start+(End-Start)*V/Maximum(I), RY=Y+(Audio?20:0);
                const auto Tint=Audio?(Off?Sub:Gold):Teal;
                Box(Start,RY-6,End-Start,12,6,Hex(TEXT("456071")));
                Box(Start,RY-6,FMath::Max(1.f,Pos-Start),12,6,Tint);
                if(Maximum(I)==200) Box((Start+End)*.5f-1,RY-12,3,24,1,Sub);
                Box(Pos-17,RY-17,34,34,17,S->Dragging==I?Tint:Text);
                Label(End+28,RY-21,FString::Printf(TEXT("%d%%"),V),22,V>100?Teal:Tint,true);
            }
            else if(I>=RippleControl){
                const bool On=(S->Effects&(I==RippleControl?1:I==DisplayControl?4:8))!=0;
                Box(600,Y-20,83,40,20,On?Teal:Sub);
                Box(On?648:606,Y-15,30,30,15,Ink);
            } else {
                if(I==SeatControl) Label(414,Y-22,Views[S->View],24,Teal,true);
                if(I==TurnControl) Label(414,Y-22,FString::Printf(TEXT("%d\u00b0"),int(S->SnapAngle())),24,Teal,true);
                if(I==GlideControl) Label(414,Y-22,Speeds[S->Glide],24,Teal,true);
                Line({{659,Y-10},{670,Y},{659,Y+10}},4,Teal);
            }
        }
        const TCHAR* Buttons[]={TEXT("Reset pillows"),TEXT("Reset defaults"),S->ConfirmUntil>0.?TEXT("Confirm exit"):TEXT("Exit"),TEXT("Close")};
        for(int I=0;I<4;++I){
            Box(ActionX[I],910,ActionX[I+1]-ActionX[I]-12,86,17,S->Highlight==PillowControl+I?Hover:Card);
            Label(ActionX[I]+32,930,Buttons[I],25,I==2?Gold:I==3?Teal:Text,true);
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
    Fixtures.Reset();LampFaces.Reset();DisplayLights.Reset();
    for (auto& Group:Visuals) Group.Reset();
    for (TActorIterator<AActor> It(GetWorld());It;++It)
    {
        if (It->ActorHasTag("CabinLight"))
            if(auto* Light=It->FindComponentByClass<ULightComponent>())
            {
                Fixtures.Add(Light,Light->Intensity);
                const FVector P=Light->GetComponentLocation();
                if ((FMath::Abs(P.Z-104.)<.5 && P.Y<-1200.) || P.Equals(FVector(-76,-529,84),.5))
                    DisplayLights.Add(Light);
            }
        auto* C=It->FindComponentByClass<UStaticMeshComponent>();
        if (!C || !C->GetStaticMesh() || !C->IsVisible() || It->IsHidden() || C->bHiddenInGame) continue;
        const FName Mesh=C->GetStaticMesh()->GetFName();
        if (Mesh=="SM_Water") Gutter=C->CreateDynamicMaterialInstance(0);
        if (Mesh=="SM_Display" || Mesh=="SM_Chart") Visuals[2].Add(C);
        for(int Slot=0;Slot<C->GetNumMaterials();++Slot)
            if(auto* M=C->GetMaterial(Slot)){
                const FName Name=M->GetFName();
                if(Name=="M_Amber" || Name=="M_Ice" || Name=="M_Glow" || Name=="M_Tea" || Name=="M_Pot")
                    LampFaces.Add(C->CreateDynamicMaterialInstance(Slot));
            }
    }
    UE_LOG(LogTemp,Display,TEXT("Cabin fixtures=%d screens=%d materials=%d display lights=%d"),Fixtures.Num(),Visuals[2].Num(),LampFaces.Num(),DisplayLights.Num());
    ApplyVisuals();
}

void UTerraceMovement::ApplyVisuals()
{
    const float Gain=(Effects&2) ? Lamp*.01f : 0.f;
    for (auto& Pair:Fixtures) if (auto* C=Pair.Key.Get())
        C->SetIntensity(Pair.Value*(DisplayLights.Contains(Pair.Key) ? ((Effects&4)?1.f:0.f) : Gain));
    for (auto& Ref:LampFaces) if(auto* M=Ref.Get()) M->SetScalarParameterValue(TEXT("LampGain"),Gain);
    for (auto& Ref:Visuals[2]) if(auto* C=Ref.Get()) C->SetVisibility((Effects&4)!=0);
    if(Gutter) Gutter->SetScalarParameterValue(TEXT("Ripples"),(Effects&1)?1.f:0.f);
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
    PanelOpen=Open; ConfirmUntil=0.;
    if (Open) DesktopPanel=!WasVR && FApp::CanEverRender() && !GEngine->IsStereoscopic3D();
    if (DesktopPanel) if (auto* PC=GetWorld()->GetFirstPlayerController())
    {
        PC->bShowMouseCursor=Open;
        if(Open) PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false).SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
        else PC->SetInputMode(FInputModeGameOnly().SetConsumeCaptureMouseDown(false));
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
        Panel->SetTintColorAndOpacity(FLinearColor(2,2,2,1));
        Panel->SetWindowFocusable(false);
        Panel->SetBackgroundColor(FLinearColor::Transparent);
        Panel->SetManuallyRedraw(true);
        Panel->SetWorldScale3D(FVector(PanelCentimetersPerPixel));
        Panel->RegisterComponent();
        if (FSlateApplication::IsInitialized() && FApp::CanEverRender())
            Panel->SetSlateWidget(SNew(STerracePanel).Controller(this));
    }
    FRotator Look=Camera->GetComponentRotation();
    Look.Roll=0;Look.Pitch=FMath::Clamp(Look.Pitch,-75.,75.);
    const FVector At=Camera->GetComponentLocation()+Look.Vector()*107.;
    Panel->SetWorldLocationAndRotation(At,(-Look.Vector()).Rotation());
    Panel->SetComponentTickEnabled(true);Panel->SetVisibility(true);DrawPanel();
}


void UTerraceMovement::ResetPillows()
{
    for(int I=0;I<Pillows.Num();++I) Restore(I);
}

void UTerraceMovement::SelectControl(int32 Index,int32 Direction)
{
    if(Index!=ExitControl) ConfirmUntil=0.;
    if(Index==Close){ShowPanel(false);return;}
    if(Index==PillowControl){ResetPillows();DrawPanel();return;}
    if(Index==ExitControl){
        const double Now=GetWorld()->GetTimeSeconds();
        if(Now>=ConfirmUntil){ConfirmUntil=Now+5.;DrawPanel();return;}
        ShowPanel(false);
        UKismetSystemLibrary::QuitGame(this,GetWorld()->GetFirstPlayerController(),EQuitPreference::Quit,false);
        return;
    }
    if(Index==SeatControl || Index==CenterControl){
        ShowPanel(false);
        Choose(Index==CenterControl?View:(View+6+Direction)%6);
        return;
    }
    if(Index==TurnControl) Turn=(Turn+3+Direction)%3;
    else if(Index==GlideControl) Glide=(Glide+3+Direction)%3;
    else if(Index==DarkControl) Effects^=2;
    else if(Index==RippleControl) Effects^=1;
    else if(Index==DisplayControl) Effects^=4;
    else if(Index==MusicControl) Effects^=8;
    else if(Index==Reset){
        Turn=Glide=1;Lamp=100;Effects=7;ResetMix();
        ResetPillows();ShowPanel(false);Choose(0);
    }
    else return;
    ApplyVisuals();ApplyLevels();SaveMix();DrawPanel();
}

int32 UTerraceMovement::SliderBus(int32 Id) const
{
    constexpr int32 Order[]={BrownBus,DriveBus,AirBus,FlexBus,WaterBus,MusicBus};
    static_assert(UE_ARRAY_COUNT(Order)==BusCount && MusicSlider-BrownSlider+1==BusCount);
    return Order[Id-BrownSlider];
}

int32 UTerraceMovement::SliderValue(int32 Id) const
{
    return Id==LampSlider?Lamp:Id==MasterSlider?Master:Levels[SliderBus(Id)];
}

void UTerraceMovement::SetSlider(int32 Index,double X)
{
    const float A=Index==LampSlider?LX0:X0,B=Index==LampSlider?LX1:X1;
    const int Value=FMath::RoundToInt(Maximum(Index)*FMath::Clamp((X-A)/(B-A),0.,1.));
    if(ConfirmUntil>0.) {ConfirmUntil=0.;DrawPanel();}
    if(Value==SliderValue(Index) && (Index!=LampSlider || (Effects&2))) return;
    if(Index==LampSlider){Lamp=Value;Effects|=2;ApplyVisuals();}
    else {
        if(Index==MasterSlider) Master=Value;
        else Levels[SliderBus(Index)]=Value;
        ApplyLevels();
    }
    MarkMixDirty();DrawPanel();
}

bool UTerraceMovement::PanelInput(UEnhancedPlayerInput* Input,APlayerController* PC)
{
    auto Down=[Input](UInputAction* A){return A && Input->GetActionValue(A).Get<bool>();};
    const bool Left=Down(MenuLeft),Right=Down(MenuRight);
    const bool Toggle=Left || Right || PC->IsInputKeyDown(EKeys::M);
    const bool Held[]={Down(GrabLeft),Down(GrabRight)||(PanelOpen && DesktopPanel && PC->IsInputKeyDown(EKeys::LeftMouseButton))};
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
    if (BlockUntilUp && !Held[0] && !Held[1] && !Down(LeftPress) && !Down(RightPress) && !Down(MixLeft) && !Down(MixRight)
        && !PC->IsInputKeyDown(EKeys::LeftMouseButton) && !PC->IsInputKeyDown(EKeys::W)
        && !PC->IsInputKeyDown(EKeys::A) && !PC->IsInputKeyDown(EKeys::S) && !PC->IsInputKeyDown(EKeys::D)
        && !PC->IsInputKeyDown(EKeys::C) && !PC->IsInputKeyDown(EKeys::Home)
        && !PC->IsInputKeyDown(EKeys::Q) && !PC->IsInputKeyDown(EKeys::E))
        BlockUntilUp=false;
    if (!PanelOpen || BlockUntilUp) return true;
    auto Key=[PC](FKey K){return PC->WasInputKeyJustPressed(K);};
    if (ConfirmUntil>0. && GetWorld()->GetTimeSeconds()>=ConfirmUntil){ConfirmUntil=0.;DrawPanel();}
    if (Dragging<0 && (Key(EKeys::Up)||Key(EKeys::Down)||Key(EKeys::Tab)))
    {
        const bool Back=Key(EKeys::Up) || (Key(EKeys::Tab) && PC->IsInputKeyDown(EKeys::LeftShift));
        Highlight=(Highlight<0 ? (Back?CountControls-1:0) : (Highlight+CountControls+(Back?-1:1))%CountControls);
        KeyFocus=true;Cursor={-1,-1};DrawPanel();
    }
    if (KeyFocus && (Key(EKeys::Left)||Key(EKeys::Right)))
    {
        const int Dir=Key(EKeys::Right)?1:-1;
        if(IsSlider(Highlight)){
            const float A=Highlight==LampSlider?LX0:X0,B=Highlight==LampSlider?LX1:X1;
            SetSlider(Highlight,A+(B-A)*(SliderValue(Highlight)+5*Dir)/Maximum(Highlight));
        }
        else if(Highlight==TurnControl || Highlight==GlideControl || Highlight==SeatControl) SelectControl(Highlight,Dir);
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
    }
    if(Dragging<0){
        if ((Press[0]&&Tracked[0]) || (Press[1]&&Tracked[1])){
            ActiveHand=Press[0]&&Tracked[0]?0:1;KeyFocus=false;
        }
        else if (Hit(Aim[ActiveHand])<0 && Hit(Aim[1-ActiveHand])>=0) ActiveHand=1-ActiveHand;
    }
    if(KeyFocus) return true;
    const FVector2D P=Aim[ActiveHand];
    if (Dragging>=0){
        if (!Held[ActiveHand] || !Tracked[ActiveHand]){
            Dragging=-1;
            if (PanelDirty) SaveMix();
            DrawPanel();
        }
        else if(P.Y>=0 && P.Y<=H) SetSlider(Dragging,P.X);
    }
    const int I=Dragging>=0?Dragging:Hit(P);
    if (!Cursor.Equals(P,.45) || Highlight!=I) { Cursor=P;Highlight=I;DrawPanel(); }
    if (Press[ActiveHand] && Tracked[ActiveHand] && Dragging<0){
        if (IsSlider(I)) {Dragging=I;SetSlider(Dragging,P.X);DrawPanel();}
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
    auto Test=[this](bool Ok,const TCHAR* Label){
        if(!Ok) ++Failures;
        UE_LOG(LogTemp,Display,TEXT("Panel %s %s"),Ok?TEXT("PASS"):TEXT("FAIL"),Label);
    };
    auto Press=[Input](UInputAction* A){Input->InjectInputForAction(A,FInputActionValue(true));};
    auto Aim=[&](int Hand,int Id,double Fraction){
        auto* Wand=Hand?Pointer.Get():LeftAim.Get();
        const double X=Id==LampSlider?LX0+Fraction*(LX1-LX0):X0+Fraction*(X1-X0);
        const FVector Dest=Panel->GetComponentTransform().TransformPosition({0,W*.5-X,H*.5-RowY(Id)});
        const FVector Start=Camera->GetComponentLocation()+FVector(15,Hand?21:-21,-25);
        Wand->SetWorldLocationAndRotation(Start,(Dest-Start).Rotation());
        Press(Hand?GrabRight.Get():GrabLeft.Get());
    };
    switch(++Step){
        case 5: SimulateTracking=true; Press(MenuLeft); break;
        case 6: Test(PanelOpen,TEXT("left menu")); break;
        case 7: Aim(0,LampSlider,.4);break;
        case 8: Test(Dragging==LampSlider && Lamp==40,TEXT("left hand dimmer")); Aim(0,LampSlider,0.);Aim(1,MasterSlider,1.);break;
        case 9: Test(ActiveHand==0 && Lamp==0 && Master==DefaultMaster,TEXT("first hand retains slider"));Aim(0,LampSlider,1.);break;
        case 10: Test(Lamp==100,TEXT("dimmer maximum"));break;
        case 11: Test(Dragging<0,TEXT("released"));Aim(1,MasterSlider,.35);break;
        case 12: Test(Master==35 && Dragging==MasterSlider,TEXT("right hand master")); SimulateTracking=false;Aim(1,MasterSlider,.9);break;
        case 13: Test(Dragging<0 && Master==35,TEXT("tracking loss cancels drag")); SimulateTracking=true;Aim(1,MasterSlider,.9);break;
        case 14: Test(Dragging<0 && Master==35,TEXT("no resume on held trigger"));Press(MenuRight);break;
        case 15: Test(!PanelOpen,TEXT("right menu closes")); break;
        case 16:
            UE_LOG(LogTemp,Display,TEXT("PANEL COMPLETE failures=%d"),Failures);
            FPlatformMisc::RequestExitWithStatus(false,Failures?1:0);break;
    }
}
#endif

#if !UE_BUILD_SHIPPING
void UTerraceMovement::CabinReview()
{
    ++Step;
    if(Step<10) return;
    auto Check=[this](bool Ok,const TCHAR* What){
        if(!Ok) ++Failures;
        UE_LOG(LogTemp,Display,TEXT("Cabin %s %s"),Ok?TEXT("PASS"):TEXT("FAIL"),What);
    };
    if(FParse::Param(FCommandLine::Get(),TEXT("CabinReview"))){
        const int I=(Step-10)/65;
        const int Frame=(Step-10)%65;
        const TCHAR* Names[]={TEXT("Home"),TEXT("Drift"),TEXT("Controls"),TEXT("Far"),TEXT("Window"),TEXT("Pilot"),TEXT("Near"),TEXT("Gallery"),TEXT("Tea"),TEXT("TeaTop"),TEXT("TeaLow"),TEXT("Lamp"),TEXT("Dark"),TEXT("Restored"),TEXT("Quiet"),TEXT("Pool"),TEXT("Still"),TEXT("PilotOff"),TEXT("Ceiling"),TEXT("UnlitCeiling"),TEXT("Cushions"),TEXT("Glaze"),TEXT("Recesses"),TEXT("Downlights"),TEXT("DuskPanel")};
        if(I>=UE_ARRAY_COUNT(Names)){FPlatformMisc::RequestExitWithStatus(false,0);return;}
        if(Frame==0){
            if(I==0){Choose(0);Lamp=100;ResetMix();Effects=7;ApplyLevels();ApplyVisuals();}
            if(I==2) ShowPanel(true);
            if(I>=3 && I<=7){ShowPanel(false);Choose(I-2);}
            if(I>=8 && I<=10){
                Choose(0);
                const FVector P=I==8?FVector(-42,22,68):I==9?FVector(-10,25,86):FVector(-38,42,54);
                Player->SetActorLocationAndRotation(P-FVector(0,0,130),FRotator::ZeroRotator);
                Camera->SetRelativeRotation((FVector(-4,26,44)-P).Rotation());
            }
            if(I==11 || I==14){
                Choose(0);
                Camera->SetRelativeRotation(FRotator(18,-122,0));
            }
            if(I==12 || I==14){Effects&=~2;ApplyVisuals();}
            if(I==13){Effects|=2;ApplyVisuals();}
            if(I==15 || I==16){
                Effects=I==15?7:6;ApplyVisuals();
                Player->SetActorLocationAndRotation(FVector(231,282,-72),FRotator::ZeroRotator);
                Camera->SetRelativeRotation(FRotator(-15,-97,0));
            }
            if(I==17){Choose(3);Effects=3;ApplyVisuals();}
            if(I>=18 && I<=21){
                Choose(0); Effects=I==19?5:7; ApplyVisuals();
                const FVector Eye=I==20?FVector(-16,67,102):I==21?FVector(-21,10,60):FVector(10,0,135);
                const FVector Target=I==20?FVector(-45,205,63):I==21?FVector(-5,26,44):FVector(140,0,421);
                Player->SetActorLocationAndRotation(Eye-FVector(0,0,130),FRotator::ZeroRotator);
                Camera->SetRelativeRotation((Target-Eye).Rotation());
            }
            if(I>=22){
                Choose(0); Lamp=I==24?35:100; Effects=7; ApplyVisuals();
                const FVector Eye=I==22?FVector(-166,85,160):I==23?FVector(-78,-260,150):FVector(-45,-88,130);
                const FVector Target=I==22?FVector(-115,-100,398):I==23?FVector(-115,-57,398):FVector(140,27,421);
                Player->SetActorLocationAndRotation(Eye-FVector(0,0,130),FRotator::ZeroRotator);
                Camera->SetRelativeRotation((Target-Eye).Rotation());
            }
        }
        if(Frame==61){
            const FString File=FPaths::ProjectSavedDir()/TEXT("Review")/(FString(Names[I])+TEXT(".png"));
            FScreenshotRequest::RequestScreenshot(File,false,false);
            UE_LOG(LogTemp,Display,TEXT("Cabin shot %s"),Names[I]);
        }
        return;
    }
    if(FParse::Param(FCommandLine::Get(),TEXT("CabinReload"))){
        Check(View==0 && Master==65 && Lamp==40 && !(Effects&2) && Levels[0]==0 && Levels[1]==170 &&
              Levels[2]==35 && Levels[3]==200 && Levels[BrownBus]==90 && Levels[FlexBus]==30 && Turn==2 && Glide==0,TEXT("persisted mix and home"));
        SelectControl(DarkControl);
        Check(Lamp==40 && (Effects&2),TEXT("restore saved lighting"));
        Choose(5);SelectControl(Reset);
        Check(View==0 && Seated && Lamp==100 && Master==75 && Effects==7 && GlideRate()==56 && SnapAngle()==30,TEXT("defaults and home"));
        Check(SliderValue(BrownSlider)==80 && SliderValue(DriveSlider)==65 && SliderValue(AirSlider)==60 &&
              SliderValue(FlexSlider)==45 && SliderValue(WaterSlider)==100 && SliderValue(MusicSlider)==100,TEXT("ship defaults"));
    }
    else if(Step==10){
        Check(Pillows.Num()==5 && Layers.Num()==12 && Fixtures.Num()>60 && DisplayLights.Num()==3 && LampFaces.Num()==5 && Gutter,TEXT("runtime inventory"));
        Check(Levels[0]==0 && Levels[1]==170 && Levels[2]==80 && Levels[3]==200 && Master==75 && Lamp==100 && Effects==5,TEXT("legacy mute boost lights and switches"));
        for(int I=0;I<6;++I){
            Choose(I); const auto& V=Terrace::PerchViews[I];
            const FVector2D Home(V.X,V.Y);
            Place(Home+FVector2D(4,0),0.,15.);
            SelectControl(CenterControl);
            Check((Eyes()-Home).Size()<.1 && View==I,TEXT("view and recenter"));
            Walk(FVector2D(0,1),.01f);
            Check(!Seated && Terrace::Free(Anchor,Terrace::Radius,true),TEXT("supported exit"));
        }
        Choose(3);SelectControl(PillowControl);
        Check(View==3 && Effects==5 && Levels[1]==170,TEXT("reset pillows only"));
        SelectControl(TurnControl);SelectControl(GlideControl,-1);
        Check(SnapAngle()==45. && GlideRate()==32.,TEXT("turn and speed"));
        SetSlider(LampSlider,LX0+(LX1-LX0)*.40);
        for(int N=0;N<2;N++){
            SelectControl(DarkControl);
            for(auto& Pair:Fixtures) if(!DisplayLights.Contains(Pair.Key) && Pair.Key->Intensity!=0.f) ++Failures;
            SelectControl(DarkControl);
            for(auto& Pair:Fixtures) if(!DisplayLights.Contains(Pair.Key) && !FMath::IsNearlyEqual(Pair.Key->Intensity,.4f*Pair.Value,.001f)) ++Failures;
        }
        Check((Effects&2) && Lamp==40 && !Failures,TEXT("lamps scale from original"));
        SelectControl(MusicControl);SetSlider(MasterSlider,X0);
        UpdateWeather(0.);
        for(auto& L:Layers) Check(L.Audio->VolumeMultiplier==0.f,TEXT("master mute"));
        SetSlider(MasterSlider,X1);
        for(auto& L:Layers) Check(FMath::IsNearlyEqual(L.Audio->VolumeMultiplier,SourceGain(L)),TEXT("channel restore"));
        int32 Counts[BusCount]={};
        for(const auto& L:Layers) ++Counts[L.Channel];
        Check(Counts[FlexBus]==6 && Counts[AirBus]==2 && Counts[BrownBus]==1 && Counts[DriveBus]==1 &&
              Counts[MusicBus]==1 && Counts[WaterBus]==1,TEXT("ship routing"));
        Check(LastFlex==INDEX_NONE && NextFlex>=33.,TEXT("delayed first creak"));
        SetSlider(FlexSlider,X0);
        UpdateWeather(80.f);
        Check(LastFlex==INDEX_NONE,TEXT("muted hull"));
        SetSlider(FlexSlider,X0+.15*(X1-X0));
        SetSlider(BrownSlider,X0+.45*(X1-X0));
        for(int I=0; I<12; ++I){
            const int Previous=LastFlex;
            const float Now=float(NextFlex)+1.f;
            UpdateWeather(Now);
            Check(LastFlex!=Previous && LastFlex>=0 && Layers[LastFlex].Channel==FlexBus &&
                  NextFlex>=Now+64.f && NextFlex<=Now+221.f,TEXT("spaced, non-repeating hull sounds"));
        }
        NextWeather=0.;
        SelectControl(DisplayControl);
        Check(Effects==11 && !Visuals[2][0]->IsVisible(),TEXT("displays isolated"));
        SelectControl(DisplayControl);SelectControl(MusicControl);SelectControl(DarkControl);
        SetSlider(MasterSlider,X0+.65*(X1-X0));SetSlider(AirSlider,X0+.175*(X1-X0));
        ShowPanel(true);SelectControl(ExitControl);
        Check(ConfirmUntil>0. && PanelOpen,TEXT("exit needs confirmation"));
        ConfirmUntil=GetWorld()->GetTimeSeconds()-.001;
        PanelInput(CastChecked<UEnhancedPlayerInput>(GetWorld()->GetFirstPlayerController()->PlayerInput),GetWorld()->GetFirstPlayerController());
        return;
    }
    else {
        PanelInput(CastChecked<UEnhancedPlayerInput>(GetWorld()->GetFirstPlayerController()->PlayerInput),GetWorld()->GetFirstPlayerController());
        Check(ConfirmUntil==0. && PanelOpen,TEXT("exit timed out"));
        ShowPanel(false);Check(!PanelDirty,TEXT("save on close"));
    }
    UE_LOG(LogTemp,Display,TEXT("CABIN COMPLETE failures=%d"),Failures);
    FPlatformMisc::RequestExitWithStatus(false,Failures?1:0);
}
#endif
