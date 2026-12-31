#pragma once
#include "CoreMinimal.h"

// In centimetres relative to the slab. Match Tools/seat_fit.py.
// Independent of collision settings on the instanced artwork.
namespace Terrace
{
struct FZone
{
    double X0, X1, Y0, Y1, Top;
    bool Contains(FVector2D P, double R) const
    {
        return P.X >= X0-R && P.X <= X1+R && P.Y >= Y0-R && P.Y <= Y1+R;
    }
};
inline constexpr double SeatedFloor=5., SeatTop=SeatedFloor+19.5*2.54;
inline constexpr double SeatHalf=38.*2.54, SeatDepth=24.*2.54;
inline constexpr FZone Obstacles[] = {
    {-265,-166,-137,137,SeatTop}, // preserve the aisle margins at the cushion fronts
    {-265,-230,-97,97,102},
    {-265,-170,-137,-SeatHalf,79}, {-265,-170,SeatHalf,137,79},
    {-168,98,-189,-93,SeatTop}, {-168,98,93,189,SeatTop},
    {-148,78,-189,-155,102}, {-148,78,155,189,102},
    {77,98,-188,-94,78}, {77,98,94,188,78},
    {-168,-147,-188,-94,78}, {-168,-147,94,188,78},
    {-83,13,-159,-84,58}, // quilt overhang
    {-108,-36,-58,58,43}, // table, tea tray, books and lamp
    {-103,-63,-57,-17,57}, {-52,-40,-31,-19,52}, {-89,-55,18,54,52}, {-53,-41,-49,-37,61},
    {-87,-53,-17,17,70}, // square hearth and glass guard
    {-219,-175,-214,-170,70}, {-219,-175,170,214,70},
    {104,132,-83,-55,47}, {144,166,54,76,38}, {136,158,129,151,36},
    {138,209,-230,-168,162}, {138,209,168,230,162},
    {-299,-237,-232,-165,158}, {-299,-237,165,232,158},
    {-300,-42,-244,-233,320}, {-300,-42,233,244,320},
    {44,54,-244,-235,320}, {44,54,235,244,320}
};
inline constexpr double Radius=15.5;
inline bool Free(FVector2D P, double R=Radius)
{
    // The rail cap begins at x=226.5. Reserve extra room to lean forward.
    if (!FMath::IsFinite(P.X) || !FMath::IsFinite(P.Y) ||
        P.X < -297+R || P.X > 214-R || FMath::Abs(P.Y)>229-R) return false;
    for (const FZone& Z: Obstacles) if (Z.Contains(P,R)) return false;
    return true;
}
inline double Floor(FVector2D P)
{
    // Deck top 4, rug top 6.75. Ease over the rug's bound edge.
    const double D=FMath::Min(112.-FMath::Abs(P.X+97.),150.-FMath::Abs(P.Y));
    return 4.+2.75*FMath::SmoothStep(-6.,6.,D);
}
struct FView { double X,Y,Yaw,ExitX,ExitY; };
inline constexpr FView Views[] = {
    // All three seat anchors sit 35 cm behind the front edge. Stay between the
    // loose pillows, perpendicular to each backrest, with the same seated Z.
    {-205,0,0,-136,0}, {-35,-130,90,-9,-58}, {184,0,0,184,0}, {-35,130,-90,-9,58}
};
inline FVector2D Slide(FVector2D From,FVector2D Delta)
{
    if (!Free(From) || Delta.ContainsNaN()) return From;
    // At most 0.8 cm per substep. Test both axes when meeting a corner.
    const int32 N=FMath::Max(1,FMath::CeilToInt(Delta.Size()/.8));
    const FVector2D D=Delta/N;
    for (int32 I=0; I<N; ++I)
    {
        if (Free(From+D)) { From+=D; continue; }
        const FVector2D X(D.X,0),Y(0,D.Y);
        if (Free(From+X)) From+=X;
        if (Free(From+Y)) From+=Y;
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
    void Trace(FVector Start,FVector Forward)
    {
        Path.Reset();Valid=false;
        Path.Add(Start);
        for (int32 I=1; I<=80; ++I)
        {
            const double T=I*.014;
            FVector V=Start+Forward*(460.*T)-FVector(0,0,490.*T*T);
            const FVector2D P(V);
            const bool Outside=FMath::Abs(P.Y)>=230 || P.X>=226 || P.X<=-297;
            bool Hit=Outside || V.Z>299;
            for (const FZone& Z: Obstacles)
                if (V.Z<=Z.Top && Z.Contains(P,0)) {Hit=true;break;}
            if (!Hit && V.Z<=Floor(P))
            {
                const FVector Prev=Path.Last();
                const double A=FMath::Clamp((Prev.Z-Floor(P))/FMath::Max(.01,Prev.Z-V.Z),0.,1.);
                V=FMath::Lerp(Prev,V,A);
                V.Z=Floor(FVector2D(V));
                Valid=Free(FVector2D(V));Hit=true;
            }
            Path.Add(V);
            if (Hit) break;
        }
    }
};
}
