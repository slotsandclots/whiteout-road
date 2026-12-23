# fsheet.ps1 out w h cols folder first step count label0 labelstep   : film frames on one sheet
param($Out,[int]$W,[int]$H,[int]$C,$Dir,[int]$First,[int]$Step,[int]$Count,[double]$L0,[double]$LS)
Add-Type -AssemblyName System.Drawing
$f=@(Get-ChildItem -LiteralPath $Dir -Filter MovieFrame*.png | Sort-Object Name)
$b=New-Object Drawing.Bitmap ($W*$C),($H*[math]::Ceiling($Count/$C)); $g=[Drawing.Graphics]::FromImage($b); $g.InterpolationMode='HighQualityBicubic'
$font=New-Object Drawing.Font 'Arial',13
for($i=0;$i -lt $Count;$i++){ $k=$First+$i*$Step; if($k -ge $f.Count){break}; $x=($i%$C)*$W; $y=[math]::Floor($i/$C)*$H
 $m=[Drawing.Image]::FromFile($f[$k].FullName); $g.DrawImage($m,$x,$y,$W,$H); $m.Dispose(); $g.DrawString(('{0:0.0}' -f ($L0+$i*$LS)),$font,[Drawing.Brushes]::Yellow,$x+3,$y+3) }
$b.Save($Out,[Drawing.Imaging.ImageFormat]::Jpeg)
