# build/patch3.xp3 되읽기 검증: 아카이브에서 다시 꺼내 복호화 → 대사/이름/UI가 번역본과 같은지, 일본어·영어 칸은 그대로인지
import sys, os, json, re, hashlib
sys.path.insert(0, os.path.dirname(__file__))
import extract, krcrypt, scnrefs, kstext
os.chdir(os.path.join(os.path.dirname(__file__), '..'))
rows = json.load(open('v1_rows.json')); meta = json.load(open('v1_final_scn.json'))
gl = json.load(open('tr/glossary.json')); names_ko = {**gl['cn_names'], **gl['jp_names']}
f, ents, names = extract.open_arc('build/patch3.xp3')
byname = {names[e['adler']]: e for e in ents}
CODE = re.compile(r'%D\$vl\d+;')
report = {}; total_bad = 0
for name in sorted(meta):
    m = meta[name]; e = byname[name]
    raw = extract.rawdata(f, e)
    dec = bytes(krcrypt.apply(raw, e['adler'], m['kh'], m['kb']))
    if m.get('hdrfix'):
        dec = bytearray(dec); dec[0] = ord('P'); dec = bytes(dec)
    x, r, refs = scnrefs.collect(dec)
    S = lambda v: x.strings[v['_s']] if isinstance(v, dict) else None
    base = name.split('.')[0]
    ko = {int(l.split('\t', 1)[0]): l.rstrip('\n').split('\t', 1)[1] for l in open(f'tr/ko/{base}.tsv', encoding='utf-8') if l.strip()}
    bad = []; jpbad = 0; enbad = 0; namebad = 0
    for i, row in enumerate(rows[name]):
        t = r['scenes'][row['s']]['texts'][row['t']]
        cn = t[2][2]; jp = t[2][0]; en = t[2][1]
        want_ko = row['jp'] if (row['jp'] == row['cn'] and re.sub(r'[。．.？?！!\s]', '', ko[i]) == re.sub(r'[。．.？?！!\s]', '', row['jp'])) else ko[i]
        if S(cn[1]) != want_ko: bad.append(i)
        for extra in cn[2:]:
            if isinstance(extra, dict) and S(extra) != CODE.sub('', want_ko): bad.append(('backlog', i)); break
        if S(jp[1]) != row['jp']: jpbad += 1; report.setdefault('_jp', []).append((name, i, row['jp'], S(jp[1])))
        if row.get('en') is not None and isinstance(en, list) and S(en[1]) != row['en']: enbad += 1
        if isinstance(cn[0], dict):
            want = names_ko.get(row['jpn']) or names_ko.get(row['cnn'])
            if want and S(cn[0]) != want: namebad += 1
    report[name] = dict(lines=len(rows[name]), bad=bad[:10], nbad=len(bad), jp_changed=jpbad, en_changed=enbad, name_bad=namebad, parse_err=len(x.errors))
    total_bad += len(bad) + jpbad + enbad + namebad
    print(name, report[name])
# UI 파일
uo = json.load(open('ui_orig.json')); donors = {d[1]: d for d in json.load(open('donors.json'))}
for name, src in [('embfontlist.tjs', None), ('syslangtext_cn.ini', 'tr/ui/syslangtext_cn.ini'), ('help_conf_cn.txt', 'tr/ui/help_conf_cn.txt'),
                  ('help_file_cn.txt', 'tr/ui/help_file_cn.txt'), ('help_voice_cn.txt', 'tr/ui/help_voice_cn.txt')]:
    e = byname[name]; raw = extract.rawdata(f, e); h = e['adler']
    if h in donors: kh, kb = donors[h][2], donors[h][3]
    else: kh = kb = uo[name]['info'][1]
    d = bytes(krcrypt.apply(raw, h, kh, kb))
    t = d[2:].decode('utf-16-le') if d[:2] == b'\xff\xfe' else d[3:].decode('utf-8')
    ok = (t == open(src, encoding='utf-8', newline='').read()) if src else ('NanumGothic.ttf' in t)
    total_bad += 0 if ok else 1
    print(name, 'OK' if ok else 'MISMATCH', hex(h))
e = byname['NanumGothic.ttf']; raw = extract.rawdata(f, e); d = donors[e['adler']]
ttf = bytes(krcrypt.apply(raw, e['adler'], d[2], d[3]))
same = hashlib.md5(ttf).hexdigest() == hashlib.md5(open('/usr/share/fonts/truetype/nanum/NanumGothic.ttf', 'rb').read()).hexdigest()
total_bad += 0 if same else 1
print('NanumGothic.ttf', 'OK' if same else 'MISMATCH')
print('TOTAL_PROBLEMS', total_bad)
json.dump(report, open('build/verify_report.json', 'w'), ensure_ascii=False, indent=1)
