#include "UndercroftControls.h"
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

#include "Kismet/KismetSystemLibrary.h"
namespace
{
constexpr int W=1200,H=960;
enum ERoomRow { ViewRow, RecenterRow, SnapRow, SpeedRow, RainSwitch, RainLevel, WindLevel, RoomLight, NightRow,
                MasterRow, RoofRow, ExteriorRow, RunoffRow, WindRow, CityRow, RailRow, MotorsRow, EquipmentRow,
                PillowRow, DefaultsIndex, ExitRoom, Close, RowCount };
constexpr float LeftTrack=78,RightTrack=636,Track=368;
constexpr double PanelCentimetersPerPixel=.078;
float RowY(int I){
    if(I<MasterRow)return 190+65*I+(I>=RainSwitch?39:0);
    return 190+69*(I-MasterRow);
}
int LevelIndex(int I){
    constexpr int IDs[]={-1,-1,-1,-1,-1,-1,7,4,-1,0,1,2,3,6,8,5,9,10};
    static_assert(UE_ARRAY_COUNT(IDs)==PillowRow);
    return I>=0&&I<PillowRow?IDs[I]:-1;
}
int Hit(FVector2D P){
    if(P.X<0||P.X>W||P.Y<0||P.Y>H)return -1;
    if(P.X>=1050&&P.Y<125)return Close;
    if(P.Y>=795&&P.Y<=875&&P.X>=48&&P.X<1152){
        int Cell=int(P.X-48)/376;
        return P.X-48-Cell*376<352?PillowRow+Cell:-1;
    }
    for(int I=0;I<PillowRow;++I){
        float X=I<MasterRow?48:606;
        if(P.X>=X&&P.X<X+540&&FMath::Abs(P.Y-RowY(I))<=(I<MasterRow?31:34))return I;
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

class SUndercroftPanel final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SUndercroftPanel) {}
        SLATE_ARGUMENT(AUndercroftPawn*, Controller)
    SLATE_END_ARGS()
    void Construct(const FArguments& In) { Owner=In._Controller; }
    FVector2D ComputeDesiredSize(float) const override {return FVector2D(W,H);}
    int32 OnPaint(const FPaintArgs&,const FGeometry& G,const FSlateRect&,FSlateWindowElementList& Out,
        int32 Z,const FWidgetStyle&,bool) const override
    {
        const auto* S=Owner.Get();
        if (!S) return Z;
        auto Hex=[](const TCHAR* C){return FLinearColor::FromSRGBColor(FColor::FromHex(C));};
        const auto Ink=Hex(TEXT("101F23")),Card=Hex(TEXT("1D3436")),Hover=Hex(TEXT("335357"));
        const auto Text=Hex(TEXT("F3F4EE")),Sub=Hex(TEXT("A5BFCC")),Teal=Hex(TEXT("90D4BE")),Gold=Hex(TEXT("FFC48B"));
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
        Box(1,1,W-2,H-2,38,Hex(TEXT("47625B")));
        Box(4,4,W-8,H-8,35,Ink);
        Box(48,35,72,72,21,Card);
        for(int i=0;i<3;++i){float X=76+15*i,Y=52+(i==1?0:9);Line({{X,Y},{X-11,Y+25}},5,Teal);}
        Label(145,32,TEXT("Undercroft"),40,Text,true);
        Label(459,52,TEXT("ROOM SETTINGS"),18,Sub,true);
        Box(1074,33,78,78,39,S->Highlight==Close?Hover:Card);
        Line({{1099,58},{1127,86}},5,Text); Line({{1127,58},{1099,86}},5,Text);
        Label(54,115,TEXT("VIEW & MOVEMENT"),19,Teal,true);
        Label(54,414,TEXT("WEATHER & LIGHT"),19,Teal,true);
        Label(612,115,TEXT("SOUND"),19,Gold,true);
        const TCHAR* Seats[]={TEXT("Daybed"),TEXT("Window"),TEXT("Pillow"),TEXT("Reading nook"),TEXT("Railing")};
        const TCHAR* Speeds[]={TEXT("Slow"),TEXT("Normal"),TEXT("Brisk")};
        const TCHAR* Turns[]={TEXT("15°"),TEXT("30°"),TEXT("45°")};
        const TCHAR* Names[]={TEXT("View"),TEXT("Recenter view"),TEXT("Snap turn"),TEXT("Glide speed"),
            TEXT("Rain"),TEXT("Rain intensity"),TEXT("Wind intensity"),TEXT("Room lighting"),S->LightsOut?TEXT("Lights on"):TEXT("Lights out"),
            TEXT("Master volume"),TEXT("Roof rain"),TEXT("Exterior rain"),TEXT("Eaves & runoff"),TEXT("Wind"),TEXT("City ambience"),TEXT("Train"),TEXT("Passing motors"),TEXT("Workshop hum")};

        const TCHAR* Values[]={Seats[S->Seat],TEXT(""),Turns[S->Turn],Speeds[S->Speed],S->Rain?TEXT("On"):TEXT("Off")};
        for(int I=0;I<PillowRow;++I){
            const float Y=RowY(I),X=I<MasterRow?48:606;
            const auto Accent=I<MasterRow?Teal:Gold;
            const float Half=I<MasterRow?31:34;
            Box(X,Y-Half,540,Half*2,15,S->Highlight==I?Hover:Card);
            const int L=LevelIndex(I);
            if(I==RainLevel||L>=0){
                const float Percent=L<0?S->Rain*.1f:S->Levels[L]*5.f;
                const float Start=X+30,Knob=Start+Track*Percent/(L<0?S->MaxRain*.1f:S->LevelLimit(L)*5.f);
                Label(X+23,Y-31,Names[I],20,Text);
                Box(Start,Y+15,Track,9,4,Hex(TEXT("526A68")));
                if(Knob>Start)Box(Start,Y+15,Knob-Start,9,4,Accent);
                Box(Knob-13,Y+6,26,26,13,S->Drag==I?Accent:Text);
                const FString Value=FString::Printf(TEXT("%d%%"),FMath::RoundToInt(Percent));
                Label(X+425,Y-18,Value,22,Accent,true);
            }else{
                Label(X+23,Y-20,Names[I],23,Text);
                if(I<=RainSwitch)Label(X+268,Y-19,Values[I],20,Accent,true);
                if(I!=NightRow&&I!=RecenterRow)Line({{X+496,Y-9},{X+506,Y},{X+496,Y+9}},4,Sub);
            }
        }
        const TCHAR* Buttons[]={TEXT("Reset pillows"),TEXT("Reset defaults"),S->Confirm?TEXT("Confirm exit"):TEXT("Exit")};
        for(int I=0;I<3;++I){
            const float X=48+376*I;
            Box(X,795,350,80,17,S->Highlight==I+PillowRow?Hover:Card);
            Label(X+(I==2?(S->Confirm?74:142):60),814,Buttons[I],23,I==2?Gold:Text,true);
        }
        Label(53,886,S->Stereo?TEXT("Point and squeeze to select or drag.    Menu closes this panel."):TEXT("Tab or ↑ ↓ to focus     ← → to adjust     Enter to select     M to close"),19,Sub);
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
    TWeakObjectPtr<AUndercroftPawn> Owner;
};

void AUndercroftPawn::Redraw(){
    if(Panel&&Open){
        if(auto Content=Panel->GetSlateWidget())Content->Invalidate(EInvalidateWidgetReason::Paint);
        Panel->RequestRenderUpdate();
    }
}
void AUndercroftPawn::ShowPanel(bool Show){
    ReleasePillows();CancelMotion();
    Open=Show;Confirm=false;Block=true;Drag=-1;Highlight=0;KeyFocus=true;Cursor={-1,-1};
    auto* PC=Cast<APlayerController>(GetController());
    if(!Open){
        if(Dirty)Save();
        if(Panel){Panel->SetVisibility(false);Panel->SetComponentTickEnabled(false);}
        if(PC&&!Stereo){PC->bShowMouseCursor=false;PC->SetInputMode(FInputModeGameOnly());}
        return;
    }
    if(!Panel){
        Panel=NewObject<UWidgetComponent>(this);
        Panel->SetMobility(EComponentMobility::Movable);
        Panel->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Panel->SetCanEverAffectNavigation(false);Panel->SetCastShadow(false);
        Panel->SetDrawSize(FVector2D(W,H));Panel->SetPivot(FVector2D(.5,.5));
        Panel->SetBlendMode(EWidgetBlendMode::Transparent);
        Panel->SetTranslucentSortPriority(100);
        if(auto* Mat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Undercroft/Materials/M_UndercroftPanel")))Panel->SetMaterial(0,Mat);
        Panel->SetWindowFocusable(false);Panel->SetBackgroundColor(FLinearColor::Transparent);
        Panel->SetManuallyRedraw(true);
        Panel->RegisterComponent();
        if(FSlateApplication::IsInitialized()&&FApp::CanEverRender())
            Panel->SetSlateWidget(SNew(SUndercroftPanel).Controller(this));
    }
    FRotator Look=Camera->GetComponentRotation();Look.Roll=0;
    double Scale=PanelCentimetersPerPixel;
    if(Stereo)Look.Pitch=FMath::Clamp(Look.Pitch-3.,-26.,20.);
    else if(PC){
        int32 VX,VY;PC->GetViewportSize(VX,VY);
        Scale=FMath::Min(.121, .187*VY/FMath::Max(1,VX));
        PC->bShowMouseCursor=true;
        PC->SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false).SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock));
    }
    Panel->SetWorldScale3D(FVector(Scale));
    Panel->SetWorldLocationAndRotation(Camera->GetComponentLocation()+Look.Vector()*108.,(-Look.Vector()).Rotation());
    Panel->SetComponentTickEnabled(true);Panel->SetVisibility(true);Redraw();
}
void AUndercroftPawn::Slider(int I,int Value){
    const int N=FMath::Clamp(Value,0,LevelLimit(I));
    if(Levels[I]==N && !(I==4&&LightsOut))return;
    if(I==4)LightsOut=false;
    Levels[I]=N;ApplyLevels();Changed();
}
void AUndercroftPawn::ResetDefaults(){
    ResetPillows();
    Speed=Turn=1;Rain=LastRain=1000;LightsOut=false;
    for(int& V:Levels)V=20;
    ApplyLevels();ApplyRain();
    Choose(0);Changed();ShowPanel(false);
}
void AUndercroftPawn::Activate(int I,int Step){
    if(I!=ExitRoom && Confirm){Confirm=false;Redraw();}
    switch(I){
    case ViewRow: Choose((Seat+Step+ViewCount)%ViewCount);if(Open)ShowPanel(false);return;
    case RecenterRow: Choose(Seat);ShowPanel(false);return;
    case SpeedRow: Speed=(Speed+Step+3)%3;break;
    case SnapRow: Turn=(Turn+Step+3)%3;break;
    case RainSwitch: SetRain(Rain?0:LastRain);return;
    case RainLevel: SetRain(Rain+Step*50);return;
    case NightRow: ToggleLights();return;
    case PillowRow: ResetPillows();Redraw();return;
    case DefaultsIndex: ResetDefaults();return;
    case ExitRoom:
        if(!Confirm){Confirm=true;ConfirmUntil=GetWorld()->GetTimeSeconds()+5;Redraw();return;}
        ShowPanel(false);UKismetSystemLibrary::QuitGame(this,Cast<APlayerController>(GetController()),EQuitPreference::Quit,false);return;
    case Close: ShowPanel(false);return;
    default: return;
    }
    Changed();
}
bool AUndercroftPawn::PanelInput(APlayerController* PC,bool LeftMenu,bool RightMenu,bool LeftHeld,bool RightHeld,bool PadHeld){
    const auto Key=[&](FKey K){return PC->WasInputKeyJustPressed(K);};
    const bool Toggle=LeftMenu||RightMenu||PC->IsInputKeyDown(EKeys::M);
    const bool Change=Toggle&&!MenuHeld;
    MenuHeld=Toggle;
    bool Held[]={LeftHeld,RightHeld||(!Stereo&&PC->IsInputKeyDown(EKeys::LeftMouseButton))};
    const bool Press[]={Held[0]&&!Trigger[0],Held[1]&&!Trigger[1]};
    Trigger[0]=Held[0];Trigger[1]=Held[1];
    if(Change){Hand=LeftMenu?0:1; ShowPanel(!Open);return true;}
    if(Block){
        if(!Toggle&&!Held[0]&&!Held[1]&&!PadHeld)Block=false;
        return true;
    }
    if(!Open)return false;
    if(Drag<0 && (Key(EKeys::Up)||Key(EKeys::Down)||Key(EKeys::Tab))){
        Highlight=Highlight<0?(Key(EKeys::Up)?RowCount-1:0):(Highlight+(Key(EKeys::Up)?RowCount-1:1))%RowCount;KeyFocus=true;Cursor={-1,-1};Drag=-1;Redraw();return true;
    }
    if(Drag<0 && (Key(EKeys::Left)||Key(EKeys::Right)||Key(EKeys::Enter)||Key(EKeys::SpaceBar))){
        const int D=Key(EKeys::Left)?-1:1;
        KeyFocus=true;Cursor={-1,-1};
        const int L=LevelIndex(Highlight);
        if(L>=0){Confirm=false;Slider(L,Levels[L]+D);Redraw();}
        else if((Highlight<=NightRow&&Highlight!=RecenterRow)||Key(EKeys::Enter)||Key(EKeys::SpaceBar))Activate(Highlight,D);
        return true;
    }
    FVector2D Aim[2]={{-1,-1},{-1,-1}};
    bool Tracked[2]={false,false};
    if(Stereo){
        UMotionControllerComponent* Wands[]={LeftAim.Get(),Pointer.Get()};
        for(int I=0;I<2;++I)if((Tracked[I]=Wands[I]->IsTracked()))
            Aim[I]=Project(Panel->GetComponentTransform(),Wands[I]->GetComponentTransform());
    }else{
        FVector Pos,Dir;
        if((Tracked[1]=PC->DeprojectMousePositionToWorld(Pos,Dir)))
            Aim[1]=Project(Panel->GetComponentTransform(),FTransform(Dir.Rotation(),Pos));
    }
    if(Drag<0){
        if(Press[0]||Press[1]){Hand=Press[0]?0:1;KeyFocus=false;}
        else if(Hit(Aim[Hand])<0&&Hit(Aim[1-Hand])>=0)Hand=1-Hand;
    }
    if(KeyFocus && !Stereo){
        float DX=0,DY=0;PC->GetInputMouseDelta(DX,DY);
        if(DX==0 && DY==0)return true;
        KeyFocus=false;
    }
    const FVector2D P=Aim[Hand];
    if(Drag>=0&&(!Held[Hand]||!Tracked[Hand])){Drag=-1;if(Dirty)Save();Redraw();}
    int I=Drag>=0?Drag:Hit(P);
    if(!KeyFocus||I>=0){
        if(!Cursor.Equals(P,.5)||Highlight!=I){Cursor=P;Highlight=I;Redraw();}
    }
    if(Press[Hand]&&Drag<0&&Tracked[Hand]){
        if(I==RainLevel||LevelIndex(I)>=0){Confirm=false;Drag=I;}
        else if(I>=0){Activate(I);return true;}
    }
    if(Drag>=0&&P.Y>=0&&P.Y<H){
        if(Drag==RainLevel)SetRain(FMath::RoundToInt(MaxRain*(P.X-LeftTrack)/Track));
        else Slider(LevelIndex(Drag),FMath::RoundToInt(LevelLimit(LevelIndex(Drag))*(P.X-(Drag<MasterRow?LeftTrack:RightTrack))/Track));
    }
    return true;
}

