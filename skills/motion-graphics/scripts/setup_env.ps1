param(
  [switch]$Check,
  [switch]$CreateVenv,
  [ValidateSet("pillow", "segmentation")][string]$Install,
  [string]$VenvPath
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillDir = Split-Path -Parent $ScriptDir
if (-not $VenvPath) { $VenvPath = Join-Path $SkillDir ".venv" }

function Find-Python {
  if (Get-Command py -ErrorAction SilentlyContinue) { return "py" }
  if (Get-Command python -ErrorAction SilentlyContinue) { return "python" }
  throw "Python 3.10+ was not found. Install Python, then rerun this command."
}

if ($Check) {
  $Python = Find-Python
  if ($Python -eq "py") { & py -3 --version } else { & python --version }
  foreach ($Tool in @("ffmpeg", "ffprobe", "blender", "node")) {
    $Command = Get-Command $Tool -ErrorAction SilentlyContinue
    if ($Command) { Write-Output "$Tool`: $($Command.Source)" } else { Write-Output "$Tool`: not found (optional)" }
  }
  if ($Python -eq "py") { & py -3 (Join-Path $ScriptDir "mg.py") capabilities } else { & python (Join-Path $ScriptDir "mg.py") capabilities }
  exit $LASTEXITCODE
}

if ($CreateVenv) {
  $Python = Find-Python
  if ($Python -eq "py") { & py -3 -m venv $VenvPath } else { & python -m venv $VenvPath }
  Write-Output "Created isolated environment: $VenvPath"
  exit $LASTEXITCODE
}

if ($Install) {
  $VenvPython = Join-Path $VenvPath "Scripts\python.exe"
  if (-not (Test-Path $VenvPython)) { throw "No venv Python found at $VenvPath. Use -CreateVenv first." }
  if ($Install -eq "pillow") { & $VenvPython -m pip install Pillow }
  if ($Install -eq "segmentation") { & $VenvPython -m pip install "rembg[cpu]" Pillow }
  exit $LASTEXITCODE
}

Write-Output "Usage: setup_env.ps1 -Check | -CreateVenv [-VenvPath path] | -Install pillow|segmentation [-VenvPath path]"
exit 2
