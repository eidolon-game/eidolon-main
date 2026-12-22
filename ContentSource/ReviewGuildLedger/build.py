"""Build both sides of the comparison in a fresh directory outside the checkout."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys

here=Path(__file__).resolve().parent
root=here.parents[1]
src=root/'Studio/Tools/recovery/guild-ledger'
dest=Path(sys.argv[1]).resolve()
if root==dest or root in dest.parents:
    raise ValueError("Use an external directory")
for filename,expected in [('make.py','d93cea4d1ea3f31a795339d4b29510414feed207e7d311d591f393cd786927bb'),
                          ('atlas.py','de216f81db92ab4cfbcfd513a8aa611cbdabb29ab2b689b238076c50827e2731')]:
    if hashlib.sha256((src/filename).read_bytes()).hexdigest()!=expected:
        raise ValueError('Wrong reference source')

for folder,scripts,model,binary,label in [
    ('A',src,'make.py','SM_Guild_Ledger_S05.glb','Reference.glb'),
    ('B',here,'ledger.py','GuildLedger.glb','GuildLedger.glb')]:
    work=dest/folder
    work.mkdir(parents=True,exist_ok=False)
    subprocess.run([sys.executable,'-B',scripts/'atlas.py'],cwd=work,check=True)
    subprocess.run(['blender','-b','--factory-startup','--disable-autoexec','-t','1',
                    '--python-exit-code','1','-P',scripts/model],cwd=work,check=True)
    shutil.copyfile(work/'export'/binary,dest/label)
    print(label,hashlib.sha256((dest/label).read_bytes()).hexdigest())
