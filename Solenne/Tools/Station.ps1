# Original instrument artwork for the room, coordinates in pixels. No external images.
$ErrorActionPreference="Stop"
Add-Type -AssemblyName System.Drawing
$bitmap=[Drawing.Bitmap]::new(2048,1024)
$canvas=[Drawing.Graphics]::FromImage($bitmap)
$canvas.TextRenderingHint='AntiAliasGridFit'
$canvas.SmoothingMode='AntiAlias'
function InkColor($rgb){[Drawing.ColorTranslator]::FromHtml('#'+$rgb)}
function FillBox($x,$y,$w,$h,$c){$b=[Drawing.SolidBrush]::new((InkColor $c));$canvas.FillRectangle($b,$x,$y,$w,$h);$b.Dispose()}
function StrokeLine($x,$y,$x2,$y2,$c,$w=2){$p=[Drawing.Pen]::new((InkColor $c),$w);$canvas.DrawLine($p,[single]$x,[single]$y,[single]$x2,[single]$y2);$p.Dispose()}
function StrokeRing($x,$y,$r,$c,$w=2){$p=[Drawing.Pen]::new((InkColor $c),$w);$canvas.DrawEllipse($p,($x-$r),($y-$r),(2*$r),(2*$r));$p.Dispose()}
function GlyphRun($x,$y,$s,$label,$c,$face='Segoe UI Semibold'){
 $b=[Drawing.SolidBrush]::new((InkColor $c));$f=[Drawing.Font]::new($face,$s,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
 $canvas.DrawString([string]$label,$f,$b,[single]$x,[single]$y);$b.Dispose();$f.Dispose()
}
$canvas.Clear((InkColor '08121a'))
$ice='a2e6eb';$aqua='54d9e6';$white='eae6d7';$old='d8a374';$muted='648998';$grid='274456';$low='172f3f'
# Wind rose 315 degrees. Local rain bar gets painted by the runtime.
foreach($r in 54,81,102){StrokeRing 136 128 $r $grid 2}
for($i=0;$i -lt 72;$i++){
 $a=$i*[math]::PI/36;$u=[Math]::Sin($a);$v=-[Math]::Cos($a)
 $r=94;if($i%3 -eq 0){$r=86}
 StrokeLine (136+102*$u) (128+102*$v) (136+$r*$u) (128+$r*$v) $muted 2
}
GlyphRun 122 47 24 'N' $white;GlyphRun 123 179 21 'S' $muted
StrokeLine 82 74 174 166 $old 5;StrokeLine 82 74 108 79 $old 6;StrokeLine 82 74 87 100 $old 6;StrokeRing 136 128 10 $white 4
GlyphRun 265 19 27 'WIND   /   NW' $muted
GlyphRun 260 54 72 '4.8' $ice;GlyphRun 380 92 30 'm/s' $aqua
GlyphRun 262 167 36 '315°' $white;GlyphRun 383 175 26 'TRUE' $muted
StrokeLine 495 35 495 216 $grid
GlyphRun 526 21 27 'OUTSIDE' $muted;GlyphRun 756 21 27 'ROOM' $muted
GlyphRun 518 57 63 '12.4°' $ice;GlyphRun 746 57 63 '21.5°' $white
GlyphRun 528 160 26 'RAIN' $aqua;FillBox 637 167 327 16 $low
GlyphRun 633 195 18 '0' $muted;GlyphRun 916 195 18 '100 %' $muted
# Barometer, hPa over six hours
GlyphRun 1051 22 26 'PRESSURE' $muted;GlyphRun 1047 50 70 '1007' $white;GlyphRun 1229 91 25 'hPa' $old
GlyphRun 1051 165 30 'FALLING' $old
for($i=0;$i -le 6;$i++){
 $x=1345+106*$i;StrokeLine $x 44 $x 188 $grid
 if($i%2 -eq 0){GlyphRun ($x-12) 193 22 (@('-6h','','-4h','','-2h','','NOW')[$i]) $muted}
}
foreach($y in 48,94,140,186){StrokeLine 1345 $y 1981 $y $grid}
$last=52
for($i=1;$i -le 106;$i++){
 $v=52+1.09*$i+11*[math]::Sin($i*.115)+3*[math]::Sin($i*.45)+2*[math]::Cos($i*.91)
 StrokeLine (1339+6*$i) $last (1345+6*$i) $v $aqua 4
 $last=$v
}
StrokeRing 1981 $last 6 $white 5
# FM tuning glass, 87.5-108 MHz
FillBox 0 256 2048 256 '11181b'
GlyphRun 53 298 45 'FM   03' $old;GlyphRun 42 338 96 '92.7' $white;GlyphRun 271 398 28 'MHz' $old
StrokeLine 384 299 384 464 '524d44'
for($i=0;$i -le 205;$i++){
 $x=443+7.26*$i;$h=21
 if(($i+5)%5 -eq 0){$h=37}
 if(($i+5)%10 -eq 0){$h=61;if(($i+5)%20 -eq 10){GlyphRun ($x-24) 309 36 ([math]::Round(87.5+$i*.1)) $white}}
 StrokeLine $x (428-$h) $x 428 $old 3
}
StrokeLine 442 435 1932 435 $muted 2; StrokeLine 820 289 820 469 'ff6336' 8
GlyphRun 435 445 21 'STEREO    /    PRESET   03' $old
# Network preamp
FillBox 0 512 1024 384 '0b131c'
GlyphRun 43 542 39 'LINE   1' $ice;GlyphRun 700 539 42 'DIRECT' $muted
GlyphRun 36 598 93 '-32.5' $white;GlyphRun 270 660 33 'dB' $old
foreach($i in 0,1){
 $y=742+$i*57;GlyphRun 43 $y 29 (@('L','R')[$i]) $muted
 for($k=0;$k -lt 40;$k++){FillBox (112+21*$k) ($y+8) 15 22 $grid}
}
foreach($d in -60,-48,-36,-24,-12,0){GlyphRun (97+($d+60)*13.7) 845 22 $d $muted}
# Door proximity reader
FillBox 1536 512 512 512 '0c1117'
GlyphRun 1600 560 41 'PRIVATE    /    68' $muted
foreach($r in 47,83,121){
 $pen=[Drawing.Pen]::new((InkColor $ice),10)
 $canvas.DrawArc($pen,(1745-$r),(758-$r),(2*$r),(2*$r),-50,100);$pen.Dispose()
}
StrokeRing 1745 758 10 $white 10
GlyphRun 1692 906 40 'SECURE' $ice
$dir=Join-Path $PSScriptRoot '..\Art\Maps'
$bitmap.Save((Join-Path $dir 'T_Station_C.png'),[Drawing.Imaging.ImageFormat]::Png)
$canvas.Dispose();$bitmap.Dispose()
