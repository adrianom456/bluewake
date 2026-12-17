@echo off
rem Starts the BlueWake co-op server in this folder. Leave the window open for
rem as long as people are playing; closing it ends the session.
rem
rem Players join with JOIN_COOP.bat and one of the addresses this prints. There
rem is nothing for them to copy: no session token, no player number.
rem
rem Pass a port as the first argument to use one other than the default.
setlocal
if not exist "%~dp0BlueWakeServer.exe" (
    echo BlueWakeServer.exe is not next to this script. Run it from the
    echo extracted BlueWake folder that holds BlueWake.exe.
    pause
    exit /b 3
)
"%~dp0BlueWakeServer.exe" %1
rem The server only returns when it stops, so hold the window open to show why.
echo.
echo The server has stopped (exit code %ERRORLEVEL%).
pause
