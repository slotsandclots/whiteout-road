# send.ps1 outdir mapfile : the pictures of a run as JPEG 1920 wide, quality 85; says which are missing or black
param($O,$Map)
Add-Type -AssemblyName System.Drawing
$enc=[Drawing.Imaging.ImageCodecInfo]::GetImageEncoders()|?{$_.MimeType -eq 'image/jpeg'}; $q=New-Object Drawing.Imaging.EncoderParameters 1; $q.Param[0]=New-Object Drawing.Imaging.EncoderParameter ([Drawing.Imaging.Encoder]::Quality),([long]85)
$ok=0; foreach($p in Get-Content $Map){ $n,$i,$name=$p.Split(':'); $f="F:/Whiteout Road/WhiteoutRoad/Saved_$n/Screenshots/${n}_$i.png"
 if(!(Test-Path -LiteralPath $f)){ "MISSING $name"; continue }
 $m=New-Object Drawing.Bitmap $f; $t=New-Object Drawing.Bitmap $m,32,18; $x=0; for($a=0;$a -lt 32;$a++){for($b=0;$b -lt 18;$b++){$x=[math]::Max($x,$t.GetPixel($a,$b).GetBrightness())}}
 if($x -lt 0.1){"BLACK $name"}; $m.Save("$O/$name.jpg",$enc,$q); $m.Dispose(); $t.Dispose(); $ok++ }
"$ok pictures"
