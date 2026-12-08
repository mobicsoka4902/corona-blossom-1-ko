import sys,os
import numpy as np
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__)); import uitext as U, render_layers as R
ECS={'ecs100_cn':[((32,32,806,75),'좋아, 축하 파티를 앞당겨서 하자, 유니!'),((462,613,786,75),'전부 액체 식품이어도 괜찮다면 바로 준비할게요?')],
     'ecs101_cn':[((32,32,896,75),'으ー……돌봐 준다고는 했지만……뭘 먹는 거지……'),((672,613,576,75),'아, 그거구나.')],
     'ecs102_cn':[((32,32,656,75),'ZZZZZzzz……――음……같이 놀자.……'),((642,613,606,75),'후후, 게이 군 또 잠꼬대하네')],
     'ecs103_cn':[((32,32,951,75),'당연하지, 이 귀는 진짜다냥ー. 그래도 만지는 건 금지다냥ー?'),((682,613,566,75),'(우우……마, 만져 보고 싶어……!)')],
     'ecs104_cn':[((32,32,746,69),'게이 군……몸이 완전히 다 컸네……'),((501,613,747,75),'……크윽, 이상한 생각 하지 말자, 목욕 목욕!')]}
def ecs():
    for f,items in ECS.items():
        im=Image.open(f'ui_src/{f}.png').convert('RGBA')
        for (x,y,w,h),t in items:
            oy=19 if y>300 else 0
            im,inf=U.replace(im,(x+14,y+oy+8,x+w-14,y+oy+49),t,align='center',center_x=x+w/2,thr=60,size=24,weight='bold')
        im.save(f'ui_ko/png/{f}.png')
if __name__=='__main__':
    ecs()
