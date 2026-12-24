// CPU height-field bake of the local Shrub 04 atlas. Run with Node 22 and ffmpeg.
import {spawnSync} from 'node:child_process';
import {mkdirSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {join} from 'node:path';
const saved=fileURLToPath(new URL('../Saved/',import.meta.url)), out=join(saved,'Detail');
mkdirSync(out,{recursive:true});
const N=2048, mask=N-1, A=2048, S=3.2, pixels=N*N;
function ff(args,input){
 const p=spawnSync('ffmpeg',['-v','error','-y',...args],{input,maxBuffer:64*1024*1024,windowsHide:true});
 if(p.status!==0)throw Error(p.error||p.stderr.toString());return p.stdout;
}
function read(file,n,fmt){return ff(['-i',join(saved,'SourceReview',file),'-vf','scale='+n+':'+n,'-pix_fmt',fmt,'-f','rawvideo','-']);}
const shrub='polyhaven-shrub-04-4k@1/textures/shrub_04_';
const src=read(shrub+'diff_4k.jpg',A,'rgb24'),alpha=read(shrub+'alpha_4k.png',A,'gray');
const bark=read('polyhaven-tree-bark-03-color-4k@1/tree_bark_03_diff_4k.jpg',N,'rgb24');
const moss=read('polyhaven-mossy-rock-4k@1/textures/mossy_rock_diff_4k.jpg',N,'rgb24');
const rgb=Buffer.alloc(3*pixels),normal=Buffer.alloc(3*pixels),orm=Buffer.alloc(3*pixels);
const z=new Float32Array(pixels),layer=new Int16Array(pixels);
let seed=41705;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const clamp=x=>Math.min(255,Math.max(x,0)), wrap=(x,y)=>(x&mask)+N*(y&mask);
for(let i=0;i<pixels;i++){
 const j=3*i;
 const g=moss[j+1],b=bark[j],m=.42+.22*Math.sin(6*Math.PI*(i%N)/N)+.15*Math.sin(10*Math.PI*(i/N|0)/N);
 rgb[j]=clamp(.39*b+.19*g);rgb[j+1]=clamp(.25*b+(.09+.36*m)*g);rgb[j+2]=clamp(.18*b+.1*g);
 z[i]=b*.008+g*.012;orm[j+1]=151;
}
// Leaf bounds in a 440 square preview. Preserve source proportions and the stem.
const leaves=[[52,40,102,145],[228,28,272,141],[186,173,240,282],[264,166,308,260],[20,313,66,420],[100,278,149,408],[162,304,215,412],[239,297,283,391]];
for(let k=1;k<=3450;k++){
 const [x0,y0,x1,y1]=leaves[Math.floor(rand()*leaves.length)];
 const x=N*rand(),y=N*rand(),th=rand()*Math.PI*2,l=(.044+.095*rand())*N/S;
 const w=l*(x1-x0)/(y1-y0)*(.74+rand()*.55),r=Math.ceil((w+l)/2);
 const c=Math.cos(th),s=Math.sin(th),bend=rand()*.26-.13,tip=rand()*2,arch=rand()*2;
 const tone=rand(),pale=rand(),h0=.5+6*k/3450;
 const dye=tone<.18?[.56,.72,.41]:tone<.55?[.84,.62,.40]:tone<.8?[.97,.71,.32]:[.88,.45,.24];
 for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++){
  const v=(dy*c-dx*s)/l+.5;if(v<0||v>=1)continue;
  const u=(dx*c+dy*s)/w+.5+bend*Math.sin(v*3.14159);if(u<0||u>=1)continue;
  const a=Math.floor((x0+u*(x1-x0))*A/440)+A*Math.floor((y0+v*(y1-y0))*A/440);
  if(alpha[a]<123)continue;
  const i=wrap((x|0)+dx,(y|0)+dy),j=3*i;
  const light=(.44+.57*pale)*(.65*src[3*a]+.35*src[3*a+1]);
  const h=h0+arch*Math.sin(v*Math.PI)*(1-Math.abs(2*u-1))+tip*v+light*.004;
  if(h<=z[i]+.14)continue;
  layer[i]=k;z[i]=h;
  for(let b=0;b<3;b++)rgb[j+b]=clamp(dye[b]*light+.09*src[3*a+b]);
  orm[j+1]=89+tone*38+light*.12;
 }
}
// Wrap every height and occlusion tap, including displaced leaves crossing a tile edge.
for(let y=0;y<N;y++)for(let x=0;x<N;x++){
 const i=wrap(x,y),j=i*3;
 const dx=(z[wrap(x-1,y)]-z[wrap(x+1,y)])*.46,dy=(z[wrap(x,y-1)]-z[wrap(x,y+1)])*.46;
 const k=127/Math.hypot(dx,dy,1);
 normal[j]=128+dx*k;normal[j+1]=128+dy*k;normal[j+2]=128+k;
 let ao=0;
 for(const d of [2,5,10,19]) for(const q of [-d,d]){
  for(const t of [wrap(x+q,y),wrap(x,y+q)])if(layer[i]!==layer[t])ao+=Math.min(1,Math.max(0,(z[t]-z[i])*4/d));
 }
 orm[j]=255-Math.min(150,ao*14);orm[j+2]=layer[i]?255:0;
}
for(const [suffix,data] of [['C',rgb],['N',normal],['ORM',orm]]){
 ff(['-f','rawvideo','-pix_fmt','rgb24','-s',N+'x'+N,'-i','-','-frames:v','1',join(out,'T_Litter_'+suffix+'.png')],data);
}
console.log('Leaf coverage',layer.reduce((n,k)=>n+(k>0),0)/pixels);
