#pragma once
#include "CoreMinimal.h"

// In centimetres relative to the slab. Match build_rain_city_v2 + nocturne_4/5.
// Independent of collision settings on the instanced artwork.
namespace Terrace
{
struct FZone
{
    double X0, X1, Y0, Y1, Top;
    bool BridgeLocal = false;
    bool Contains(FVector2D P, double R) const
    {
        if (BridgeLocal)
        {
            const double X=P.X+62., Y=P.Y+1252.;
            P=FVector2D((X+Y)*0.7071067811865475,(Y-X)*0.7071067811865475);
        }
        return P.X >= X0-R && P.X <= X1+R && P.Y >= Y0-R && P.Y <= Y1+R;
    }
};
struct FView { double X,Y,Yaw,ExitX,ExitY; };
inline constexpr FZone Obstacles[] = {
    {-302,-166,-137,137,63}, // base, arms and back have different heights
    {-299,-252,-119,119,118},
    {-290,-175,-137,-110,93}, {-290,-175,110,137,93},
    {-173,104,-201,-93,65}, {-173,104,93,201,65},
    {-170,102,-201,-154,116}, {-170,102,154,201,116},
    {-173,104,-157,-119,109}, {-173,104,119,157,109},
    {74,104,-199,-93,87}, {74,104,93,199,87},
    {-173,-144,-199,-93,87}, {-173,-144,93,199,87},
    {-90,49,-100,-84,69}, // quilt overhang
    {-108,-36,-58,58,43}, // table, tea tray, books and lamp
    {-98,-58,-55,-20,56}, {-89,-55,18,54,52}, {-53,-41,-49,-37,61},
    {-87,-53,-17,17,70}, // square hearth and glass guard
    {-219,-175,-214,-170,70}, {-219,-175,170,214,70},
    {104,132,-83,-55,47}, {144,166,54,76,38}, {136,158,129,151,36},
    {138,209,-230,-168,162}, {138,209,168,230,162},
    {-299,-237,-232,-165,158}, {-299,-237,165,232,158},
    {-300,-42,-244,-233,320}, {-300,-42,233,244,320},
    {44,54,-244,-235,320}, {44,54,235,244,320}
};
inline constexpr double Radius=17.5;
#include "Cabin.inl"
inline TArrayView<const FZone> Zones(bool Perch)
{
    return Perch ? MakeArrayView(PerchObstacles) : MakeArrayView(Obstacles);
}
inline bool Free(FVector2D P, double R=Radius, bool Perch=false)
{
    // Controller origin stays on the supported floor, with room for a small lean.
    const double XMin=Perch?PerchXMin:-297., XMax=Perch?PerchXMax:214., YMax=Perch?PerchYMax:229.;
    if (!FMath::IsFinite(P.X) || !FMath::IsFinite(P.Y) ||
        P.X < XMin+R || P.X > XMax-R || FMath::Abs(P.Y)>YMax-R) return false;
    for (const FZone& Z: Zones(Perch)) if (Z.Contains(P,R)) return false;
    return true;
}
inline double Floor(FVector2D P, bool Perch=false)
{
    if (Perch) return PerchFloor;
    // Deck top 4, rug top 6.75. Ease over the rug's bound edge.
    const double D=FMath::Min(112.-FMath::Abs(P.X+97.),150.-FMath::Abs(P.Y));
    return 4.+2.75*FMath::SmoothStep(-6.,6.,D);
}
inline constexpr FView Views[] = {
    // The side sofas' center cushions share X=-35. Stay just in front of the
    // loose pillows, perpendicular to each backrest, with the same seated Z.
    {-205,0,0,-136,0}, {-35,-112,90,-9,-58}, {184,0,0,184,0}, {-35,112,-90,-9,58}
};
inline const FView& ViewAt(int32 Index,bool Perch) {return Perch?PerchViews[Index]:Views[Index];}
inline FVector2D Slide(FVector2D From,FVector2D Delta,bool Perch=false)
{
    if (!Free(From,Radius,Perch) || Delta.ContainsNaN()) return From;
    // At most 0.8 cm per substep. Test both axes when meeting a corner.
    const int32 N=FMath::Max(1,FMath::CeilToInt(Delta.Size()/.8));
    const FVector2D D=Delta/N;
    for (int32 I=0; I<N; ++I)
    {
        if (Free(From+D,Radius,Perch)) { From+=D; continue; }
        const FVector2D X(D.X,0),Y(0,D.Y);
        if (Free(From+X,Radius,Perch)) From+=X;
        if (Free(From+Y,Radius,Perch)) From+=Y;
    }
    return From;
}
enum class EPad : uint8 { Idle, Aim, Next, Home, Left, Right, Ignore };
inline EPad Gesture(FVector2D D)
{
    if (D.Size()<.36) return EPad::Next;
    if (D.Y>.45 && D.Y>=FMath::Abs(D.X)) return EPad::Aim;
    if (D.Y<-.45 && -D.Y>=FMath::Abs(D.X)) return EPad::Home;
    if (FMath::Abs(D.X)>.45) return D.X<0 ? EPad::Left : EPad::Right;
    return EPad::Ignore;
}
// Intersect a short ballistic arc with the visible surfaces, including low props.
struct FArc
{
    TArray<FVector,TInlineAllocator<82>> Path;
    bool Valid=false;
    void Trace(FVector Start,FVector Forward,bool Perch=false)
    {
        Path.Reset();Valid=false;
        Path.Add(Start);
        for (int32 I=1; I<=80; ++I)
        {
            const double T=I*.014;
            FVector V=Start+Forward*(460.*T)-FVector(0,0,490.*T*T);
            const FVector2D P(V);
            const bool Outside=Perch ? (FMath::Abs(P.Y)>=PerchYMax || P.X>=PerchXMax || P.X<=PerchXMin) : (FMath::Abs(P.Y)>=230 || P.X>=226 || P.X<=-297);
            bool Hit=(Perch && V.X< -385 && V.Z>215) || Outside || V.Z>(Perch?PerchCeiling:299.);
            for (const FZone& Z: Zones(Perch))
                if (V.Z<=Z.Top && Z.Contains(P,0)) {Hit=true;break;}
            if (!Hit && V.Z<=Floor(P,Perch))
            {
                const FVector Prev=Path.Last();
                const double A=FMath::Clamp((Prev.Z-Floor(P,Perch))/FMath::Max(.01,Prev.Z-V.Z),0.,1.);
                V=FMath::Lerp(Prev,V,A);
                V.Z=Floor(FVector2D(V),Perch);
                Valid=Free(FVector2D(V),Radius,Perch);Hit=true;
            }
            Path.Add(V);
            if (Hit) break;
        }
    }
};
}
