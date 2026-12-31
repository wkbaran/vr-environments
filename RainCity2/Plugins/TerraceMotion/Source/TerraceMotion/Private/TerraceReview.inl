// Opt-in desktop QA only. One frame sequence with fixed world-space viewing positions.
#if !UE_BUILD_SHIPPING
#include "UnrealClient.h"
#include "Misc/FileHelper.h"
#include "HAL/FileManager.h"
namespace
{
void ReviewTerrace(UCameraComponent* Camera,TFunction<void(int)> SetReview)
{
    struct FShot {const TCHAR* Name; double X,Y,Z,Pitch,Yaw;};
    static const FShot Shots[]={
        {TEXT("sofa"),-205,0,135,-7,0},
        {TEXT("bridge"),184,0,135,-30,12},
        {TEXT("west"),184,0,135,-32,-30},
        {TEXT("east"),184,0,135,-17,40},
        {TEXT("side"),-35,-130,135,-18,72},
        {TEXT("hearth"),-117,-50,103,-32,45},
        {TEXT("home"),-205,0,135,0,0},
        {TEXT("taxi"),-205,0,135,-4,0},
        {TEXT("skyLeft"),184,0,135,6,-73},
        {TEXT("skyRight"),184,0,135,6,73},
        {TEXT("streets"),211,0,173,-40,5},
        {TEXT("fabric"),-37,20,104,-17,88},
        {TEXT("f1"),-117,-50,103,-32,45},
        {TEXT("f2"),-117,-50,103,-32,45},
        {TEXT("f3"),-117,-50,103,-32,45},
        {TEXT("perch"),196,0,164,-14,180},
        {TEXT("centerSeat"),-30,0,131,-19,180},
        {TEXT("quilt"),-35,33,119,-19,-90},
        {TEXT("tableFit"),-205,0,135,-38,0},
        {TEXT("tea"),-127,-63,89,-34,32},
        {TEXT("front"),-138,0,73,-12,0},
        {TEXT("wet"),160,0,140,-9,-18},
        {TEXT("half"),160,0,140,-9,-18},
        {TEXT("dry"),160,0,140,-9,-18},
        {TEXT("off"),-117,-50,103,-32,45},
        {TEXT("settings"),-205,0,135,-7,0},
        {TEXT("night"),-205,0,135,-38,0},
        {TEXT("pour"),-110,-42,103,-60,8}
    };
    static int Index=0, Frames=0;
    static double Begin=0.;
    static FString Dir;
    if (Dir.IsEmpty()){
        FApp::SetFixedDeltaTime(1./30.);
        FApp::SetUseFixedTimeStep(true);
        FString Name; FParse::Value(FCommandLine::Get(),TEXT("ReviewName="),Name);
        Dir=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("Review")/FPaths::MakeValidFileName(Name));
        IFileManager::Get().MakeDirectory(*Dir,true);
    }
    if (FScreenshotRequest::IsScreenshotRequested()) return;
    if (FParse::Param(FCommandLine::Get(),TEXT("TeaCheck"))){
        static const FShot Detail[]={
            {TEXT("seat"),-205,0,135,-34.8,-18}, {TEXT("reach"),-133,-27,85,-39,-13},
            {TEXT("lean"),-125,-6,82,-34.6,-43}, {TEXT("low"),-124,-40,66,-25,6},
            {TEXT("over"),-99,-37,92,-79,0}, {TEXT("across"),-72,-91,92,-36,109},
            {TEXT("left"),-130,-40,88,-44.5,4.4}, {TEXT("right"),-130,-33.6,88,-44.5,-5},
            {TEXT("high"),-107,-36,111,-75,0},{TEXT("tray"),-135,-30,92,-38,-7},
            {TEXT("nightTea"),-133,-27,85,-39,-13}, {TEXT("coldTea"),-133,-27,85,-39,-13}
        };
        if(Index>=UE_ARRAY_COUNT(Detail)){
            FFileHelper::SaveStringToFile(TEXT("complete"),*(Dir/TEXT("done.txt")));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const FShot& V=Detail[Index];
        Camera->bUsePawnControlRotation=false;
        Camera->SetFieldOfView(Index==0?21.f:Index==3?49.f:Index==9?66.f:36.f);
        Camera->SetWorldLocationAndRotation(FVector(20000.+V.X,V.Y,-15000.+V.Z),FRotator(V.Pitch,V.Yaw,0));
        if(!Frames && Index>=10) SetReview(Index==10?26:24);
        if(++Frames<(Index==0?108:24))return;
        FScreenshotRequest::RequestScreenshot(Dir/(FString(V.Name)+TEXT(".png")),false,false);
        ++Index;Frames=0;return;
    }
    if (FParse::Param(FCommandLine::Get(),TEXT("TrimCheck"))){
        static const FShot Detail[]={
            {TEXT("towers"),-205,0,135,11.7,-29.8}, {TEXT("banister"),184,0,165,12,-31.5},
            {TEXT("westPillow"),40,-54,94,-12,-90}, {TEXT("eastPillow"),-104,54,94,-12,90},
            {TEXT("low"),-5,-65,68,3,-62}, {TEXT("sofa"),-205,0,135,0,0},
            {TEXT("eastSeat"),-34,18,124,-18,115}, {TEXT("westSeat"),-34,-18,124,-18,-62}
        };
        if(Index>=UE_ARRAY_COUNT(Detail)){
            FFileHelper::SaveStringToFile(TEXT("complete"),*(Dir/TEXT("done.txt")));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const FShot& V=Detail[Index];
        Camera->bUsePawnControlRotation=false;
        Camera->SetFieldOfView(Index<2?18.f:Index<5?57.f:90.f);
        Camera->SetWorldLocationAndRotation(FVector(20000.+V.X,V.Y,-15000.+V.Z),FRotator(V.Pitch,V.Yaw,0));
        if(++Frames<(Index==0?105:24))return;
        FScreenshotRequest::RequestScreenshot(Dir/(FString(V.Name)+TEXT(".png")),false,false);
        ++Index;Frames=0;return;
    }
    if (FParse::Param(FCommandLine::Get(),TEXT("EaveCheck"))){
        static const FShot Edges[]={
            {TEXT("seat"),-205,0,135,0,0}, {TEXT("seatUp"),-205,0,135,19,0},
            {TEXT("rail"),184,0,135,0,0}, {TEXT("railUp"),184,0,135,42,0},
            {TEXT("left"),184,0,135,-4,-90}, {TEXT("right"),184,0,135,-4,90},
            {TEXT("runoff"),184,0,135,-41,6}, {TEXT("along"),184,-139,167,4,62},
            {TEXT("drain"),215,0,160,-56,4}, {TEXT("standing"),184,0,173,24,0},
            {TEXT("lean"),214,60,155,0,45}, {TEXT("canopy"),-47,0,150,28,-44},
            {TEXT("outside"),490,-430,206,4,145}, {TEXT("corner"),-85,0,135,1,63}
        };
        if(FParse::Param(FCommandLine::Get(),TEXT("RainMotion"))){
            // Sixteen seconds from the seat and banister, including both ends and the water.
            const int Frame=Frames++-90;
            if(Frame>=480){
                FFileHelper::SaveStringToFile(TEXT("complete"),*(Dir/TEXT("done.txt")));
                FPlatformMisc::RequestExit(false);
                return;
            }
            const FShot& V=Edges[Frame<120?0:Frame<210?4:Frame<300?5:Frame<390?3:8];
            Camera->bUsePawnControlRotation=false;
            Camera->SetFieldOfView(90);
            Camera->SetWorldLocationAndRotation(FVector(20000.+V.X,V.Y,-15000.+V.Z),FRotator(V.Pitch,V.Yaw,0));
            if(Frame>=0)FScreenshotRequest::RequestScreenshot(Dir/FString::Printf(TEXT("rain%03d.png"),Frame),false,false);
            return;
        }
        if(Index>=UE_ARRAY_COUNT(Edges)){
            FFileHelper::SaveStringToFile(TEXT("complete"),*(Dir/TEXT("done.txt")));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const FShot& V=Edges[Index];
        Camera->bUsePawnControlRotation=false;
        Camera->SetFieldOfView(90);
        Camera->SetWorldLocationAndRotation(FVector(20000.+V.X,V.Y,-15000.+V.Z),FRotator(V.Pitch,V.Yaw,0));
        if(++Frames<(Index==0?105:18))return;
        FScreenshotRequest::RequestScreenshot(Dir/(FString(V.Name)+TEXT(".png")),false,false);
        ++Index;Frames=0;return;
    }
    if (FParse::Param(FCommandLine::Get(),TEXT("RainMotion"))){
        // A repeatable eight-second review. Only the offscreen RainCityReview path enters here.
        const int Frame=Frames++ - 90;
        const FShot& View=Shots[Frame<120?6:(Frame<180?3:1)];
        Camera->bUsePawnControlRotation=false;
        Camera->SetFieldOfView(90);
        Camera->SetWorldLocationAndRotation(FVector(20000.+View.X,View.Y,-15000.+View.Z),FRotator(View.Pitch,View.Yaw,0));
        if(Frame<0)return;
        if(Frame>=240){
            FFileHelper::SaveStringToFile(TEXT("complete"),*(Dir/TEXT("done.txt")));
            FPlatformMisc::RequestExit(false);
            return;
        }
        FScreenshotRequest::RequestScreenshot(Dir/FString::Printf(TEXT("rain%03d.png"),Frame),false,false);
        return;
    }
    if(Index>=UE_ARRAY_COUNT(Shots)){
        FFileHelper::SaveStringToFile(TEXT("complete"),*(Dir/TEXT("done.txt")));
        FPlatformMisc::RequestExit(false);
        return;
    }
    const FShot& S=Shots[Index];
    Camera->bUsePawnControlRotation=false;
    Camera->SetFieldOfView(90);
    Camera->SetWorldLocationAndRotation(FVector(20000.+S.X,S.Y,-15000.+S.Z),FRotator(S.Pitch,S.Yaw,0));
    if(!Frames && Index>=21) SetReview(Index);
    if(++Frames==(Index>12?1:20)) Begin=FPlatformTime::Seconds();
    if(Frames < (Index==0?105:(Index>=21?27:Index>12?3:39))) return;
    const double T=Camera->GetWorld()->GetTimeSeconds();
    if(Index==7 && Frames<93) return;
    UE_LOG(LogTerrace,Display,TEXT("R2SHOT %s world %.3f avg_ms %.2f frames %d"),S.Name,T,1000.*(FPlatformTime::Seconds()-Begin)/(Frames-(Index>12?1:20)),Frames-(Index>12?1:20));
    FScreenshotRequest::RequestScreenshot(Dir/(FString(S.Name)+TEXT(".png")),false,false);
    ++Index; Frames=0;
}
}
#endif
