param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Args
)

$pythonPath = Join-Path $PSScriptRoot "core\.venv_req\Scripts\python.exe"
$entryPath = Join-Path $PSScriptRoot "black_recon.py"

if (-not (Test-Path $pythonPath)) {
    Write-Error "Python executable not found at $pythonPath"
    exit 1
}

& $pythonPath $entryPath @Args
