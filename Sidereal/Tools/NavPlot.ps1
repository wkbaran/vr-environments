# Instrument texture. The shader overlays a live sweep and position light.
param([ValidateRange(0,3)][int]$Site=0)
$sky=@('CYGNUS ARM','EMBERFALL','LACUNA','VESPER')[$Site]
$id=@('C Y G   /   39','E M B   /   05','L A C   /   25','V E S   /   59')[$Site]
$coord=@('RA   20h 32m     DEC   +39','RA   05h 40m     DEC   -05','RA   16h 28m     DEC   -25','RA   00h 48m     DEC   +59')[$Site]
Add-Type -AssemblyName System.Drawing
$bmp=[Drawing.Bitmap]::new(2048,1024)
$g=[Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode='AntiAlias'
$g.TextRenderingHint='AntiAliasGridFit'
function Ink($rgb){[Drawing.ColorTranslator]::FromHtml("#$rgb")}
function Letter($t,$x,$y,$size,$color='ACD0CE'){
  $f=[Drawing.Font]::new('Consolas',[single]$size,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
  $b=[Drawing.SolidBrush]::new((Ink $color))
  $g.DrawString($t,$f,$b,[single]$x,[single]$y)
  $b.Dispose()
  $f.Dispose()
}
function Stroke($color,$w){[Drawing.Pen]::new((Ink $color),[single]$w)}
$g.Clear((Ink '0B1B26'))
$grid=Stroke '284554' 2
$line=Stroke '638996' 3
$course=Stroke 'F1B981' 5
$g.DrawLine($line,60,122,1988,122)
$g.DrawLine($line,60,903,1988,903)
$g.DrawLine($line,1288,173,1288,859)
Letter 'S I D E R E A L    /    SURVEY VESSEL      +     08' 54 40 44
Letter 'NAV   17   .   QUIET WATCH' 1390 48 34 'F8B379'
for ($i=1;$i -le 12;$i++){$g.DrawLine($grid,($i*94+36),174,($i*94+36),856)}
for ($i=1;$i -le 7;$i++){$g.DrawLine($grid,65,($i*92+146),1232,($i*92+146))}
$r=[Random]::new(39+31*$Site)
for($i=0;$i -lt 305;$i++){
  $v=$r.Next(2,7)
  $g.FillEllipse([Drawing.Brushes]::LightSteelBlue,$r.Next(66,1232),$r.Next(173,849),$v,$v)
}
foreach($k in 28,82,176,296){$g.DrawEllipse($line,(715-$k),(471-$k),($k*2),($k*2))}
$g.DrawBezier($course,135,750,611,722,787,232,1109,263)
$g.DrawEllipse($course,701,457,28,28)
Letter 'SOLENNE' 97 774 32
Letter $id 870 174 32
Letter 'V  .  08' 744 496 32 'FFC183'
Letter ("LEG   0"+($Site+4)+"     /     09") 1360 182 38
Letter $sky 1352 251 75 'DAE2D5'
Letter $coord 1361 372 36
Letter 'TRACKING       OPTICAL' 1361 433 36
Letter 'CABIN   6B     21.3 C' 1361 545 38 'FFC183'
Letter 'PRESSURE       101.2 kPa' 1361 614 36
for ($i=0;$i -lt 148;$i++){
 $j=1369+4*$i
 $z=787-21*[math]::Cos($i*.15)-12*[math]::Sin($i*.085)-$r.Next(13)
 $g.DrawLine($line,$j,817,$j,[int]$z)
}
Letter 'MERIDIAN   /   ASTROMETRY                              RELAY LOCKED    +    PASSIVE' 55 941 38
if($Site -gt 0){
 $prefix=@('','Emberfall','Lacuna','Vesper')[$Site]
 $bmp.Save("$PSScriptRoot/../Art/T_${prefix}Plot.png",[Drawing.Imaging.ImageFormat]::Png)
 $g.Dispose()
 $bmp.Dispose()
 return
}
$bmp.Save("$PSScriptRoot/../Art/T_Plot.png",[Drawing.Imaging.ImageFormat]::Png)
$g.Clear((Ink 'DFCCA5'))
$dark='203A43'
$accent='A6502E'
$g.FillRectangle([Drawing.SolidBrush]::new((Ink $dark)),0,0,2048,116)
Letter 'M E R I D I A N       /      CIVIC RAIL                               17' 60 20 57 'FDEBC9'
Letter 'BAY 17' 70 185 176 $dark
Letter 'SOLENNE 68' 900 185 176 $dark
$g.DrawLine((Stroke $accent 15),690,312,858,312)
$g.DrawLine((Stroke $accent 15),855,312,805,259)
$g.DrawLine((Stroke $accent 15),855,312,805,365)
Letter 'UNDERCROFT' 79 414 71 $accent
Letter 'ORBITAL TRANSFER' 904 414 71 $accent
$g.DrawLine($line,67,561,1970,561)
Letter 'ONE WAY     19 . 07     20:32        CAR  04     SEAT  6B' 65 627 58 $dark
Letter 'SILENT COACH     /     ADMIT ONE                      000684-17' 70 802 47 $dark
for($i=0;$i -lt 233;$i++){
  $x=76+$i*8
  if($r.Next(3) -gt 0){$g.DrawLine((Stroke $dark ($r.Next(2,7))),$x,896,$x,979)}
}
$bmp.Save("$PSScriptRoot/../Art/T_Ticket.png",[Drawing.Imaging.ImageFormat]::Png)
$g.Clear((Ink 'FAECD7'))
Letter 'OPTICS    /    LOG  04' 108 86 49 $dark
Letter 'PASSIVE FIX     20h  32m' 1120 86 49 $dark
Letter 'CYGNUS    +39' 107 183 79 $accent
Letter '07 . 19     WATCH  173' 112 341 43 $dark
Letter 'Rechecked the blue pair.' 112 435 45 $dark
Letter 'Thermal offset  +0.04' 112 507 45 $dark
Letter 'Keep the old reference.' 112 579 45 $dark
Letter '19 . 52   /   HOME TIME' 111 830 44 $accent
foreach($k in 118,208,309){$g.DrawEllipse($line,(1510-$k),(557-$k),($k*2),($k*2))}
for($i=0;$i -lt 79;$i++){
 $v=$r.Next(3,11)
 $g.FillEllipse([Drawing.Brushes]::DarkSlateGray,$r.Next(1150,1914),$r.Next(228,894),$v,$v)
}
$g.DrawEllipse((Stroke $accent 6),1580,408,90,90)
$g.DrawLine((Stroke $accent 6),1613,439,1732,295)
Letter 'A  +  B' 1697 235 41 $accent
$bmp.Save("$PSScriptRoot/../Art/T_Ledger.png",[Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
