// Offline visibility bake. Run in Saved/CapeBake after exporting triangles from Blender.
// Coordinates are in UE axes, metres from the deck. Only opaque, stationary faces write depth.
#include <cstdio>
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdint>
using namespace std;
struct Point {float x,y,z;};
struct Face {Point a,b,c; float mode;}; // 0 occluder only, 1 static, 2 moving
static_assert(sizeof(Face)==40);
constexpr int W=2400,H=2000;
constexpr float focal=1000;
vector<float> depth(W*H);
struct Projection {
 float u,v,inv;
 Projection(Point p,Point eye) {
  inv=1.f/(p.x-eye.x);u=1200+focal*(p.y-eye.y)*inv;v=650+focal*(p.z-eye.z)*inv;
 }
};
void raster(const Face &f,Point eye) {
 if(f.mode>1 || min({f.a.x,f.b.x,f.c.x})<14)return;
 Projection a(f.a,eye),b(f.b,eye),c(f.c,eye);
 int l=max(0,(int)ceil(min({a.u,b.u,c.u}))), r=min(W-1,(int)floor(max({a.u,b.u,c.u})));
 int t=max(0,(int)ceil(min({a.v,b.v,c.v}))), d=min(H-1,(int)floor(max({a.v,b.v,c.v})));
 if(r<l || d<t)return;
 float x=b.u-a.u,y=b.v-a.v,s=c.u-a.u,q=c.v-a.v;
 float det=x*q-y*s;
 if(abs(det)<1.e-5f)return;
 float farthest=max({f.a.x,f.b.x,f.c.x});
 for(int j=t;j<=d;j++)for(int i=l;i<=r;i++){
  float u=((i-a.u)*q-(j-a.v)*s)/det;
  float v=((j-a.v)*x-(i-a.u)*y)/det;
  if(u>=0 && v>=0 && u+v<=1)depth[j*W+i]=min(depth[j*W+i],farthest);
 }
}
bool keep(const Face &f,Point eye) {
 float nearX=min({f.a.x,f.b.x,f.c.x});
 if(nearX<19 || f.mode==0)return true;
 Projection a(f.a,eye),b(f.b,eye),c(f.c,eye);
 // Enlarge the projected rectangle for wind, stereo separation and grazing edges.
 float motion=f.mode==2?.58f:.07f;
 float margin=2.f+focal*motion/(nearX-eye.x);
 int l=(int)floor(min({a.u,b.u,c.u})-margin), r=(int)ceil(max({a.u,b.u,c.u})+margin);
 int t=(int)floor(min({a.v,b.v,c.v})-margin), d=(int)ceil(max({a.v,b.v,c.v})+margin);
 if(l<0 || r>=W || t<0 || d>=H)return true;
 for(int j=t;j<=d;j++)for(int i=l;i<=r;i++)
  if(depth[j*W+i]>=nearX-motion-.12f)return true;
 return false;
}
int main(){
 FILE *src=fopen("faces.bin","rb");
 if(!src)return 1;
 fseek(src,0,SEEK_END);long bytes=ftell(src);rewind(src);
 if(bytes<=0 || bytes%sizeof(Face))return 2;
 vector<Face> faces(bytes/sizeof(Face));
 if(fread(faces.data(),sizeof(Face),faces.size(),src)!=faces.size())return 3;
 fclose(src);
 vector<uint8_t> visible(faces.size(),0);
 auto test=[&](Point eye){
  fill(depth.begin(),depth.end(),1.e6f);
  for(auto &f:faces)raster(f,eye);
  for(size_t i=0;i<faces.size();i++)if(!visible[i])visible[i]=keep(faces[i],eye);
 };
 for(Point e: {Point{-1.83f,.11f,1.35f},Point{.06f,-1.86f,1.35f},Point{1.88f,.38f,1.75f},Point{-.57f,1.86f,1.35f}})test(e);
 for(float x:{-3.6f,-.4f,2.8f})for(float y:{-2.9f,-1.45f,0.f,1.45f,2.9f})for(float z:{.45f,1.4f,2.4f})test({x,y,z});
 FILE *dst=fopen("visible.bin","wb");
 if(!dst || fwrite(visible.data(),1,visible.size(),dst)!=visible.size())return 4;
 return fclose(dst);
}
