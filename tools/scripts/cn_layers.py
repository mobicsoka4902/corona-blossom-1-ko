import json,sys
def cn_ids(d):
    L=json.load(open(f'ui_dump/{d}/layers.json'))['layers']
    byid={l['layer_id']:l for l in L if l.get('layer_id',-1)!=-1}
    def under_cn(l):
        seen=0
        while True:
            if l.get('name','').lower() in ('cn',) or l.get('name','').endswith('_cn'): return True
            g=l.get('group_layer_id')
            if g is None or g not in byid or seen>20: return False
            l=byid[g]; seen+=1
    return [l['layer_id'] for l in L if 'png' in l and under_cn(l)]
if __name__=='__main__':
    for d in sys.argv[1:]:
        ids=cn_ids(d); print(d,len(ids),ids[:50])
