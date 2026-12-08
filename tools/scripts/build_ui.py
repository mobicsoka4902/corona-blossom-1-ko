# UI 그림 파일들 빌드 → build/ui/<이름> (암호문) + build/ui/manifest.json
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import extract, krcrypt, pimg_build as B, psb as P, tlg5
import numpy as np
from PIL import Image
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
K = json.load(open('ui_src/keys.json'))
PIMG = {  # ui_ko 폴더 → (patch.xp3 안 이름, 평문, 덤프 폴더)
 'backlog': 'backlog.pimg', 'config_cn': 'config_cn.pimg', 'config_jp': 'config_jp.pimg', 'dialog_cn': 'dialog_cn.pimg',
 'en_config': 'config.pimg', 'extra': 'extra.pimg', 'file_common_cn': 'file_common_cn.pimg', 'file_edit_cn': 'file_edit_cn.pimg',
 'information': 'information.pimg', 'langselect': 'langselect.pimg', 'title': 'title.pimg'}
WIDEN = {'config_cn': {13334: 72, 13330: 72}}
def run():
    f, ents, names = extract.open_arc('v1/patch.xp3')
    by = {names.get(e['adler'], ''): e for e in ents}
    os.makedirs('build/ui', exist_ok=True); man = {}
    for d, nm in PIMG.items():
        if os.environ.get('ONLYPIMG') and nm not in os.environ['ONLYPIMG'].split(','): continue
        k = K[nm]; e = by[nm]; assert e['adler'] == k['h']
        raw = extract.rawdata(f, e)
        plain = open(f'ui_src/{nm}', 'rb').read()
        dec = krcrypt.apply(raw, k['h'], k['kh'], k['kb'])
        special = [i for i in range(len(raw)) if dec[i] != plain[i]]
        repl, ids = B.load_repl(f'ui_dump/{d}', f'ui_ko/{d}')
        if os.environ.get('EMPTYREPL'): repl, ids = {}, {}
        out, info = B.build(raw, plain, k['kh'], k['kb'], k['h'], repl, WIDEN.get(d))
        open(f'build/ui/{nm}', 'wb').write(out)
        man[nm] = dict(h=k['h'], dir=d, special_fixed=special, **{kk: v for kk, v in info.items() if kk != 'changed'}, changed=info['changed'], ids=ids)
        print(nm, 'repl', len(repl), 'size', len(raw), '->', len(out), 'changed', info['changed'], 'special', special)
    json.dump(man, open('build/ui/manifest.json', 'w'), indent=0)
if __name__ == '__main__': run()
