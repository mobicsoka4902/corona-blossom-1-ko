import sys,os,re
sys.path.insert(0,os.path.dirname(__file__)); import psb as P
def collect(d):
    x,r=P.lenient_root(d)
    refs={}  # idx -> set of roles
    def walk(v,path):
        if isinstance(v,dict):
            if '_s' in v:
                refs.setdefault(v['_s'],set()).add(path); return
            for k,w in v.items(): walk(w,path+'/'+k)
        elif isinstance(v,list):
            for i,w in enumerate(v): walk(w,path+'/#')
    # mark CN slot specially
    if isinstance(r,dict):
        for si,sc in enumerate(r.get('scenes') or []):
            if not isinstance(sc,dict): continue
            for ti,t in enumerate(sc.get('texts') or []):
                if isinstance(t,list) and len(t)>2 and isinstance(t[2],list):
                    for li,l in enumerate(t[2]):
                        if isinstance(l,list):
                            for ei,s in enumerate(l):
                                if isinstance(s,dict) and '_s' in s:
                                    refs.setdefault(s['_s'],set()).add(('CN' if li==2 else ('JP' if li==0 else 'EN'))+('name' if ei==0 else 'text'))
                    t2=list(t); t2[2]=None; walk(t2,'text')
                else: walk(t,'text?')
            sc2={k:v for k,v in sc.items() if k!='texts'}; walk(sc2,'scene')
        r2={k:v for k,v in r.items() if k!='scenes'}; walk(r2,'root')
    return x,r,refs
