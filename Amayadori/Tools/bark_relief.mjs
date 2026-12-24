// Estimate fissures from the existing CC0 bark scan. The source is albedo only.
import {spawnSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {mkdirSync} from 'node:fs'
const path=f=>fileURLToPath(new URL('../Saved/'+f,import.meta.url))
mkdirSync(path('Tailor'),{recursive:true})
function ff(args,input) {
  const r=spawnSync('ffmpeg',['-v','error','-y',...args],{input,maxBuffer:128*1024*1024})
  if (r.status!==0) throw Error(r.stderr || r.error)
  return r.stdout
}
const size=4096, mask=size-1
const src=ff(['-i',path('SourceReview/polyhaven-tree-bark-03-color-4k@1/tree_bark_03_diff_4k.jpg'),'-vf','scale=4096:4096','-pix_fmt','gray','-f','rawvideo','-'])
const n=Buffer.alloc(size*size*3)
const r=Buffer.alloc(n.length)
for(let y=0;y<size;++y)for(let x=0;x<size;++x){
  const i=x+y*size
  let dx=0,dy=0
  for(const radius of [1,4,13]){
    const weight=radius===1?.010:radius===4?.0055:.0027
    dx+=weight*(src[y*size+((x-radius)&mask)]-src[y*size+((x+radius)&mask)])
    dy+=weight*(src[x+size*((y+radius)&mask)]-src[x+size*((y-radius)&mask)])
  }
  const scale=127/Math.sqrt(1+dx*dx+dy*dy)
  n[3*i]=Math.round(128+dx*scale)
  n[3*i+1]=Math.round(128+dy*scale)
  n[3*i+2]=Math.round(128+scale)
  r[3*i]=Math.min(245,Math.round(216-src[i]*.32))
  r[3*i+1]=Math.min(255,Math.round(78+src[i]*1.33))
  r[3*i+2]=src[i]
}
for(const [name,buf] of [['N',n],['R',r]])ff(['-f','rawvideo','-pix_fmt','rgb24','-s','4096x4096','-i','-','-frames:v','1',path('Tailor/T_Sugi_'+name+'.png')],buf)
