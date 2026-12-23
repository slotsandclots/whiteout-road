# Fetches the recordings of tools/sound/recordings/list.json (or -List list-2.json) into a folder. All of them are CC0. Nothing else is downloaded.
#   powershell -ExecutionPolicy Bypass -File tools\sound\recordings\fetch.ps1 -To "F:\Whiteout Road\_recordings"
param([string]$To = "_recordings", [double]$MaxMB = 90, [string]$List = "list.json")
$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
New-Item -ItemType Directory -Force $To | Out-Null
$list = Get-Content (Join-Path $PSScriptRoot $List) -Raw -Encoding UTF8 | ConvertFrom-Json
$items = @{}; $total = 0; $bad = 0
foreach ($r in $list) {
    try {
        $urls = @()
        if ($r.item) {
            if (-not $items[$r.item]) { $items[$r.item] = (Invoke-RestMethod "https://archive.org/metadata/$($r.item)").files }
            $hit = @($items[$r.item] | Where-Object { $_.name -like '*.wav' -and $_.name.Contains($r.find) })
            if ($hit.Count -ne 1) { throw "$($hit.Count) files match" }
            $path = ($hit[0].name -split '/' | ForEach-Object { [uri]::EscapeDataString($_) }) -join '/'
            $urls += "https://archive.org/download/$($r.item)/$path"
        } else { $urls += $r.urls }
        $done = $false
        foreach ($u in $urls) {
            $ext = [IO.Path]::GetExtension(([uri]$u).AbsolutePath); $out = Join-Path $To ($r.name + $ext)
            try { Invoke-WebRequest $u -OutFile $out -UseBasicParsing } catch { Write-Host "  not at $u"; continue }
            $b = [IO.File]::ReadAllBytes($out); $head = [Text.Encoding]::ASCII.GetString($b, 0, 4)
            if ($b.Length -lt 20000 -or $head -match '^\s*<') { Remove-Item $out; Write-Host "  no sound at $u"; continue }
            $mb = $b.Length / 1MB; $total += $mb; $done = $true
            Write-Host ("{0,-16} {1,6:n1} MB  {2}" -f $r.name, $mb, $u); break
        }
        if (-not $done) { throw 'no address worked' }
        if ($total -gt $MaxMB) { throw "more than $MaxMB MB: stopped"; }
    } catch { $bad++; Write-Host "FAILED $($r.name): $_"; if ($total -gt $MaxMB) { break } }
}
Write-Host ("{0:n1} MB, {1} failed" -f $total, $bad); exit $bad
