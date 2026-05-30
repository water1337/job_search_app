@echo off
echo Building Automated Job Search App...

pyinstaller --noconfirm --onefile --windowed --collect-all customtkinter --collect-all playwright main.py

echo Build complete!
pause
