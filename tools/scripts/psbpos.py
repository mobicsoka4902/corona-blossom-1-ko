# PSB 트리에서 값의 파일 위치 찾기 (제자리 수정용)
def dict_items(x,p):
    assert x.d[p]==0x21
    nm,q=x.arr(p+1); offs,base=x.arr(q)
    return {x.names[n]:base+o for n,o in zip(nm,offs)}
def list_items(x,p):
    assert x.d[p]==0x20
    offs,base=x.arr(p+1); return [base+o for o in offs]
def all_value_refs(x,p,acc,depth=0):
    """모든 컨테이너 자식 위치 수집 (공유 값 확인용)"""
    t=x.d[p]
    if t==0x20:
        for c in list_items(x,p): acc.append(c); all_value_refs(x,c,acc,depth+1)
    elif t==0x21:
        for c in dict_items(x,p).values(): acc.append(c); all_value_refs(x,c,acc,depth+1)
    return acc
def layer_value_pos(x,layer_id,key):
    root=dict_items(x,x.o_entries)
    for lp in list_items(x,root['layers']):
        try: it=dict_items(x,lp)
        except Exception: continue
        if x.val(it['layer_id'])==layer_id: return it[key]
    raise KeyError(layer_id)
