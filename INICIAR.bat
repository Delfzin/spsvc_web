@echo off
REM ==========================================================
REM  SPSVC - versao de TESTE. De dois cliques neste arquivo.
REM  Na 1a vez baixa o Python (15 MB) e as bibliotecas (~100 MB).
REM  Tudo fica dentro da pasta "local" e "dados_local". Nada e
REM  instalado no Windows. Para desinstalar, apague essas pastas.
REM ==========================================================
cd /d "%~dp0"
title SPSVC (teste local)
set PY=%~dp0local\python\tools\python.exe

if exist "%PY%" goto temos_python
echo Baixando o Python 3.12 (so na primeira vez)...
mkdir local 2>nul
curl -L --fail -o local\python.zip https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg
if errorlevel 1 goto erro_download
mkdir local\python 2>nul
tar -xf local\python.zip -C local\python
if errorlevel 1 goto erro_download
del local\python.zip

:temos_python
if exist local\instalado-v2.ok goto rodar
echo Instalando as bibliotecas (so na primeira vez, pode levar alguns minutos)...
"%PY%" -m pip install --disable-pip-version-check -q -r requirements-local.txt
if errorlevel 1 goto erro_pip
echo ok> local\instalado-v2.ok

:rodar
"%PY%" rodar_local.py
echo.
echo O sistema parou. Se apareceu erro acima, tire um print e mande para a equipe.
pause
exit /b

:erro_download
echo.
echo ERRO: nao consegui baixar o Python. Confira a internet (ou o proxy da empresa) e tente de novo.
pause
exit /b 1

:erro_pip
echo.
echo ERRO ao instalar as bibliotecas. Confira a internet e rode o INICIAR.bat de novo.
pause
exit /b 1
