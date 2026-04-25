@echo off
setlocal

set "APP_NAME=Pluronium Sound Boarder"
set "TARGET_DIR=%LocalAppData%\%APP_NAME%"
set "PAYLOAD=%~dp0pluronium_payload.zip"

if not exist "%PAYLOAD%" (
    echo Payload archive not found: %PAYLOAD%
    exit /b 1
)

if not exist "%TARGET_DIR%" mkdir "%TARGET_DIR%"

powershell -NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -LiteralPath '%PAYLOAD%' -DestinationPath '%TARGET_DIR%' -Force"
if errorlevel 1 (
    echo Failed to extract application files.
    exit /b 1
)

set "EXE_PATH=%TARGET_DIR%\Pluronium Sound Boarder.exe"
if not exist "%EXE_PATH%" (
    echo Installed executable not found: %EXE_PATH%
    exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop') + '\\Pluronium Sound Boarder.lnk'); $s.TargetPath='%EXE_PATH%'; $s.WorkingDirectory='%TARGET_DIR%'; $s.IconLocation='%EXE_PATH%,0'; $s.Save()"

start "" "%EXE_PATH%"
exit /b 0
