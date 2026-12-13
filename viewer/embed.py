"""Pack models/*.json (from viewer_build.py, converted) and three.js into one self-contained index.html.
Usage: python embed.py <models_dir> <three_package_dir>"""
import json, base64, sys, numpy as np
md, tp = sys.argv[1], sys.argv[2]
man = json.load(open(f'{md}/manifest.json'))
for m in man:
    d = json.load(open(f"{md}/{m['id']}.json"))
    p = np.frombuffer(base64.b64decode(d['p']), np.float32).reshape(-1, 3); i = np.frombuffer(base64.b64decode(d['i']), np.uint32)
    lo = p.min(0); sc = p.max(0) - lo; sc[sc == 0] = 1
    q = np.round((p - lo) / sc * 65535).astype(np.uint16)
    m.update(lo=lo.tolist(), sc=sc.tolist(), i32=bool(len(p) >= 65536),
             p=base64.b64encode(q.tobytes()).decode(),
             i=base64.b64encode((i if len(p) >= 65536 else i.astype(np.uint16)).tobytes()).decode())
s = open('template.html').read()
three = open(f'{tp}/build/three.min.js').read(); orb = open(f'{tp}/examples/js/controls/OrbitControls.js').read()
s = s.replace('@@THREE@@', f'<script>{three}</script>\n<script>{orb}</script>').replace(
    '@@MODELS@@', '<script type="application/json" id="models">' + json.dumps(man, separators=(',', ':')) + '</script>')
open('index.html', 'w').write(s)
