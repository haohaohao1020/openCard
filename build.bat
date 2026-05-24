@echo off
echo Building Memory Card Game...

pyinstaller --onefile --windowed --name "记忆翻牌游戏" --icon=NONE main.py

echo Build complete!
echo Executable is located in the 'dist' folder.
pause
