@echo off
rem Joins a BlueWake co-op session with your own save. Run this once per player;
rem two players on one PC just run it twice, in two windows.
rem
rem   JOIN_COOP.bat                  joins a server on this PC
rem   JOIN_COOP.bat 192.168.1.20     joins that PC's server
rem   JOIN_COOP.bat 192.168.1.20 27800   ... on a port the host chose
rem
rem The server gives out whichever player slot is free and remembers yours if
rem you drop out and come back. When all four are taken it says so and this
rem window closes without starting the game.
setlocal
if not exist "%~dp0BlueWake.exe" (
    echo BlueWake.exe is not next to this script. Run it from the extracted
    echo BlueWake folder.
    pause
    exit /b 3
)

set "BLUEWAKE_COOP_ADDRESS=%~1"
if "%BLUEWAKE_COOP_ADDRESS%"=="" set "BLUEWAKE_COOP_ADDRESS=127.0.0.1"
if not "%~2"=="" set "BLUEWAKE_COOP_PORT=%~2"

rem Uncomment to record why a pickup or a reward did not go through
rem (docs/COOP.md explains what the lines mean).
rem set BLUEWAKE_COOP_TRACE=1

rem Uncomment to shorten the hitch when you open a chest. Off by default; it
rem raises how often this player talks to the server, which has not been
rem measured across a real network. Try it on one player and not the other.
rem set BLUEWAKE_COOP_FAST_CLAIM=1

echo Joining %BLUEWAKE_COOP_ADDRESS% ...
"%~dp0BlueWake.exe"
if not "%ERRORLEVEL%"=="0" (
    echo.
    echo BlueWake stopped with exit code %ERRORLEVEL%.
    pause
)
