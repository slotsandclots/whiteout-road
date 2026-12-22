# Installs the Qwen3-TTS voice tool. Everything stays inside -Folder: delete that folder to remove it.
#   powershell -ExecutionPolicy Bypass -File install-qwen.ps1 -Folder "<folder Noble named>"
# First part, about 8 GB to download: Python, PyTorch for the graphics card, and the VoiceDesign voices.
# -WithBase adds the second set of voices (about 4 GB), needed only for the full recording.
param([Parameter(Mandatory=$true)][string]$Folder, [switch]$WithBase)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
function Check($what) { if ($LASTEXITCODE -ne 0) { throw "$what failed ($LASTEXITCODE)" } }

if (-not [IO.Path]::IsPathRooted($Folder)) { throw 'Give the full path, with the drive letter.' }
$Folder = [IO.Path]::GetFullPath($Folder)
$mark = Join-Path $Folder 'qwen-voice-tool.txt'
if ((Test-Path -LiteralPath $Folder) -and -not (Test-Path -LiteralPath $mark) -and (Get-ChildItem -LiteralPath $Folder -Force | Select-Object -First 1)) {
  throw "$Folder already holds other files. Use a new or empty folder, so it can be deleted safely later."
}
$drive = New-Object IO.DriveInfo ([IO.Path]::GetPathRoot($Folder))
$free = [math]::Round($drive.AvailableFreeSpace / 1GB, 1)
if (-not (Test-Path -LiteralPath (Join-Path $Folder 'env\Scripts\python.exe')) -and $free -lt 25) { throw "Only $free GB free on $($drive.Name); 25 GB is needed while installing." }
New-Item -ItemType Directory -Force -Path $Folder | Out-Null
Set-Content -LiteralPath $mark 'Voice tool for Whiteout Road (Qwen3-TTS). Safe to delete this whole folder.'

# these settings last only for this window and keep caches and temp files in the folder
$cache = Join-Path $Folder 'cache'; $tmp = Join-Path $Folder 'tmp'
New-Item -ItemType Directory -Force -Path $cache, $tmp | Out-Null
$env:TEMP = $tmp; $env:TMP = $tmp
$env:UV_CACHE_DIR = "$cache\uv"; $env:UV_PYTHON_INSTALL_DIR = "$Folder\python"
$env:UV_PYTHON_INSTALL_BIN = '0'; $env:UV_PYTHON_INSTALL_REGISTRY = '0'; $env:UV_PYTHON_PREFERENCE = 'only-managed'; $env:UV_NO_CONFIG = '1'
$env:HF_HOME = "$cache\hf"; $env:HF_HUB_DISABLE_TELEMETRY = '1'

$uv = Join-Path $Folder 'uv\uv.exe'
if (-not (Test-Path -LiteralPath $uv)) {
  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
  Invoke-WebRequest -UseBasicParsing 'https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip' -OutFile "$tmp\uv.zip"
  Expand-Archive -LiteralPath "$tmp\uv.zip" -DestinationPath "$Folder\uv" -Force
}
$py = Join-Path $Folder 'env\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $py)) { & $uv venv --python 3.12 "$Folder\env"; Check 'Python' }
& $uv pip install --python $py --index-url https://download.pytorch.org/whl/cu126 'torch==2.8.0' 'torchaudio==2.8.0'; Check 'PyTorch'
& $uv pip install --python $py 'qwen-tts==0.1.1' 'huggingface_hub<1'; Check 'qwen-tts'
& $py -c "import torch; assert torch.cuda.is_available(), 'PyTorch cannot see the graphics card'; print(torch.cuda.get_device_name(0))"; Check 'Graphics card check'

$models = @('Qwen3-TTS-12Hz-1.7B-VoiceDesign'); if ($WithBase) { $models += 'Qwen3-TTS-12Hz-1.7B-Base' }
foreach ($m in $models) {
  & $py -c "import sys; from huggingface_hub import snapshot_download; snapshot_download('Qwen/' + sys.argv[1], local_dir=sys.argv[2])" $m "$Folder\models\$m"; Check $m
}
# the download caches are not needed once everything is in place
$env:TEMP = [Environment]::GetEnvironmentVariable('TEMP', 'User'); $env:TMP = $env:TEMP
Remove-Item -LiteralPath $cache, $tmp -Recurse -Force
$size = (Get-ChildItem -LiteralPath $Folder -Recurse -File -Force | Measure-Object Length -Sum).Sum / 1GB
'Installed in {0}: {1:N1} GB on disk.' -f $Folder, $size
