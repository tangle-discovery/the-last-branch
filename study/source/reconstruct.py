"""Reproduce the numerical surface from the cached public pack, no network."""
from pathlib import Path
import hashlib,json
from parent import expand
from cast import bell
import numpy as np
here=Path(__file__).resolve().parent
dest=here.parent/'review'
dest.mkdir(exist_ok=True)
p=json.loads((here/'assembly.json').read_text())
a=expand(p)
assert hashlib.sha256(a['xyz'].tobytes()+a['tri'].tobytes()).hexdigest()==p['parent']
np.savez(dest/'engine.npz',**a)
np.savez(dest/'bell.npz',**bell(a))
# The parent view stays unchanged as the numerical groove geometry varies.
p['geometry']=hashlib.sha256((here/'geometry.json').read_bytes()).hexdigest()
(here/'assembly.json').write_text(json.dumps(p,separators=(',',':')))
