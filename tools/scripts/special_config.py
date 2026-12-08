import sys,os,json
import numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__)); import render_layers as R, uitext as U
def radio_names():
    names=[['아르네','시노','구미코'],['릴리','유니','가나데']]
    cols=[(24,94),(117,188),(210,262)]
    for lid,nm in ((12519,'chk-ov'),(12462,'chk-off'),(12491,'unchk-ov'),(12518,'unchk-off')):
        im=Image.open(f'ui_dump/config_cn/{lid}.png').convert('RGBA'); a=np.array(im); h=a.shape[0]
        glow=nm.endswith('ov')
        rows=[(0,h//2),(h//2,h)]
        for r,(y0,y1) in enumerate(rows):
            for c,(x0,x1) in enumerate(cols):
                a[y0:y1,x0:x1]=0
        out=Image.fromarray(a)
        for r,(y0,y1) in enumerate(rows):
            for c,(x0,x1) in enumerate(cols):
                t=R.glow_text((x1-x0,y1-y0),names[r][c],15,(70,131,174),(255,255,255) if glow else None,'bold','left',2,(y1-y0)/2)
                out.alpha_composite(t,(x0,y0))
        out.save(f'ui_ko/config_cn/{lid}.png')
if __name__=='__main__':
    radio_names()

def shortcut():
    im=Image.open('ui_dump/config_cn/13411.png').convert('RGBA')
    L=[(3,205,[(3,'타이틀로'),(33,'불러오기'),(63,'저장'),(93,'정보(버전)'),(185,'취소'),(268,'포커스 뒤로'),(378,'강제 건너뛰기')]),
       (635,835,[(3,'대사 기록'),(33,'자동'),(63,'건너뛰기'),(93,'설정'),(123,'음성 다시 듣기')]),
       (980,1181,[(145,'화면 모드 전환'),(231,'대사 기록'),(266,'다음 페이지'),(301,'진행/결정'),(341,'포커스 앞으로'),(378,'포커스 뒤로'),(426,'포커스 앞으로'),(456,'포커스 뒤로'),(486,'강제 건너뛰기')]),
       (614,815,[(486,'진행/결정')])]
    out=im
    for x0,x1,items in L:
        for y0,t in items:
            out,_=U.replace(out,(x0+10,y0+3,x1-10,y0+21),t,align='center',thr=60,size=13,color=(255,255,255),center_x=(x0+x1)/2)
    a=np.array(out)
    # 오른쪽 위 상자, 왼쪽 아래 상자: 안쪽을 흰색으로 지우고 다시 씀
    a[9:93,852:1175,:3]=255
    a[462:506,9:422,:3]=255
    out=Image.fromarray(a)
    from PIL import ImageDraw
    d=ImageDraw.Draw(out); f=U.font(12,'bold'); col=(10,30,60)
    rows=[21,39,57,75]
    left=['J:  일본어','E:  영어','C:  한국어','X:  본문/보조 문장 바꾸기']
    right=['Shift + J:  일본어 함께 표시','Shift + E:  영어 함께 표시','Shift + C:  한국어 함께 표시','Shift + N:  함께 표시 끄기']
    for y,s in zip(rows,left): d.text((866,y),s,font=f,fill=col,anchor='lm')
    for y,s in zip(rows,right): d.text((1004,y),s,font=f,fill=col,anchor='lm')
    for y,s in zip([468,482,496],['Alt + Enter : 화면 모드 전환','Shift + Quick save : 빠른 저장','Shift + Quick load : 빠른 불러오기']):
        d.text((13,y),s,font=f,fill=col,anchor='lm')
    out.save('ui_ko/config_cn/13411.png')

def touch():
    items={12900:('설정 화면 표시','세 손가락으로 톡 치면 설정 화면이 나옵니다.'),
           12899:('기능 버튼 표시','두 손가락으로 톡 치면 기능 버튼이 나옵니다.'),
           12898:('대사 기록 열기','위로 밀면 대사 기록이 열립니다.')}
    for lid,(title,cap) in items.items():
        im=Image.open(f'ui_dump/config_cn/{lid}.png').convert('RGBA')
        out,_=U.replace(im,(36,5,im.width-14,24),title,align='left',color=(255,255,255))
        a=np.array(out); a[278:,:]=0; out=Image.fromarray(a)
        W=im.width; t=R.glow_text((W,30),cap,13,(70,131,174),(255,255,255),'bold','center',W/2,15)
        out.alpha_composite(t,(0,279))
        out.save(f'ui_ko/config_cn/{lid}.png')

def file_edit():
    import shutil
    texts=['메모 추가','데이터 이동','데이터 복사','데이터 삭제']
    srcs={112:('file_edit_cn',112),113:('file_edit_cn',112),114:('file_edit_cn',114),117:('file_edit_cn',117),
          116:('file_edit_cn',116),115:('file_edit_cn',115),120:('file_edit_cn',120),119:('en_file_edit',141)}
    os.makedirs('ui_ko/file_edit_cn',exist_ok=True)
    for lid,(d,sid) in srcs.items():
        im=Image.open(f'ui_dump/{d}/{sid}.png').convert('RGBA')
        if lid==113:  # 손상된 레이어: 112(빨강 on)를 밝게 해서 대신
            a=np.array(im).astype(float); a[...,:3]=a[...,:3]*0.55+255*0.45; im=Image.fromarray(a.astype(np.uint8))
        w,h=im.size; o=1 if h==65 else 0
        pills=[(1+o,1+o,131+o,29+o),(137+o,1+o,267+o,29+o),(1+o,34+o,131+o,62+o),(137+o,34+o,267+o,62+o)]
        out=im
        for (x0,y0,x1,y1),t in zip(pills,texts):
            out,_=U.replace(out,(x0+12,y0+5,x1-12,y1-4),t,align='center',center_x=(x0+x1)/2,size=15,thr=45)
        if lid==113: out=out.crop((1,1,269,64))  # 원래 113 레이어는 268x63 (112보다 1px 안쪽)
        out.save(f'ui_ko/file_edit_cn/{lid}.png')
