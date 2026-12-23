param($dir,$wav,$out,[int]$first=2,[int]$last=1008,[int]$fps=24,[int]$rate=3000000)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[void][Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
[void][Windows.Media.Editing.MediaComposition,Windows.Media.Editing,ContentType=WindowsRuntime]
[void][Windows.Media.Editing.MediaClip,Windows.Media.Editing,ContentType=WindowsRuntime]
[void][Windows.Media.Editing.BackgroundAudioTrack,Windows.Media.Editing,ContentType=WindowsRuntime]
[void][Windows.Media.MediaProperties.MediaEncodingProfile,Windows.Media.MediaProperties,ContentType=WindowsRuntime]
$ext=[System.WindowsRuntimeSystemExtensions].GetMethods()
$asOp=($ext|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'})[0]
$asPr=($ext|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperationWithProgress`2'})[0]
function Wait-Op($op,$t){$k=$asOp.MakeGenericMethod($t).Invoke($null,@($op));$k.Wait();$k.Result}
$addC=[Collections.Generic.ICollection[Windows.Media.Editing.MediaClip]].GetMethod("Add");$addA=[Collections.Generic.ICollection[Windows.Media.Editing.BackgroundAudioTrack]].GetMethod("Add")
$c=New-Object Windows.Media.Editing.MediaComposition
$span=[TimeSpan]::FromTicks([long](10000000/$fps))
for($i=$first;$i -le $last;$i++){$f=Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync((Join-Path $dir ("MovieFrame{0:D5}.png" -f $i)))) ([Windows.Storage.StorageFile]);$m=Wait-Op ([Windows.Media.Editing.MediaClip]::CreateFromImageFileAsync($f,$span)) ([Windows.Media.Editing.MediaClip]);[void]$addC.Invoke($c.Clips,@($m))}
$a=Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($wav)) ([Windows.Storage.StorageFile]);$m=Wait-Op ([Windows.Media.Editing.BackgroundAudioTrack]::CreateFromFileAsync($a)) ([Windows.Media.Editing.BackgroundAudioTrack]);[void]$addA.Invoke($c.BackgroundAudioTracks,@($m))
$fo=Wait-Op ([Windows.Storage.StorageFolder]::GetFolderFromPathAsync((Split-Path $out))) ([Windows.Storage.StorageFolder])
$of=Wait-Op ($fo.CreateFileAsync((Split-Path $out -Leaf),[Windows.Storage.CreationCollisionOption]::ReplaceExisting)) ([Windows.Storage.StorageFile])
$p=[Windows.Media.MediaProperties.MediaEncodingProfile]::CreateMp4([Windows.Media.MediaProperties.VideoEncodingQuality]::HD720p);$p.Video.Bitrate=$rate;$p.Video.FrameRate.Numerator=$fps;$p.Video.FrameRate.Denominator=1
[void][Windows.Media.Transcoding.TranscodeFailureReason,Windows.Media.Transcoding,ContentType=WindowsRuntime]
[void][Windows.Media.Editing.MediaTrimmingPreference,Windows.Media.Editing,ContentType=WindowsRuntime]
$r=$asPr.MakeGenericMethod([Windows.Media.Transcoding.TranscodeFailureReason],[double]).Invoke($null,@($c.RenderToFileAsync($of,[Windows.Media.Editing.MediaTrimmingPreference]::Precise,$p)));$r.Wait();"result: $($r.Result)"
