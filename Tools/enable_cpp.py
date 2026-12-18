"""Run after installing Visual Studio 2022 (Game development with C++):
   python Tools/enable_cpp.py  -> writes the Modules section into LaGola.uproject, then right-click LaGola.uproject > Generate Visual Studio project files, open and Build."""
import json, os
p = os.path.join(os.path.dirname(__file__), "..", "LaGola.uproject")
d = json.load(open(p))
d["Modules"] = [{"Name": "LaGola", "Type": "Runtime", "LoadingPhase": "Default", "AdditionalDependencies": ["Engine", "EnhancedInput"]}]
d["Plugins"] = [x for x in d.get("Plugins", []) if x["Name"] != "PCG"] + [{"Name": "PCG", "Enabled": True}]
json.dump(d, open(p, "w"), indent="\t"); print("C++ module enabled")
