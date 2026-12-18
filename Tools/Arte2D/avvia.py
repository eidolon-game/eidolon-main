# Avvia ComfyUI (main.py) scrivendo ogni 120 s lo stack dei thread in D:\ComfyUI_Gola\stack.log (diagnosi blocchi).
import faulthandler, sys, os, runpy
f = open(r"D:\ComfyUI_Gola\stack.log", "w")
faulthandler.dump_traceback_later(120, repeat=True, file=f)
os.chdir(r"D:\ComfyUI_Gola\ComfyUI")
sys.path.insert(0, os.getcwd())
sys.argv = ["main.py"] + sys.argv[1:]
runpy.run_path("main.py", run_name="__main__")
