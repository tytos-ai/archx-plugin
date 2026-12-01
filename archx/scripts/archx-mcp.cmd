@echo off
rem Starts the ArchX plugin MCP connection on Windows: finds the highest installed ArchX release and relays with its bundled Python.
rem No parenthesised blocks: user profile folders may contain brackets such as C:\Users\Name (Buero).
setlocal
set "app=%ARCHX_APP%"
if defined app goto :have_app
set "root=%LOCALAPPDATA%\ArchiGPT"
if not exist "%root%" goto :no_app
set "b1=-1"
set "b2=-1"
set "b3=-1"
for /f "delims=" %%D in ('dir /b /ad "%root%\app-*" 2^>nul') do call :consider "%%D"
if defined app goto :have_app
if exist "%root%\ArchiGPT.exe" set "app=%root%\ArchiGPT.exe"
:have_app
if not defined app goto :no_app
if not exist "%app%" goto :no_app
for %%F in ("%app%") do set "appdir=%%~dpF"
set "python=%appdir%resources\document-runtime\python\python.exe"
if not exist "%python%" goto :incomplete
set "ARCHX_APP=%app%"
"%python%" -I -B -X utf8 "%~dp0archx_mcp_relay.py" %*
exit /b %ERRORLEVEL%

:consider
set "cand=%~1"
if not exist "%root%\%cand%\ArchiGPT.exe" goto :eof
if not exist "%root%\%cand%\resources\document-runtime\python\python.exe" goto :eof
set "ver=%cand:app-=%"
set "v1=0"
set "v2=0"
set "v3=0"
for /f "tokens=1,2,3 delims=.-" %%A in ("%ver%") do call :parse_ver "%%A" "%%B" "%%C"
if not defined app goto :take_cand
if %v1% gtr %b1% goto :take_cand
if %v1% lss %b1% goto :eof
if %v2% gtr %b2% goto :take_cand
if %v2% lss %b2% goto :eof
if %v3% gtr %b3% goto :take_cand
goto :eof

:parse_ver
call :num v1 "%~1"
call :num v2 "%~2"
call :num v3 "%~3"
goto :eof

:num
set "raw=%~2"
for /f "tokens=* delims=0" %%N in ("%raw%") do set "raw=%%N"
if not defined raw set "raw=0"
set /a "%~1=%raw%" 2>nul
goto :eof

:take_cand
set "app=%root%\%cand%\ArchiGPT.exe"
set "b1=%v1%"
set "b2=%v2%"
set "b3=%v3%"
goto :eof

:no_app
echo ArchX: Keine installierte ArchX-App gefunden. Installieren Sie ArchX von architekten.frontierx.ch. 1>&2
exit /b 1

:incomplete
echo ArchX: Die ArchX-Installation unter %app% ist unvollstaendig. Installieren Sie ArchX erneut. 1>&2
exit /b 1
