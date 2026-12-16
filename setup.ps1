# One-time automatic setup for Windows: installs Git, C++ Build Tools, Rust, ffmpeg,
# Python packages and builds the native engine (engine\tinyasr.dll).
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

function Refresh-Path {
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" +
                [Environment]::GetEnvironmentVariable("Path", "User") + ";" +
                "$env:USERPROFILE\.cargo\bin;$env:ProgramFiles\Git\cmd"
}
function Has($c) { [bool](Get-Command $c -ErrorAction SilentlyContinue) }
function Step($t) { Write-Host "`n=== $t ===" -ForegroundColor Cyan }
function WingetInstall($id, $extra = @()) {
    winget install -e --id $id --silent --accept-package-agreements --accept-source-agreements @extra
    # 0 = ok; -1978335189 = already installed / no upgrade available
    if ($LASTEXITCODE -ne 0 -and $LASTEXITCODE -ne -1978335189) {
        throw "winget failed for $id (exit code $LASTEXITCODE)"
    }
    Refresh-Path
}

Refresh-Path
if (-not (Has winget)) {
    throw "winget not found. Update 'App Installer' from the Microsoft Store, or install Git, Rust and VS Build Tools manually (see README)."
}
if (-not (Has python)) { throw "Python not found in PATH. Install Python 3.10+ from python.org (tick 'Add to PATH')." }

Step "Git"
if (-not (Has git)) { WingetInstall "Git.Git" } else { Write-Host "already installed" }

Step "C++ Build Tools (needed by Rust to link; ~3 GB, takes a while)"
$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
$hasVC = $false
if (Test-Path $vswhere) {
    $p = & $vswhere -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
    $hasVC = [bool]$p
}
if (-not $hasVC) {
    WingetInstall "Microsoft.VisualStudio.2022.BuildTools" @(
        "--override", "--passive --wait --norestart --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended")
} else { Write-Host "already installed" }

Step "Rust"
if (-not (Has cargo)) { WingetInstall "Rustlang.Rustup" }
if (-not (Has rustup)) { throw "rustup not found after install. Open a new terminal and run setup.ps1 again." }
rustup default stable
if ($LASTEXITCODE -ne 0) { throw "rustup default stable failed" }
rustup update stable | Out-Null

Step "ffmpeg (for mp3/mp4/etc.)"
if (-not (Has ffmpeg)) {
    try { WingetInstall "Gyan.FFmpeg" } catch { Write-Host "ffmpeg install skipped: only WAV files will work. ($_)" -ForegroundColor Yellow }
} else { Write-Host "already installed" }

Step "Python packages"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }

Step "Building the speech engine (a few minutes)"
python build_engine.py
if ($LASTEXITCODE -ne 0) { throw "engine build failed" }

Write-Host "`nSetup finished. Start the app with start.bat" -ForegroundColor Green
