@echo off
cd /d "%~dp0"
"%SystemRoot%\Microsoft.NET\Framework\v4.0.30319\csc.exe" /nologo /out:core.exe /resource:silver.lua,silver.lua IsaacCoop.cs || exit /b 1
.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --distpath release --windowed --name IsaacCoop-win64 --icon assets\icon.ico --add-data "assets\icon.ico;assets" --add-binary "core.exe;." gui.py
