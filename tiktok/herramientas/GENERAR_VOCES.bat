@echo off
title Generando voces TikTok - NO CERRAR
set "DST=%USERPROFILE%\Downloads\Videos\TikTok_Virales"
if not exist "%DST%\voz" mkdir "%DST%\voz"
cd /d "%USERPROFILE%\Downloads\ChatterboxVoz"
venv\Scripts\python.exe narrar.py "%DST%\guiones_voz.json" "%DST%\voz\voz"
echo LISTO > "%DST%\voz\LISTO.txt"
echo.
echo === VOCES LISTAS, ya puedes cerrar ===
pause
