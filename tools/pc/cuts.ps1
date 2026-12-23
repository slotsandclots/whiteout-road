param($Dir,$Out,[string]$L,[int]$Before=1,[int]$After=4,[int]$W=460,[int]$H=259)
Add-Type -AssemblyName System.Drawing; $f=@(Get-ChildItem -LiteralPath $Dir -Filter MovieFrame*.png | Sort-Object Name); $c=$Before+$After; $t=$L.Split('+'); $b=New-Object Drawing.Bitmap ($W*$c),($H*$t.Count); $g=[Drawing.Graphics]::FromImage($b); $font=New-Object Drawing.Font 'Arial',13
for($r=0;$r -lt $t.Count;$r++){ for($i=0;$i -lt $c;$i++){ $k=[int]$t[$r]-$Before+$i; if($k -ge $f.Count){break}; $m=[Drawing.Image]::FromFile($f[$k].FullName); $g.DrawImage($m,$i*$W,$r*$H,$W,$H); $m.Dispose(); $g.DrawString("#$k",$font,[Drawing.Brushes]::Yellow,$i*$W+3,$r*$H+3) } }
$b.Save($Out,[Drawing.Imaging.ImageFormat]::Jpeg)
