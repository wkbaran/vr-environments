"""Bake only the corner values of HighSky.usf. The shader still animates all wind layers.
UE reads this as linear G16, without mips. Origin (0,0) is texel (1024,1024).
"""
from pathlib import Path
from struct import pack
import zlib

def corner(x,y):
 a=(x*1597334677+y*3812015801+88139)&0xffffffff
 a=((a^(a>>16))*2246822519)&0xffffffff
 a=((a^(a>>13))*3266489917)&0xffffffff
 return (a^(a>>16))>>8

def chunk(kind,data):
 return pack('>I',len(data))+kind+data+pack('>I',zlib.crc32(kind+data))

def save_g16(name,rows,side=2048):
 raw=b''.join(b'\0'+row for row in rows)
 assert len(raw)==side*(side*2+1)
 dst=Path(__file__).resolve().parents[1]/'Art'/name
 dst.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',pack('>2I5B',side,side,16,0,0,0,0))
                +chunk(b'IDAT',zlib.compress(raw,1))+chunk(b'IEND',b''))
 print(dst,dst.stat().st_size)

if __name__=='__main__':
 side=2048
 grid=range(-side//2,side//2)
 def row(y):
  return pack('>2048H',*((corner(x,y)*65535+8388608)>>24 for x in grid))
 save_g16('T_CloudCorners.png',(row(y) for y in grid))
