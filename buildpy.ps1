# build.ps1
$ErrorActionPreference = "Stop"
Set-Location backend
$env:BINARY_NAME="selv-backend";
.venv\Scripts\python.exe -m PyInstaller main.spec --distpath ../src-tauri/binaries
Set-Location ..