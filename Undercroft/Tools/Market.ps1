# Rasterize the monitor layout with local fonts and stills from listings.py.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$root=(Resolve-Path "$PSScriptRoot/../Art/Letterpress").Path
$bmp=[Drawing.Bitmap]::new(2048,1024)
$g=[Drawing.Graphics]::FromImage($bmp)
$g.ScaleTransform(1,0.9)
$g.TextRenderingHint='AntiAliasGridFit'
$g.SmoothingMode='AntiAlias'
$g.InterpolationMode='HighQualityBicubic'
function Ink($c){[Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml("#$c"))}
function BoxFill($x,$y,$w,$h,$c){$b=Ink $c; $g.FillRectangle($b,$x,$y,$w,$h);$b.Dispose()}
function PrintAt($x,$y,$sz,$s,$c='EEF3F7',$bold=0,$face='Segoe UI'){
 $f=[Drawing.Font]::new($face,$sz,[Drawing.FontStyle]$bold,[Drawing.GraphicsUnit]::Pixel)
 $b=Ink $c; $g.DrawString($s,$f,$b,[float]$x,[float]$y);$b.Dispose();$f.Dispose()
}
function RoundMark($x,$y,$d,$c){$b=Ink $c;$g.FillEllipse($b,$x,$y,$d,$d);$b.Dispose()}
$ink='101822';$panel='1E2A39';$dim='B3C5D6';$mint='5CE0BC'
BoxFill 0 0 2048 1140 $ink
BoxFill 0 0 2048 100 '192635'
for($i=0;$i -lt 3;$i++){BoxFill (36+$i*17) (37-$i*5) 12 (32+$i*5) $mint}
PrintAt 98 14 49 'Quay Market' 'F2F6FD' 1
BoxFill 465 20 820 60 '2C3D50'
RoundMark 488 34 26 $dim; RoundMark 492 38 18 '2C3D50'
PrintAt 506 39 24 '\' $dim 1
PrintAt 548 28 31 'relay parts and test gear'
PrintAt 1316 32 27 'Saved  2' $mint 1
PrintAt 1502 32 27 'Messages'
RoundMark 1652 36 14 'FF9662'
BoxFill 1728 21 206 58 '296A65'; PrintAt 1752 28 29 '+  List item' 'E3FFF5' 1
RoundMark 1960 21 58 'D6A360';PrintAt 1976 27 31 'K' $ink 1
BoxFill 0 100 376 1040 '16212F'
PrintAt 32 132 39 'Browse' 'FFFFFF' 1
BoxFill 24 210 329 65 '254148'
PrintAt 44 222 30 'Electronics' $mint 1
PrintAt 43 296 28 'Tools & supplies' $dim
PrintAt 43 356 28 'Audio equipment' $dim
PrintAt 43 416 28 'Industrial' $dim
BoxFill 35 504 302 2 '3C4A5A'
PrintAt 34 537 31 'Location' 'FFFFFF' 1
PrintAt 34 587 28 'West Quay  ·  5 km' $mint
PrintAt 34 678 31 'Price' 'FFFFFF' 1
BoxFill 36 742 130 59 $panel;BoxFill 190 742 135 59 $panel
PrintAt 49 752 27 '$0' $dim; PrintAt 206 752 27 '$60'
PrintAt 34 855 31 'Condition' 'FFFFFF' 1
foreach($r in 0,1,2){
 $y=925+60*$r
 BoxFill 44 $y 31 31 $mint
 if($r -eq 2){BoxFill 47 ($y+3) 25 25 $ink}else{PrintAt 45 ($y-5) 27 '✓' $ink 1 'Segoe UI Symbol'}
 PrintAt 90 ($y-6) 28 @('Used','For parts','New')[$r] $dim
}
PrintAt 414 122 45 'Local deals' 'FFFFFF' 1
PrintAt 690 142 25 'WEST QUAY  /  PICKUP ONLY' $dim 1
PrintAt 1665 139 29 'Sort by   Newest first' $dim
$data=@(
 'ServiceBoard|$12|Gate 04 relay board|Bay 12  ·  8 min ago|$25|PRICE DROP',
 'HandMeter|$18|Meter with test leads|Canal Steps  ·  26 min ago||',
 'Breakers|$9|5-pole breaker bank|West Quay  ·  42 min ago||',
 'TraceBench|$46|K-9 scope, no trace|Foundry Loop  ·  1 hr ago|$55|FOR PARTS',
 'Iron|$24|Solder station base|Ferry Row  ·  2 hr ago||',
 'Portable|$7|AM tuner, faulty dial|South Cut  ·  2 hr ago||FOR PARTS')
for($i=0;$i -lt 6;$i++){
 $a=$data[$i].Split('|'); $x=420+536*($i%3);$y=209+464*[Math]::Floor($i/3)
 BoxFill $x $y 508 433 $panel
 $photo=[Drawing.Image]::FromFile("$root/Stock/"+$a[0]+'.png')
 $g.DrawImage($photo,[Drawing.Rectangle]::new($x,$y,508,282));$photo.Dispose()
 if($a[5]){BoxFill ($x+18) ($y+15) 164 43 '133E3D';PrintAt ($x+27) ($y+20) 22 $a[5] $mint 1}
 RoundMark ($x+433) ($y+13) 58 $ink
 if($i -in 0,3){PrintAt ($x+443) ($y+14) 38 '♥' 'FF9776' 0 'Segoe UI Symbol'}else{PrintAt ($x+443) ($y+14) 38 '♡' 'FFFFFF' 0 'Segoe UI Symbol'}
 PrintAt ($x+13) ($y+282) 42 $a[1] $mint 1
 if($a[4]){PrintAt ($x+119) ($y+296) 29 $a[4] $dim;BoxFill ($x+120) ($y+318) 58 2 $dim}
 PrintAt ($x+14) ($y+338) 32 $a[2] 'FFFFFF' 1
 PrintAt ($x+15) ($y+386) 26 $a[3] $dim
}
$bmp.Save("$root/T_QuayMarket.png",[Drawing.Imaging.ImageFormat]::Png)
$g.Dispose();$bmp.Dispose()
