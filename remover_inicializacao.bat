@echo off
echo ==============================================
echo Desinstalando inicializacao automatica do RGB...
echo ==============================================
del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\RGBControl.vbs" /q
echo.
echo Pronto! O servidor nao vai mais iniciar sozinho com o Windows.
echo Se quiser apagar tudo, voce ja pode apagar a pasta RGBControl inteira.
echo.
pause
