$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$out=Join-Path $root 'Saved/Tailor'
New-Item -ItemType Directory -Path $out -Force|Out-Null
foreach($cloth in '026','048'){
    $src=Get-ChildItem "$root/../AssetLibrary/Cache/ambientcg-fabric$cloth-*@1/*.png"
    if($src.Count -ne 3){throw "Missing Fabric$cloth"}
    foreach($file in $src){
        $suffix=$file.BaseName.Split('_')[-1]
        $target=Join-Path $out "T_Weave${cloth}_$suffix.png"
        if($cloth -eq '026'){
            & ffmpeg -v error -y -i $file.FullName -vf 'scale=4096:4096:flags=lanczos,format=rgb24' $target
            if($LASTEXITCODE){throw $file}
        }else{Copy-Item -LiteralPath $file.FullName -Destination $target}
    }
}
