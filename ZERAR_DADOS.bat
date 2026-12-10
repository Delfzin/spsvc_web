@echo off
REM Apaga o banco e as fotos de TESTE (dados inventados). O sistema precisa estar fechado.
echo Isto apaga TODOS os dados de teste do SPSVC.
pause
if exist "%LOCALAPPDATA%\spsvc_teste" rmdir /s /q "%LOCALAPPDATA%\spsvc_teste"
if exist "C:\spsvc_teste" rmdir /s /q "C:\spsvc_teste"
echo Pronto. Rode o INICIAR.bat para comecar do zero.
pause
