# Review densities are 0%, 56.2% and 125% on the expanded gauge.
# Pixel-level regression check for the daybed camera at 1536 x 864.
$ErrorActionPreference="Stop"
$lengths=@()
Add-Type -AssemblyName System.Drawing
foreach($frame in 260,285,310){
 $img=[Drawing.Bitmap]::FromFile((Resolve-Path "$PSScriptRoot/../Review/View$frame.png"))
 try{
  if($img.Width -ne 1536 -or $img.Height -ne 864){throw 'This check needs the matched 1536 x 864 review frames'}
  $hits=0;$pattern=""
  for($x=750;$x -lt 822;$x++){
   $row=[int](665-($x-750)*.11)
   $max=0
   for($y=$row-3;$y -le $row+3;$y++){
    $pixel=$img.GetPixel($x,$y)
    $max=[math]::Max($max,[int]($pixel.G-$pixel.R))
   }
   if($max -gt 46){$hits++;$pattern+="1"}else{$pattern+="0"}
  }
  $lengths+=$hits; "Frame $frame shows $hits of 72 samples lit"
 }finally{$img.Dispose()}
}
if($lengths[0] -gt 4 -or $lengths[1] -lt 26 -or $lengths[1] -gt 40 -or $lengths[2] -lt 67){throw 'Check the weather display, RainDensity or the daybed framing.'}
"Rain display check passed"
