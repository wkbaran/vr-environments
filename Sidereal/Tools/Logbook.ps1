# Render observation records. Each finding chart is stippled from that leg's sky plate.
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$art=(Resolve-Path "$PSScriptRoot/../Art").Path
function Get-Ink([string]$hex){[Drawing.ColorTranslator]::FromHtml("#"+$hex)}
function Write-LineInk($value,$x,$y,$size,$ink='253A42',$face='Consolas'){
 $font=[Drawing.Font]::new($face,[float]$size,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
 $brush=[Drawing.SolidBrush]::new((Get-Ink $ink))
 try{
  while($g.MeasureString($value,$font).Width -gt 820){
   $font.Dispose();$size-=1
   $font=[Drawing.Font]::new($face,[float]$size,[Drawing.FontStyle]::Regular,[Drawing.GraphicsUnit]::Pixel)
  }
  $g.DrawString($value,$font,$brush,[float]$x,[float]$y)
 }finally{$font.Dispose();$brush.Dispose()}
}
$sites=@(
 @('Deep','Cygnus','20h 32m   +39','07 . 19','The blue pair is back.','Same gap as last watch.','I can just split them','with the cabin dark.','Keep the old reference.',504,307),
 @('Emberfall','Emberfall','05h 40m   -05','08 . 02','Three pillars at first.','Then a fourth, thin as','a needle in the glare.','I missed it twice.','Try the blue filter.',364,298),
 @('Lacuna','Lacuna','16h 28m   -25','08 . 27','The far rim doubles','near the break.','I drew it as one line','in the first sketch.','Send this one home.',557,174),
 @('Vesper','Vesper','00h 48m   +59','09 . 16','Gold above violet.','Where they cross I see','the lights of the last','train out of Solenne.','Still have the ticket.',484,376)
)
for($i=0;$i -lt 4;$i++){
 $row=$sites[$i];$name=$row[0]
 $pixels=[IO.File]::ReadAllBytes("$art/T_$name.tga")
 if($pixels.Length -ne 201326610 -or $pixels[17] -ne 32){throw 'expected 8K top origin'}
 $bmp=[Drawing.Bitmap]::new(2048,1648)
 $g=[Drawing.Graphics]::FromImage($bmp);$g.SmoothingMode='AntiAlias';$g.TextRenderingHint='AntiAliasGridFit'
 $g.Clear((Get-Ink 'F3E5CB'))
 $rule=[Drawing.Pen]::new((Get-Ink 'BCA485'),2)
 $rust=[Drawing.Pen]::new((Get-Ink '9D432C'),5)
 $dark=[Drawing.Pen]::new((Get-Ink '344C50'),3)
 $wash=[Drawing.SolidBrush]::new((Get-Ink '32484E'))
 $r=[Random]::new(37+$i)
 foreach($j in 0,1024){
  $g.DrawLine($dark,($j+116),201,($j+910),201)
  $g.DrawLine($rule,($j+116),1444,($j+910),1444)
 }
 Write-LineInk ('OPTICS    /    LOG  0'+($i+4)) 111 107 47
 Write-LineInk ('WATCH '+(173+17*$i)+'    /    '+$row[3]) 112 493 42 '934831'
 Write-LineInk $row[1] 100 251 127 '85422E' 'Georgia'
 for($j=0;$j -lt 5;$j++){
  $y=662+123*$j
  $g.DrawLine($rule,116,($y+86),910,($y+86))
  $g.TranslateTransform(119+$r.Next(12),$y)
  $g.RotateTransform([float]($r.NextDouble()*1.45-1.15))
  Write-LineInk $row[4+$j] 0 0 57 '203D4B' 'Segoe Print'
  $g.ResetTransform()
 }
 Write-LineInk '19 . 52    /    HOME TIME' 112 1484 41 '934831'
 Write-LineInk ('FIX    '+$row[2]) 1137 107 49
 $cx=1535;$cy=778;$rad=381
 $g.DrawEllipse($dark,($cx-$rad),($cy-$rad),762,762)
 $g.DrawEllipse($rule,($cx-391),($cy-391),782,782)
 for($k=0;$k -lt 60;$k++){
  $a=[Math]::PI*$k/30;$s=[Math]::Sin($a);$c=[Math]::Cos($a);$d=if($k%5 -eq 0){417}else{402}
  $g.DrawLine($dark,[float]($cx+392*$s),[float]($cy+392*$c),[float]($cx+$d*$s),[float]($cy+$d*$c))
 }
 # Sample the same forward projection as the material, with north at the top.
 for($k=0;$k -lt 78000;$k++){
  $x=$r.Next(-380,381);$y=$r.Next(-380,381)
  if($x*$x+$y*$y -gt 141376){continue}
  $n=18+3*((4243+4*$x)+8192*(3756+4*$y))
  $l=([int]$pixels[$n]+$pixels[$n+1]+$pixels[$n+2])/3.
  if($l -gt 23 -and $r.NextDouble() -lt ($l-20)/165.){
   $w=1.3+$l/53.;$g.FillEllipse($wash,[float]($cx+$x),[float]($cy+$y),[float]$w,[float]$w)
  }
 }
 $tx=$cx-380+$row[9];$ty=$cy-380+$row[10]
 $g.DrawEllipse($rust,($tx-37),($ty-37),74,74)
 $g.DrawLine($rust,($tx+29),($ty-29),1848,282)
 Write-LineInk 'N' 1516 278 52
 Write-LineInk 'W' 1073 746 48
 Write-LineInk 'MERIDIAN    /    PASSIVE' 1140 1316 45 '934831'
 Write-LineInk ('6B                         '+(34+2*$i)) 1140 1484 41
 $bmp.Save("$art/T_Log$name.png",[Drawing.Imaging.ImageFormat]::Png)
 foreach($item in $rule,$rust,$dark,$wash,$g,$bmp){$item.Dispose()}
 $pixels=$null
}
