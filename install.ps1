# Thin wrapper for Windows PowerShell (not tested on Windows by the author; use --dry-run first)
# Usage: .\install.ps1 --stacks react,nextjs --tools agents,claude --instructions --target C:\path\app
$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$py = (Get-Command py -ErrorAction SilentlyContinue)
if ($py) { & py -3 "$dir\scripts\install.py" @args }
else {
  $py = (Get-Command python -ErrorAction SilentlyContinue)
  if (-not $py) { Write-Error "Python 3 is required: https://www.python.org/downloads/"; exit 1 }
  & python "$dir\scripts\install.py" @args
}
