"""Assemble a fresh, closed set of static assets under _site."""
from pathlib import Path
from hashlib import sha256
import re
import subprocess
import sys

original = 'fd0f3c82815266924d65b6ac470063e690fdefedca23ec67541cdd8b51ab1836'
assets = 'index.html style.css entry.js game.js world.js actors.js render.js three.module.min.js three.core.min.js three-license.txt basalt.bin ashlar.bin cobbles.bin oak.bin'.split()

def read(path):
    p = Path(path)
    if not p.is_file() or p.is_symlink() or p.resolve() != Path.cwd() / p:
        raise ValueError(path)
    return p.read_bytes()

def basic(html):
    # Only the new /basic/ entry gains a link. No changes to the game script or the root.
    before = '<button class="flat" id="help">'
    after = '<span data-t="help">Comandi</span></button>'
    css = """
#choices{display:flex;gap:16px;align-items:center;margin-top:2vh}
#choices .flat{display:flex;align-items:center;margin:0;text-decoration:none}
#choices a{color:var(--gold)}
#choices a:focus-visible{outline:2px solid white;outline-offset:3px}
@media(max-height:540px){#choices{margin-top:1vh}}
@media(max-width:520px){#choices .flat{font-size:11px;letter-spacing:.1em}}
"""
    for t in (before,after,'</style>'):
        if html.count(t) != 1:
            raise ValueError(t)
    return html.replace('</style>',css+'</style>').replace(before,'<div id="choices">'+before).replace(
        after,after+'<a id="ultra" class="flat" href="../ultra/">Ultra 3D</a></div>').encode()

root = read('index.html')
if sha256(root).hexdigest() != original:
    raise ValueError('Unreviewed 2D bundle')
site = {'index.html':root, 'basic/index.html':basic(root.decode())}
for name in assets:
    key = 'ultra/'+name
    site[key]=read(key)
    if name.endswith('.js'):
        subprocess.run(['node','--input-type=module','--check'],input=site[key],check=True)
    if name.endswith('.bin') and len(site[key]) != 512**2:
        raise ValueError(key)
for key in ['index.html','basic/index.html']:
    assert site[key].count(b'data:image/webp;base64,') == 3
    scripts = re.findall(b'<script>(.*?)</script>', site[key], re.S)
    assert scripts
    for script in scripts:
        subprocess.run(['node','--check'],input=script,check=True)
if sum(len(site['ultra/'+k]) for k in assets)>1900000:
    raise ValueError('Ultra exceeds the byte budget')
manifest = ''.join(f'{sha256(data).hexdigest()}  {name}\n' for name,data in sorted(site.items()))
if sys.argv[1:]==['--print']:
    print(manifest,end='')
    sys.exit()
if manifest.encode()!=read('SHA256SUMS'):
    raise ValueError('Unexpected build. Review files against SHA256SUMS')
out = Path(sys.argv[1]) if len(sys.argv)==2 else Path('_site')
out.mkdir()
for name,data in site.items():
    path = out / name
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(data)
print(f'{len(site)} verified files, {sum(map(len,site.values()))} bytes')
