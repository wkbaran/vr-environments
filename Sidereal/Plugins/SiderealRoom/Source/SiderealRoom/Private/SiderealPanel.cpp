#include "SiderealControls.h"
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
constexpr float DimX0=79,DimX1=388;
constexpr float X0=585,X1=1004,Y0=329,Gap=111;
enum EPanelRow : int {
    ViewRow, RecenterRow, SnapRow, SpeedRow, LightingRow, NightRow, SkyRow, TravelRow,
    FirstLevel, PillowRow=FirstLevel+5, DefaultsIndex, ExitRoom, FirstSite, Close=FirstSite+4
};
static_assert(NightRow==ASiderealPawn::NightButton);
constexpr bool IsDimmer(int I){return I==SkyRow || I==LightingRow;}
static_assert(FirstSite==ASiderealPawn::DestinationButton);
constexpr float RowHeight=5*Gap/float(FirstLevel);
constexpr float RoomY(int I){return Y0-Gap*.5f+(I+.5f)*RowHeight;}
constexpr double PanelCentimetersPerPixel=.078;
int Hit(FVector2D P){
    if(P.X<0||P.X>W||P.Y<0||P.Y>H)return -1;
    if(P.X>=1050&&P.Y<137)return Close;
    if(P.Y>=144 && P.Y<=218 && P.X>=232 && P.X<1152)return FirstSite+int((P.X-232)/230);
    if(P.Y>=845&&P.Y<936&&P.X>48&&P.X<=1154)return P.X<414?PillowRow:(P.X<797?DefaultsIndex:ExitRoom);
    if(P.X>47&&P.X<525)
        for(int I=0;I<FirstLevel;++I)if(FMath::Abs(P.Y-RoomY(I))<RowHeight*.5f-4)return I;
    if(P.X>551&&P.X<1155)
        for(int I=0;I<5;++I)if(FMath::Abs(P.Y-Y0-I*Gap)<51)return I+FirstLevel;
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

class SSiderealPanel final : public SLeafWidget
{
public:
    SLATE_BEGIN_ARGS(SSiderealPanel) {}
        SLATE_ARGUMENT(ASiderealPawn*, Controller)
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
        Label(145,32,TEXT("Sidereal"),40,Text,true);
        Label(426,52,S->Stereo?TEXT("POINT AND SQUEEZE TO SELECT"):TEXT("TAB   /   ARROWS   /   ENTER      /      M TO CLOSE"),17,Sub,true);
        Box(1074,33,78,78,39,S->Highlight==Close?Hover:Card);
        Line({{1099,58},{1127,86}},5,Text); Line({{1127,58},{1099,86}},5,Text);
        Box(49,133,1102,2,1,Hex(TEXT("34504C")));
        Label(56,161,TEXT("LOCATION"),21,Gold,true);
        Label(56,229,TEXT("ROOM & VIEW"),20,Teal,true);
        Label(564,229,TEXT("SHIP AUDIO"),20,Gold,true);
        const TCHAR* Names[]={TEXT("View"),TEXT("Recenter view"),TEXT("Snap turn"),TEXT("Glide speed"),nullptr,S->Night?TEXT("Lights on"):TEXT("Lights out"),nullptr,TEXT("Travel")};
        const TCHAR* Seats[]={TEXT("Daybed"),TEXT("Nook"),TEXT("Reclined"),TEXT("Desk"),TEXT("Port")};
        const TCHAR* Speeds[]={TEXT("Slow"),TEXT("Normal"),TEXT("Brisk")};
        const TCHAR* Turns[]={TEXT("15°"),TEXT("30°"),TEXT("45°")};
        const TCHAR* Rates[]={TEXT("Still"),TEXT("Drift"),TEXT("Cruise"),TEXT("Fast")};
        const TCHAR* Values[]={Seats[S->Seat],nullptr,Turns[S->Turn],Speeds[S->Speed],nullptr,nullptr,nullptr,Rates[S->Transit]};
        const TCHAR* Levels[]={TEXT("Master volume"),TEXT("Brown noise"),TEXT("Drive thrum"),TEXT("Airflow / whoosh"),TEXT("Hull creaks")};
        for(int I=0;I<FirstLevel;++I){
            const float Y=RoomY(I),Height=RowHeight-10;
            Box(48,Y-Height*.5f,476,Height,17,S->Highlight==I?Hover:Card);
            if(IsDimmer(I)){
                const int Value=I==SkyRow?S->Sky:S->Cabin;
                Label(74,Y-31,I==SkyRow?TEXT("Sky brightness"):TEXT("Room lighting"),21,Text);
                const float Knob=DimX0+(DimX1-DimX0)*Value/1000.f;
                Box(DimX0,Y+9,DimX1-DimX0,11,5,Hex(TEXT("49665F")));
                if(Knob>DimX0)Box(DimX0,Y+9,Knob-DimX0,11,5,Teal);
                Box(Knob-13,Y+1,26,26,13,S->Drag==I?Gold:Text);
                Label(410,Y-11,FString::Printf(TEXT("%d%%"),(Value+5)/10),23,Teal,true);
            }else{
                Label(74,Y-19,Names[I],22,Text);
                if(Values[I])Label(290,Y-19,Values[I],21,Teal,true);
                Line({{480,Y-10},{490,Y},{480,Y+10}},4,Sub);
            }
        }
        for(int I=0;I<5;++I){
            const float Y=Y0+I*Gap;
            if(S->Highlight==FirstLevel+I)Box(551,Y-46,605,96,16,Hover);
            Label(575,Y-40,Levels[I],23,Text);
            float P=X0+(X1-X0)*S->Levels[I]/(20.f);
            Box(X0,Y+17,X1-X0,11,5,Hex(TEXT("49665F")));
            if(P>X0)Box(X0,Y+17,P-X0,11,5,Gold);
            Box(P-16,Y+6,32,32,16,S->Drag==I+FirstLevel?Teal:Text);
            Label(1040,Y-11,FString::Printf(TEXT("%d%%"),S->Levels[I]*5),23,Gold,true);
        }
        const TCHAR* Buttons[]={TEXT("Reset pillows"),TEXT("Reset defaults"),S->Confirm?TEXT("Confirm exit"):TEXT("Exit")};
        for(int I=0;I<3;++I){
            const float X=48+376*I;
            Box(X,849,350,82,17,S->Highlight==I+PillowRow?Hover:Card);
            Label(X+(I==2?(S->Confirm?74:142):60),866,Buttons[I],24,I==2?Gold:Text,true);
        }
        const TCHAR* Sites[]={TEXT("Cygnus"),TEXT("Emberfall"),TEXT("Lacuna"),TEXT("Vesper")};
        for(int I=0;I<4;++I){
            const float X=232+230*I;
            const bool Selected=S->Destination==I;
            Box(X,146,220,70,16,Selected?Gold:(S->Highlight==FirstSite+I?Hover:Card));
            Label(X+22,161,Sites[I],22,Selected?Ink:Text,true);
            if(S->Highlight==FirstSite+I)Box(X+22,204,176,4,2,Selected?Ink:Teal);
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
    TWeakObjectPtr<ASiderealPawn> Owner;
};

bool ASiderealPawn::ReviewControls(){
    bool Ok=true;
    for(int I=0;I<FirstLevel;++I)Ok&=Hit({210,RoomY(I)})==I;
    for(int I=0;I<5;++I)Ok&=Hit({650,Y0+Gap*I})==FirstLevel+I;
    for(int I=0;I<3;++I)Ok&=Hit({220.+376*I,890.})==PillowRow+I;
    for(int I=0;I<4;++I)Ok&=Hit({342.+230*I,181.})==FirstSite+I;
    Ok&=Hit({1110.,75.})==Close;
    Choose(Port);ShowPanel(true);
    Activate(FirstSite+2);
    Activate(NightRow);
    Activate(SkyRow,-1);
    Ok&=Night&&Sky==750;
    Activate(LightingRow,-1);
    Ok&=!Night&&Cabin==750;
    Activate(TravelRow);
    Slider(0,8);
    Activate(PillowRow);
    Ok&=!Open&&Seat==Port&&Destination==2&&Cabin==750&&Sky==750&&Transit==3&&Levels[0]==8;
    Ok&=AllowGlide(true,true)&&!AllowGlide(true,false)&&!AllowGlide(true,true);
    Ok&=!AllowGlide(false,true)&&AllowGlide(true,true);
    ShowPanel(true);Activate(DefaultsIndex);
    Ok&=Destination==0;
    return Ok&&Seat==0&&Cabin==800&&Sky==800&&Transit==2&&Levels[0]==Defaults[0];
}
void ASiderealPawn::Redraw(){
    if(Panel&&Open){
        if(auto Content=Panel->GetSlateWidget())Content->Invalidate(EInvalidateWidgetReason::Paint);
        Panel->RequestRenderUpdate();
    }
}
void ASiderealPawn::ShowPanel(bool Show){
    CancelMotion();
    Open=Show;Confirm=false;Block=true;Drag=-1;Highlight=FirstSite+Destination;KeyFocus=true;Cursor={-1,-1};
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
        if(auto* Mat=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Sidereal/Materials/M_SiderealPanel")))Panel->SetMaterial(0,Mat);
        Panel->SetWindowFocusable(false);Panel->SetBackgroundColor(FLinearColor::Transparent);
        Panel->SetManuallyRedraw(true);
        Panel->RegisterComponent();
        if(FSlateApplication::IsInitialized()&&FApp::CanEverRender())
            Panel->SetSlateWidget(SNew(SSiderealPanel).Controller(this));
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
void ASiderealPawn::Slider(int I,int Value){
    const int N=FMath::Clamp(Value,0,20);
    if(Levels[I]==N)return;
    Levels[I]=N;ApplyLevels();Changed();
}
void ASiderealPawn::Activate(int I,int Step){
    if(I!=ExitRoom)Confirm=false;
    if(I>=FirstSite&&I<Close)ensure(Hit(FVector2D(342+230*(I-FirstSite),181))==I);
    switch(I){
    case LightingRow: case SkyRow: Dimmer(I==SkyRow,(I==SkyRow?Sky:Cabin)+50*Step);return;
    case FirstSite:case FirstSite+1:case FirstSite+2:case FirstSite+3:
        Destination=I-FirstSite;break;
    case TravelRow: Transit=(Transit+Step+4)%4;break;
    case NightRow: Night=!Night;break;
    case ViewRow: Choose((Seat+Step+ViewCount)%ViewCount);if(Open)ShowPanel(false);return;
    case SnapRow: Turn=(Turn+Step+3)%3;break;
    case SpeedRow: Speed=(Speed+Step+3)%3;break;
    case PillowRow: ResetPillows();ShowPanel(false);return;
    case RecenterRow: Choose(Seat);ShowPanel(false);return;
    case DefaultsIndex:{
        ResetPillows();
        Speed=1;
        Turn=1;Transit=2;Destination=0;Sky=Cabin=800;Night=false;
        for(int J=0;J<5;J++)Levels[J]=Defaults[J];
        ApplyLevels();
        Choose(0);Changed();ShowPanel(false);return;
    }
    case ExitRoom:
        if(!Confirm){Confirm=true;ConfirmUntil=GetWorld()->GetTimeSeconds()+5;Redraw();return;}
        ShowPanel(false);UKismetSystemLibrary::QuitGame(this,Cast<APlayerController>(GetController()),EQuitPreference::Quit,false);return;
    case Close: ShowPanel(false);return;
    default: return;
    }
    Changed();
}
bool ASiderealPawn::PanelInput(APlayerController* PC,bool LeftMenu,bool RightMenu,bool LeftHeld,bool RightHeld,bool PadHeld){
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
    if(Key(EKeys::Up)||Key(EKeys::Down)||Key(EKeys::Tab)){
        constexpr int Order[]={FirstSite,FirstSite+1,FirstSite+2,FirstSite+3,
            ViewRow,RecenterRow,SnapRow,SpeedRow,LightingRow,NightRow,SkyRow,TravelRow,
            FirstLevel,FirstLevel+1,FirstLevel+2,FirstLevel+3,FirstLevel+4,PillowRow,DefaultsIndex,ExitRoom,Close};
        static_assert(UE_ARRAY_COUNT(Order)==Close+1);
        int Index=0;
        for(int J=0;J<=Close;++J)if(Order[J]==Highlight)Index=J;
        Highlight=Order[(Index+(Key(EKeys::Up)?Close:1))%(Close+1)];KeyFocus=true;Cursor={-1,-1};Drag=-1;Redraw();return true;
    }
    if(Key(EKeys::Left)||Key(EKeys::Right)||Key(EKeys::Enter)||Key(EKeys::SpaceBar)){
        const int D=Key(EKeys::Left)?-1:1;
        KeyFocus=true;Cursor={-1,-1};
        if(Highlight>=FirstSite&&Highlight<Close){
            if(Key(EKeys::Left)||Key(EKeys::Right))Highlight=FirstSite+(Highlight-FirstSite+D+4)%4;
            Activate(Highlight);
        }
        else if(Highlight>=FirstLevel&&Highlight<PillowRow)Slider(Highlight-FirstLevel,Levels[Highlight-FirstLevel]+D);
        else if((Highlight>=0&&Highlight<FirstLevel&&Highlight!=RecenterRow)||Key(EKeys::Enter)||Key(EKeys::SpaceBar))Activate(Highlight,D);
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
    if(KeyFocus && !Stereo)return true;
    const FVector2D P=Aim[Hand];
    if(Drag>=0&&(!Held[Hand]||!Tracked[Hand])){Drag=-1;if(Dirty)Save();Redraw();}
    int I=Drag>=0?Drag:Hit(P);
    if(!KeyFocus||I>=0){
        if(!Cursor.Equals(P,.5)||Highlight!=I){Cursor=P;Highlight=I;Redraw();}
    }
    if(Press[Hand]&&Drag<0){
        if(IsDimmer(I)||(I>=FirstLevel&&I<PillowRow)){Confirm=false;Drag=I;}
        else if(I>=0){Activate(I);return true;}
    }
    if(Drag>=0&&Tracked[Hand]&&P.Y>=0&&P.Y<H){
        if(IsDimmer(Drag))Dimmer(Drag==SkyRow,FMath::RoundToInt(1000.*(P.X-DimX0)/(DimX1-DimX0)));
        else Slider(Drag-FirstLevel,FMath::RoundToInt((20.)*(P.X-X0)/(X1-X0)));
    }
    return true;
}
