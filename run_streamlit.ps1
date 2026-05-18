$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

$python = "C:\Users\eyjun\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
  $python = "python"
}

& $python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