void AUndercroftPawn::ToggleLights(){
    LightsOut=!LightsOut;
    ApplyLevels();Changed();
}

void AUndercroftPawn::CheckPanel(bool& Ok){
    for(int I=0; I<PillowRow; ++I) Ok &= Hit({I<MasterRow?255.:850.,RowY(I)})==I;
    for(int I=0;I<3;++I) Ok &= Hit({220.+376.*I,835.})==PillowRow+I;
    Ok &= Hit({1110.,72.})==Close;
    Activate(ExitRoom);Ok &= Confirm;
    Activate(PillowRow);Ok &= !Confirm;
    const int Bright=Levels[4];
    Slider(4,8);Activate(NightRow);Ok &= LightsOut && Levels[4]==8;
    Activate(NightRow);Ok &= !LightsOut && Levels[4]==8;
    Slider(4,Bright);
    Slider(7,25);
    int WeatherChannels=0;
    for(auto& Ref:RainMats)if(auto* M=Ref.Get()){
        const FName Name=M->GetMaterial()->GetFName();
        if(Name=="M_PaneRain" || Name=="M_ValleyRain"){
            WeatherChannels |= Name=="M_PaneRain"?1:2;
            Ok &= M->K2_GetScalarParameterValue(TEXT("WindGain"))==1.25f;
        }
    }
    Ok &= WeatherChannels==3;
    Slider(5,6);Slider(2,3);ToggleLights();Save();Load();
    Ok &= Levels[7]==25 && Levels[5]==6 && Levels[2]==3 && LightsOut;
    ToggleLights();Slider(7,20);Slider(5,20);Slider(2,20);
    SetRain(1250);Activate(RainSwitch);Ok &= Rain==0;
    Activate(RainSwitch);Ok &= Rain==1250;
}
