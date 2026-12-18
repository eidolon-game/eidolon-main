# Variabili comuni per TRELLIS 2 (immagine -> 3D) installato in D:\Trellis2_Gola: tutto su D:, niente cache su C:
# Uso: . D:\LaGola\Tools\Arte2D\trellis2_env.ps1
$T2 = "D:\Trellis2_Gola"
$env:UV_CACHE_DIR = "$T2\cache\uv"
$env:UV_PYTHON_INSTALL_DIR = "$T2\python"
$env:PIP_CACHE_DIR = "$T2\cache\pip"
$env:HF_HOME = "$T2\cache\hf"
$env:TORCH_HOME = "$T2\cache\torch"
$env:TEMP = "$T2\tmp"; $env:TMP = "$T2\tmp"
$env:PATH = "D:\Programmi\uv\bin;D:\Programmi\Git\cmd;$env:PATH"
$env:PYTHONIOENCODING = "utf-8"
New-Item -ItemType Directory -Force "$T2\tmp", "$T2\cache" | Out-Null
$PY = "$T2\venv\Scripts\python.exe"
