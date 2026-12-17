@echo off
rem BlueWake co-op profiling launcher. Joins a session exactly as
rem JOIN_COOP.bat does, with every opt-in client profiler turned on, so one run
rem yields the three per-second lines needed to localise two-client FPS cost.
rem
rem   PLAYER_PROFILE_ALL.bat                 profiles against a server on this PC
rem   PLAYER_PROFILE_ALL.bat 192.168.1.20    ... against that PC
rem   PLAYER_PROFILE_ALL.bat 192.168.1.20 27800   ... on that port
rem
rem Run it for one player and plain JOIN_COOP.bat for the other to compare the
rem two, or for both to see where each one's frame time goes. Joining takes no
rem player number, so there is no slot argument.
setlocal
if not exist "%~dp0JOIN_COOP.bat" (
    echo JOIN_COOP.bat not found next to this script. Drop this launcher into
    echo the extracted BlueWake folder that contains JOIN_COOP.bat.
    pause
    exit /b 3
)
set BLUEWAKE_COOP_PROFILE_TICK=1
set BLUEWAKE_COOP_PROFILE_EXCHANGE=1
set BLUEWAKE_COOP_PROFILE_ACTOR_INDEX=1
call "%~dp0JOIN_COOP.bat" %1 %2
