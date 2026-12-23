param($D,$O) Add-Type -AssemblyName System.Drawing
foreach($t in 1.5,3.6,5.5,7,10,16.5,19,21.8,23.6,24.6,25.4,26.0,26.1,26.4,28.3){ $m=[Drawing.Image]::FromFile(("{0}/MovieFrame{1:D5}.png" -f $D,[int]($t*24+2))); $m.Save(("{0}/still_{1:000.0}.jpg" -f $O,$t),[Drawing.Imaging.ImageFormat]::Jpeg); $m.Dispose() }
