# ANZ to RentHQ OFX Converter

Convert ANZ Excel statements (`.xlsx` or `.xls`) to OFX files for RentHQ.

## Install on Windows

Install [Python 3.12](https://www.python.org/downloads/windows/) with Tcl/Tk support
and [Git for Windows](https://git-scm.com/download/win). Make sure the installer
adds Python to your PATH.

1. Open PowerShell and clone the repository. If you already have the project,
   open PowerShell in its root folder and skip to step 2.

   ```powershell
   git clone https://github.com/KarlGilden/ExcelOFXConverter.git
   cd ExcelOFXConverter
   ```

2. Create a virtual environment and install the dependencies.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

   If an existing environment reports `No module named pip`, run
   `.\.venv\Scripts\python.exe -m ensurepip --upgrade` and retry the install command.

## Run the converter

From the project folder, run this command each time you want to open the app.

```powershell
.\.venv\Scripts\python.exe ofx_converter.py
```

CustomTkinter is the default interface. To use the classic Tkinter interface
with the same controls, run the following command.

```powershell
.\.venv\Scripts\python.exe ofx_converter.py --ui tkinter
```

Click **Upload Excel file** or drop one ANZ workbook into the dashed area.
Select **Convert to OFX** to save the OFX file beside the workbook with the
same base name. Click **Show in folder** to reveal the OFX file in Explorer.
Use **Upload another file** to select a different workbook.
All processing happens locally.

## Build a Windows application folder (optional)

After installation, run these commands from the project folder.

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
.\.venv\Scripts\python.exe -m PyInstaller --onedir --windowed --collect-all tkinterdnd2 ofx_converter.py
```

Double-click `dist\ofx_converter\ofx_converter.exe` to launch the app.
Keep the entire `dist\ofx_converter` folder together when moving or sharing it.
For quick access, create a desktop shortcut to the executable.
