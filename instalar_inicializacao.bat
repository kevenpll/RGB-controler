@echo off
echo ==============================================
echo   Instalando e Otimizando Inicializacao RGB
echo ==============================================

set "PROJ_DIR=%~dp0"
set "PROJ_DIR=%PROJ_DIR:~0,-1%"
set "VBS_PATH=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\RGBControl.vbs"

echo Criando script de inicializacao em:
echo %VBS_PATH%

(
echo Set WshShell = CreateObject^("WScript.Shell"^)
echo WshShell.CurrentDirectory = "%PROJ_DIR%"
echo WshShell.Run "pythonw.exe app.py", 0, False
) > "%VBS_PATH%"

echo.
echo Removendo atraso padrao de inicializacao do Windows (StartupDelay)...
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Serialize" /v StartupDelayInMSec /t REG_DWORD /d 0 /f >nul 2>&1

echo.
echo ==============================================
echo   Sucesso! RGBControl configurado!
echo   - Inicializacao automatica criada.
echo   - Atraso do Windows desativado (0ms).
echo ==============================================
echo.
pause
