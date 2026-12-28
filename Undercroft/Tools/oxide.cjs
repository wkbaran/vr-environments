// Tileable linear material data, no color information. R = scale breakup,
// G = directional wash and rivulets, B = fine inclusions and pitting.
const fs=require('node:fs'), path=require('node:path');
const n=2048, data=Buffer.alloc(18+3*n*n);
data[2]=2; data.writeUInt16LE(n,12); data.writeUInt16LE(n,14); data[16]=24; data[17]=32;
const rand=new Float32Array(1024*1024);
let seed=41361;
for(let i=0;i<rand.length;i++){seed=(Math.imul(seed,1664525)+1013904223)>>>0;rand[i]=seed/2147483648-1;}
function noise(u,v,w,h=w){
 let x=u*w, y=v*h, i=Math.floor(x), j=Math.floor(y);
 x-=i;y-=j;x=x*x*(3-2*x);y=y*y*(3-2*y);
 let a=(i&(w-1)),b=((i+1)&(w-1)),c=(j&(h-1))*1024,d=((j+1)&(h-1))*1024;
 return (rand[a+c]*(1-x)+rand[b+c]*x)*(1-y)+(rand[a+d]*(1-x)+rand[b+d]*x)*y;
}
function pack(x){return Math.round(255*Math.min(1,Math.max(0,x)));}
for(let y=0,i=18;y<n;y++){
 for(let x=0;x<n;x++){
  let u=x/n,v=y/n;
  let a=u+.046*noise(u,v,4)+.011*noise(u,v,16)+.0037*noise(u,v,64);
  let b=v+.054*noise(v,u,8)+.008*noise(v,u,32)+.0021*noise(u,v,128);
  let fine=noise(u,v,1024), pits=noise(b,a,256)*.52+noise(u,v,512)*.35+fine*.64;
  let ox=noise(a,b,8)*.48+noise(a,b,16)*.35+noise(a,b,32)*.23+noise(a,b,64)*.18+
    noise(a,b,128)*.14+noise(a,b,256)*.12+pits*.14;
  let run=u+.0028*noise(u,v,16,8)+.0009*noise(u,v,128,32)+.00033*noise(u,v,256,128);
  let drip=noise(run,v,32,4)*.25+noise(run,v,128,4)*.36+noise(run,v,512,8)*.46+
    noise(run,v,1024,16)*.23+noise(a,b,32,8)*.24+pits*.08;
  data[i++]=pack(.5+.45*pits);
  data[i++]=pack(.5+.53*drip);
  data[i++]=pack(.5+.59*ox);
 }
}
fs.writeFileSync(path.join(__dirname,'../Art/Letterpress/T_OxideField.tga'),data);
