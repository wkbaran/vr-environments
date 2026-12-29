# Original wrap artwork for Bay 17. Windows GDI+ and system fonts, 1024 x 512 per SKU.
using namespace System.Drawing
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$atlas=[Bitmap]::new(4096,2048,[Imaging.PixelFormat]::Format24bppRgb)
$g=[Graphics]::FromImage($atlas)
$g.SmoothingMode='AntiAlias'
$g.TextRenderingHint='AntiAliasGridFit'
$fmt=[StringFormat]::new()
$fmt.Alignment=$fmt.LineAlignment='Center'
$fmt.FormatFlags='NoWrap'
$brushes=@{}
function Ink($hex){
 if(!$brushes[$hex]){$brushes[$hex]=[SolidBrush]::new([ColorTranslator]::FromHtml('#'+$hex))}
 $brushes[$hex]
}
function Bar($c,$x,$y,$w,$h){$g.FillRectangle((Ink $c),[float]$x,$y,$w,$h)}
function Disc($c,$x,$y,$r){$g.FillEllipse((Ink $c),[float]($x-$r),($y-$r),2*$r,2*$r)}
function TypeLine($c,$x,$y,$s,$str,$width=280,$font='Impact',$style='Regular'){
 $f=[Font]::new($font,$s,[FontStyle]$style,[GraphicsUnit]::Pixel)
 $t=$g.Save()
 $g.TranslateTransform($x,$y)
 $g.ScaleTransform([Math]::Min(1.0,$width/$g.MeasureString($str,$f).Width),1)
 $g.DrawString($str,$f,(Ink $c),[PointF]::Empty,$fmt)
 $g.Restore($t)
 $f.Dispose()
}
$paper='FFF0CD';$navy='102334';$red='C93A24';$gold='FFBB3C'
$designs=@(
 @('黒 醤 油','DARK SOY','KITA  /  BREWERY','本醸造','Soybean, wheat, salt','300',$paper,$navy,$red),
 @('ゆず','PONZU','SETONA  CITRUS','味付ぽん酢','Citrus, soy, vinegar','220','F9D55A','124C43','F8911F'),
 @('辣 油','CHILI OIL','DOCKSIDE   /   17','辛口','Chilli, garlic, rapeseed oil','250','9A201E',$paper,'FAAC3A'),
 @('胡麻','SESAME','MORI   PRESS','ごま油','Toasted sesame seed','320','153C41','FFE5AB','ECA23A'),
 @('赤 辛','HOT SAUCE','NIGHT   MARKET','激辛','Red pepper, salt, vinegar','140','F0DBB0','352437','D83220'),
 @('米 酢','RICE VINEGAR','KITA  /  BREWERY','純米酢','Fermented rice, water','200','E9ECDE','254567','399493'),
 @('山 椒','SANSHO','RIDGE   SPICE  CO.','粉山椒','Ground pepper husk','90','236343','FFF1C8','D8CA52'),
 @('だし','DASHI','SOUTH   QUAY','かつお','Bonito, kelp, water','240','F5D8B0','193F57','D84A28'),
 @('OXIDE','ENAMEL','ARC / COLOR','R-24','Satin   /   iron red','320','EBE8D7',$navy,'B13928'),
 @('MARINE','ENAMEL','ARC / COLOR','B-11','Gloss   /   deep teal','320','EBE8D7',$navy,'067979'),
 @('PRIME','PRIMER','ARC / COLOR','G-07','Flat   /   slate grey','250','B3BFBA',$navy,'505967'),
 @('OIL','SPINDLE','TRANSIT   WORKS','ISO 22','Light machine oil','125','163C58',$paper,'F2A824'),
 @('LUBE','GEAR OIL','TRANSIT   WORKS','EP 90','Heavy duty lubricant','180','2A3037',$paper,'EC5B2C'),
 @('BOND','CA GLUE','LINK / FIX','05','Thin   /   clear','50','F1DC9B',$navy,'C83925'),
 @('GRIP','PVA GLUE','LINK / FIX','12','Wood   /   paper','150','FDFADE','1D3F55','197CA1'),
 @('FLUX','NO CLEAN','RELAY   /   LAB','F-17','Liquid solder flux','80','193D39','F8EDCA','76CDBC')
)
for($i=0;$i -lt $designs.Count;$i++){
 $name,$desc,$brand,$spec,$note,$vol,$bg,$fg,$accent=$designs[$i]
 $g.ResetTransform()
 $g.TranslateTransform(1024*($i%4),512*[Math]::Floor($i/4))
 Bar $bg 0 0 1024 512
 Bar $fg 0 20 1024 4
 Bar $accent 0 31 1024 9
 Bar $accent 0 472 1024 9
 Bar $fg 0 488 1024 4
 # Side copy, lot stamp and a barcode on the back of each wrap.
 foreach($x in 186,836){
  Bar $fg ($x-113) 91 226 3
  Bar $fg ($x-113) 206 226 2
  TypeLine $fg $x 72 24 $brand 221 'Bahnschrift' Bold
  TypeLine $fg $x 118 22 $note 218 'Arial Narrow' Bold
  TypeLine $fg $x 149 19 "NET   $vol mL    /    REV. 0$($i%5+1)" 210 'Consolas'
  TypeLine $fg $x 180 21 ("LOT  76-"+(1425+73*$i)+"   NL") 214 'Consolas' Bold
  Bar $fg ($x-112) 400 224 3
  TypeLine $fg $x 430 20 'NORTH LOOP    •    BAY 17' 220 'Arial Narrow' Bold
 }
 $copy=if($i -lt 8){'KITCHEN STOCK','Store away from sunlight','Refrigerate after opening','Bottled at West Quay'}else{'SHOP SUPPLIES','Use with ventilation','Keep away from heat','For workshop use only'}
 for($j=0;$j -lt 4;$j++){TypeLine $fg 836 (244+$j*38) 23 $copy[$j] 226 'Arial Narrow' Bold}
 Bar 'FFF5E0' 80 228 214 147
 $random=[Random]::new(171+$i)
 for($a=94;$a -lt 277;$a+=$random.Next(2,7)){
  $w=$random.Next(1,6)
  Bar $navy $a 242 $w 89
  $a+=$w
 }
 TypeLine $navy 187 351 18 ("4 91720  0"+(23852+$i*12)) 190 'Consolas'
 if($i -lt 8){
  TypeLine $fg 512 77 27 $brand 266 'Bahnschrift' Bold
  $t=$g.Save()
  $g.TranslateTransform(512,166)
  if($i -in 1,5){
   Disc $fg 0 0 65
   Disc $paper 0 0 60
   for($n=0;$n -lt 8;$n++){
    $g.FillPie((Ink $accent),-51,-51,102,102,5,38)
    $g.RotateTransform(45)
   }
   $g.FillEllipse((Ink $fg),16,-66,67,23)
  }elseif($i -in 2,4){
   Disc $accent 0 0 67
   $curve=[Drawing2D.GraphicsPath]::new()
   $curve.AddBezier(-64,39,3,43,0,-56,47,-29)
   $curve.AddBezier(47,-29,64,15,1,69,-64,39)
   $g.FillPath((Ink 'BC211A'),$curve)
   $curve.Dispose()
   $g.DrawBezier([Pen]::new((Ink $navy),10),35,-21,51,-34,28,-48,62,-55)
   $g.DrawBezier([Pen]::new((Ink $paper),4),-34,36,3,27,13,-9,27,-9)
  }elseif($i -in 3,6){
   Disc $accent 0 0 67
   $g.RotateTransform(29)
   Bar $fg -2 -48 5 102
   foreach($h in -36,-11,14){
    $g.FillEllipse((Ink $fg),-36,$h,30,17)
    $g.FillEllipse((Ink $fg),7,($h+8),30,17)
   }
  }else{
   Disc $accent 0 0 64
   for($j=0;$j -lt 4;$j++){for($a=-84;$a -lt 102;$a+=39){
    $g.DrawArc([Pen]::new((Ink $fg),6),$a,(5+$j*12),39,25,180,180)
   }}
  }
  $g.Restore($t)
  TypeLine $fg 512 290 76 $name 259 'Yu Mincho' Bold
  Bar $fg 370 349 284 58
  TypeLine $bg 512 377 46 $desc 260
  TypeLine $fg 512 438 26 "$spec    •    $vol ml" 266 'Meiryo' Bold
 }else{
  TypeLine $fg 512 85 34 $brand 278 'Bahnschrift' Bold
  if($i -lt 11){
   Bar $accent 322 117 380 136
   for($j=0;$j -lt 4;$j++){Bar $accent 319 (261+9*$j) 386 (7-$j)}
   TypeLine $paper 512 185 95 $spec 263
   TypeLine $fg 512 341 82 $name 264
  }elseif($i -lt 13 -or $i -eq 15){
   Disc $accent 512 179 66
   $g.FillPolygon((Ink $bg),[Point[]]@([Point]::new(512,125),[Point]::new(483,190),[Point]::new(541,190)))
   Disc $bg 512 190 29
   TypeLine $fg 512 311 126 $name 275
  }else{
   $t=$g.Save()
   $g.TranslateTransform(512,214)
   $g.RotateTransform(-7)
   Bar $accent -182 -81 364 162
   TypeLine $paper 0 0 108 $name 280
   $g.Restore($t)
   TypeLine $fg 512 344 63 ("NO. "+$spec) 225
  }
  TypeLine $fg 512 398 40 $desc 270 'Bahnschrift' Bold
  TypeLine $fg 512 443 25 "$spec    /    $vol mL" 251 'Consolas' Bold
 }
}
$atlas.Save((Join-Path $PSScriptRoot '../Art/Galley/T_BottlePrint.png'),[Imaging.ImageFormat]::Png)
$g.Dispose()
$atlas.Dispose()
$fmt.Dispose()
foreach($ink in $brushes.Values){$ink.Dispose()}
