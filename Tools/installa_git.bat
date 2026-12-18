@echo off
set LOG=%~dp0installa_git.log
set EXE=D:\Programmi\Git-2.56.0.4-64-bit.exe
set SHA=4961a4a8cc778d8b6e00a5819e5fe4d078b754555aff7aedc2d77a5d74c2de80
if not exist "D:\Programmi" mkdir "D:\Programmi"
echo INIZIO %date% %time% > "%LOG%"
curl.exe -fL --retry 3 -o "%EXE%" https://github.com/git-for-windows/git/releases/download/v2.56.0.windows.4/Git-2.56.0.4-64-bit.exe >> "%LOG%" 2>&1
if errorlevel 1 (
  echo GITHUB KO, provo il mirror >> "%LOG%"
  curl.exe -fL --retry 3 -o "%EXE%" https://registry.npmmirror.com/-/binary/git-for-windows/v2.56.0.windows.4/Git-2.56.0.4-64-bit.exe >> "%LOG%" 2>&1
)
certutil -hashfile "%EXE%" SHA256 | findstr /i "%SHA%" >> "%LOG%"
if errorlevel 1 (
  echo HASH SBAGLIATO, non installo >> "%LOG%"
  del "%EXE%"
  goto fine
)
echo HASH OK, installo >> "%LOG%"
"%EXE%" /VERYSILENT /NORESTART /NOCANCEL /SP- /CURRENTUSER /DIR="D:\Programmi\Git" >> "%LOG%" 2>&1
echo CODICE %errorlevel% >> "%LOG%"
"D:\Programmi\Git\cmd\git.exe" --version >> "%LOG%" 2>&1
:fine
echo FINE %date% %time% >> "%LOG%"
