"""Original 2D rig for educational animation studio Layered cutout treatment, independently authored.
draw_character(im,x,y,h,pose,phase=0,emotion=None,face=1): x,y feet center; h height.
Pose uses 0–17 scene index or descriptive string; phase normally normalized 0..1.
Returns same RGB/RGBA image in place. Cartoon actor composited above 3D set.
"""
from PIL import Image, ImageDraw, ImageFilter
from math import sin,cos,pi, atan2, hypot
from functools import lru_cache

INK="#263638"; DEEP="#23474A"; SHIRT="#318D87"; SHIRT_LIGHT="#59B0A2"; SHIRT_DARK="#2B7774"
SKIN="#F8CEA4"; SKIN_SHADE="#EFAE88"; SKIN_LIT="#FFE2BE"; TAN="#E8B76B"; TAN_LIGHT="#F7D68E"
PANTS="#40545D"; PANTS_DARK="#293E4A"; BOOT="#8B653D"; BOOT_LIGHT="#B98C54"; WOOD="#B0824D"
GREEN="#6E9A54"; GREEN2="#ABC86A"; LEAF="#42774F"; WHEAT="#F0C96B"
CANVAS=(620,570); CX=310; FY=525; DESIGN_H=457
POSES=["upset","thinking","shoveling","pointing","watering","feeding","sack","compost","magnifier","comparing","leaves","chicken","scooping","spreading","shooing","fencing","proud","healthy"]
DEFAULT_EMO=["worry","think","strain","hope","focus","worry","focus","focus","curious","think","hope","happy","focus","focus","annoy","focus","happy","happy"]

def _q(v):
    return (int(round(v[0]+CX)),int(round(v[1]+FY)))

def _box(a):
    return (int(round(a[0]+CX)),int(round(a[1]+FY)),int(round(a[2]+CX)),int(round(a[3]+FY)))

def _ellipse(d,b,fill,outline=None,w=6):
    d.ellipse(_box(b),fill=fill,outline=outline,width=w)

def _round(d,b,r,fill,outline=None,w=6):
    d.rounded_rectangle(_box(b),radius=r,fill=fill,outline=outline,width=w)

def _poly(d,pts,fill,outline=INK,w=6):
    cp=[_q(p) for p in pts]
    d.polygon(cp,fill=fill)
    if outline:
        d.line(cp+[cp[0]],fill=outline,width=w,joint="curve")

def _line(d,pts,fill,w=6):
    cp=[_q(p) for p in pts]
    d.line(cp,fill=fill,width=w,joint="curve")
    r=w/2
    for p in (pts[0],pts[-1]):
        _ellipse(d,(p[0]-r,p[1]-r,p[0]+r,p[1]+r),fill)
def _arc(d,b,start,end,fill,w=5):
    d.arc(_box(b),start,end,fill=fill,width=w)

def _leaf(d,x,y,ang,sz=24,fill=LEAF):
    dx,dy=cos(ang)*sz,sin(ang)*sz
    nx,ny=-sin(ang)*sz*.35,cos(ang)*sz*.35
    pts=[(x,y),(x+dx*.45+nx,y+dy*.45+ny),(x+dx,y+dy),(x+dx*.48-nx,y+dy*.48-ny)]
    _poly(d,pts,fill,INK,3)
    _line(d,[(x,y),(x+dx*.78,y+dy*.78)],GREEN2,2)

def _hand(d,p,typ="hold"):
    x,y=p
    if typ=="point":
        _round(d,(x-12,y-12,x+15,y+12),9,SKIN,INK,5)
        _round(d,(x+3,y-7,x+32,y+2),5,SKIN,INK,4)
    elif typ=="wave":
        _round(d,(x-14,y-17,x+14,y+14),9,SKIN,INK,5)
        _line(d,[(x-8,y-13),(x-12,y-23)],INK,4)
        _line(d,[(x,y-16),(x,y-26)],INK,4)
        _line(d,[(x+8,y-12),(x+12,y-22)],INK,4)
    else:
        _ellipse(d,(x-13,y-12,x+13,y+12),SKIN,INK,5)
        _arc(d,(x-2,y-7,x+7,y+7),85,265,SKIN_SHADE,3)

def _basket(d,cx,cy,kind):
    # Wide wicker rim, rounded polygon base. Contents arranged independently.
    if kind=="wilt":
        for dx,dy,a,s in [(-30,-10,-2.2,38),(-8,-12,-1.6,39),(13,-8,-.8,38),(31,-4,-.4,28)]:
            _leaf(d,cx+dx,cy+dy,a,s,"#8A8D54")
        _line(d,[(cx-30,cy-4),(cx-19,cy-28),(cx-8,cy-22)],"#746B4E",4)
    elif kind in ("green","leaves"):
        for dx,dy,a,s,col in [(-35,-5,-2.6,37,GREEN),(-17,-9,-2.0,45,GREEN2),(3,-11,-1.5,50,LEAF),(22,-10,-.8,47,GREEN),(36,-5,-.25,35,GREEN2),(-6,-7,-.9,25,GREEN2)]:
            _leaf(d,cx+dx,cy+dy,a,s,col)
        if kind=="green":
            for dx,dy in [(-29,4),(3,4),(24,7)]:
                _ellipse(d,(cx+dx-11,cy+dy-11,cx+dx+11,cy+dy+10),"#E78254",INK,3)
                _leaf(d,cx+dx,cy+dy-9,-1.2,14,GREEN)
    elif kind=="grain":
        for i in range(18):
            xx=cx-42+(i*19)%86; yy=cy-13+(i*13)%20
            _ellipse(d,(xx-5,yy-3,xx+5,yy+3),WHEAT,"#B19146",2)
    elif kind=="compost":
        _ellipse(d,(cx-46,cy-22,cx+44,cy+13),"#74573D",INK,4)
        for i in range(13):
            xx=cx-32+(i*17)%67; yy=cy-13+(i*11)%14
            _ellipse(d,(xx-4,yy-2,xx+4,yy+3),"#B88E5F")
    _poly(d,[(cx-58,cy),(cx+58,cy),(cx+43,cy+49),(cx+26,cy+57),(cx-30,cy+57),(cx-43,cy+49)],"#BB8755",INK,6)
    for dx in range(-35,40,14):
        _line(d,[(cx+dx*1.3,cy+8),(cx+dx,cy+48)],"#8F623E",3)
    for dy in [15,27,40]:
        _arc(d,(cx-52,cy+dy-7,cx+52,cy+dy+10),0,180,"#E8C58A",3)
    _ellipse(d,(cx-61,cy-7,cx+61,cy+9),"#E8BD7D",INK,5)
    _line(d,[(cx-51,cy+3),(cx+51,cy+3)],"#7C5E3F",3)
    # Append visible content above front basket rim after drawing back
    if kind in ("green","leaves"):
        for i,dx in enumerate((-36,-13,12,34)):
            _leaf(d,cx+dx,cy+1,-2.35+i*.65,25,GREEN2 if i%2 else LEAF)
    if kind=="wilt":
        for i,dx in enumerate((-34,-9,15,36)):
            _leaf(d,cx+dx,cy+1,-2.1+i*.55,20,"#A69862")

def _grain_bowl(d,cx,cy,kind="grain"):
    _poly(d,[(cx-43,cy),(cx+43,cy),(cx+29,cy+32),(cx-29,cy+32)],"#C99B60",INK,5)
    _ellipse(d,(cx-45,cy-9,cx+45,cy+10),"#DFB675",INK,5)
    for i in range(16):
        xx=cx-32+(i*19)%65; yy=cy-5+(i*11)%11
        _ellipse(d,(xx-4,yy-3,xx+4,yy+3),WHEAT if kind=="grain" else "#6F5140","#A98B5F",2)

def _shovel(d,p1,p2,scoop=False):
    x1,y1=p1;x2,y2=p2
    _line(d,[p1,p2],INK,14);_line(d,[p1,p2],WOOD,8)
    _round(d,(x1-15,y1-10,x1+15,y1+10),8,INK)
    _round(d,(x1-8,y1-4,x1+8,y1+4),4,TAN_LIGHT)
    # rounded steel blade directed along last vector
    dx,dy=x2-x1,y2-y1; l=hypot(dx,dy); dx/=l;dy/=l; nx=-dy;ny=dx
    pts=[(x2+nx*20,y2+ny*20),(x2-nx*20,y2-ny*20),(x2+dx*44-nx*23,y2+dy*44-ny*23),(x2+dx*53,y2+dy*53),(x2+dx*44+nx*23,y2+dy*44+ny*23)]
    _poly(d,pts,"#8FA7A1",INK,6)
    _line(d,[(x2,y2),(x2+dx*43,y2+dy*43)],"#BCD2C5",4)

def _watering(d,cx,cy,a):
    # terracotta-green watering can, long spout, droplets.
    _arc(d,(cx-48,cy-42,cx+48,cy+29),176,357,INK,11)
    _arc(d,(cx-46,cy-40,cx+46,cy+28),176,357,"#B1CB98",5)
    _round(d,(cx-35,cy-7,cx+40,cy+49),12,"#749B7D",INK,6)
    _ellipse(d,(cx-21,cy-15,cx+25,cy+1),"#D2D5A6",INK,4)
    _poly(d,[(cx+30,cy+4),(cx+81,cy-20),(cx+85,cy-9),(cx+39,cy+30)],"#8DAD86",INK,5)
    _round(d,(cx+73,cy-28,cx+93,cy-5),6,"#ACBD8C",INK,4)
    for i in range(5):
        nn=((a+i*.19)%1); xx=cx+92+nn*26+i*3; yy=cy-9+nn*55
        _ellipse(d,(xx-3,yy-6,xx+3,yy+6),"#84CED1","#3F99AC",2)

def _sack(d,cx,cy):
    _poly(d,[(cx-22,cy-52),(cx+24,cy-52),(cx+12,cy-31),(cx+38,cy-13),(cx+47,cy+44),(cx+27,cy+65),(cx-30,cy+65),(cx-45,cy+45),(cx-37,cy-11),(cx-12,cy-31)],"#D6B98A",INK,6)
    _line(d,[(cx-13,cy-31),(cx+12,cy-31)],"#735E46",6)
    _line(d,[(cx+12,cy-28),(cx+25,cy-43)],"#735E46",4)
    _line(d,[(cx-27,cy-9),(cx-32,cy+40),(cx-19,cy+54)],"#F3DDB0",5)
    _leaf(d,cx-3,cy+27,-1.8,23,"#85975F")

def _pose_num(p):
    if isinstance(p,int): return p%18
    s=str(p).lower()
    if s.isdigit(): return int(s)%18
    aliases={"basket":0,"upset with basket":0,"point":3,"shovel":2,"pump":4,"water":4,"carry sack":6,"observe":8,"compare":9,"carry leaves":10,"feeding chicken":11,"scoop":12,"spread":13,"shoo":14,"fence":15,"gesture":16,"happy basket":17,"holding healthy basket":17,"sad":0}
    if s in POSES:return POSES.index(s)
    if s in aliases:return aliases[s]
    for i,k in enumerate(POSES):
        if k in s:return i
    return 16

@lru_cache(maxsize=96)
def _sprite(i,quant,emotion):
    p=quant/72.0
    a=sin(p*2*pi*3); b=cos(p*2*pi*3)
    bob=1.8*sin(p*2*pi*3)
    walk=i in (2,6,10,12,13,15)
    stride=12*a if walk else 0
    im=Image.new("RGBA",CANVAS,(0,0,0,0)); d=ImageDraw.Draw(im,"RGBA")
    # Draw legs first. Rounded outlines, no detached joints.
    lx,rx=-35,35
    hipY=-146+bob
    ll=(lx-5-stride,-14-5*max(0,a)) if walk else (lx-7,-14)
    rr=(rx+6+stride,-14-5*max(0,-a)) if walk else (rx+7,-14)
    for start,knee,foot,shade in [((-31,hipY),(-40-stride*.4,-76),ll,PANTS_DARK),((31,hipY),(42+stride*.4,-77),rr,PANTS)]:
        _line(d,[start,knee,foot],INK,35)
        _line(d,[start,knee,foot],shade,23)
        _line(d,[(knee[0]+2,knee[1]),(foot[0]+2,foot[1]-5)],"#61727B",4)
        fx,fy=foot
        _round(d,(fx-22,fy-16,fx+28,fy+14),12,BOOT,INK,6)
        _round(d,(fx-17,fy-9,fx+23,fy+2),6,BOOT_LIGHT)
        _line(d,[(fx-15,fy+9),(fx+23,fy+9)],DEEP,4)
    # torso body 
    _round(d,(-72,-281+bob,72,-132+bob),33,SHIRT,INK,7)
    _round(d,(-65,-270+bob,-44,-148+bob),13,SHIRT_LIGHT)
    _poly(d,[(-53,-145+bob),(51,-145+bob),(64,-133+bob),(-64,-133+bob)],SHIRT_DARK,None)
    _line(d,[(1,-268+bob),(1,-146+bob)],DEEP,4)
    for yy in [-238,-207,-177]:
        _ellipse(d,(-3,yy+bob-3,4,yy+bob+4),TAN_LIGHT,DEEP,2)
    _round(d,(15,-232+bob,51,-197+bob),6,"#4DA39A",DEEP,3)
    _line(d,[(18,-222+bob),(48,-222+bob)],"#A7D0B2",2)
    _poly(d,[(-63,-269+bob),(-29,-284+bob),(0,-263+bob),(-24,-241+bob)],TAN_LIGHT,INK,4)
    _poly(d,[(61,-269+bob),(29,-284+bob),(0,-263+bob),(24,-241+bob)],TAN,INK,4)
    _poly(d,[(-3,-260+bob),(11,-260+bob),(17,-230+bob),(-9,-233+bob)],TAN_LIGHT,INK,4)
    # pose hands and elbows. y values independent body bob for props.
    L=(-86,-195+bob);R=(86,-195+bob); le=(-96,-219+bob); re=(96,-219+bob)
    htL=htR="hold"
    prop=None
    if i in (0,10,17):
        L=(-43,-123);R=(44,-123);le=(-94,-196);re=(94,-196)
        prop=("basket",0,-133,"wilt" if i==0 else "leaves" if i==10 else "green")
    elif i==1:
        L=(-56,-165);le=(-106,-195)
        R=(52,-298);re=(101,-225)
    elif i in (2,12):
        L=(132,-170+8*a);le=(-60,-187+3*a)
        R=(117,-240+16*a);re=(101,-199+6*a)
        prop=("shovel",(108,-277+16*a),(161,-47-12*a),i==12)
    elif i==3:
        L=(-58,-170);le=(-96,-209)
        R=(147,-258+6*a);re=(106,-244+3*a);htR="point"
    elif i==4:
        L=(-58,-158);le=(-105,-206);R=(109,-145+5*a);re=(112,-201)
        prop=("watering",110,-138+5*a,p*3)
    elif i==5 or i==11:
        L=(-85,-146);le=(-93,-209)
        R=(134,-216+18*a);re=(104,-220)
        prop=("feed",-85,-151,134,-216+18*a)
    elif i==6:
        L=(-93,-146);le=(-107,-195);R=(46,-150);re=(79,-213)
        prop=("sack",-100,-124)
    elif i in (7,13):
        L=(-42,-129);le=(-96,-209);R=(44,-129);re=(95,-204)
        prop=("compost",0,-140,p*3)
    elif i==8:
        L=(-65,-170);le=(-100,-215);R=(111,-282+3*a);re=(110,-226)
        prop=("magnifier",122,-321+3*a)
    elif i==9:
        L=(-141,-213+8*a); le=(-101,-231)
        R=(141,-208+8*b); re=(99,-230)
        htL=htR="wave"
    elif i==14:
        L=(-141,-255+12*a);le=(-105,-235);R=(141,-253-12*a);re=(102,-234);htL=htR="wave"
    elif i==15:
        L=(-105,-186);le=(-113,-220);R=(97,-260+16*a);re=(113,-211)
        prop=("hammer",97,-260+16*a)
    else:
        L=(-59,-156);le=(-95,-197);R=(102,-281+10*a);re=(117,-231);htR="wave"
    # back of props on selected poses before hands
    if prop and prop[0]=="sack":_sack(d,prop[1],prop[2])
    # shoulders and jointed arms with sleeve cuff 
    for sho,el,hand in [((-55,-255+bob),le,L),((55,-255+bob),re,R)]:
        _line(d,[sho,el],INK,31);_line(d,[sho,el],SHIRT_DARK,21)
        _line(d,[sho,(sho[0]*.32+el[0]*.68,sho[1]*.32+el[1]*.68)],SHIRT_LIGHT,7)
        _line(d,[el,hand],INK,26)
        _line(d,[el,hand],SHIRT,16)
        q=(el[0]*.25+hand[0]*.75,el[1]*.25+hand[1]*.75)
        _line(d,[q,hand],TAN_LIGHT,15)
    # front props
    if prop:
        key=prop[0]
        if key=="basket":_basket(d,prop[1],prop[2],prop[3])
        elif key=="shovel":_shovel(d,prop[1],prop[2],prop[3])
        elif key=="watering":_watering(d,prop[1],prop[2],prop[3])
        elif key=="feed":
            _,cx,cy,hx,hy=prop
            _grain_bowl(d,cx,cy)
            for j in range(7):
                f=(p*3+j*.14)%1
                xx=hx+10+f*55+j*2; yy=hy-6+f*f*87
                _ellipse(d,(xx-4,yy-2,xx+4,yy+2),WHEAT,"#AC8F4A",1)
        elif key=="compost":
            _basket(d,prop[1],prop[2],"compost")
            if i==13:
                for j in range(7):
                    pp=(p*3+j*.14)%1; xx=45+pp*89;yy=-100+pp*63
                    _ellipse(d,(xx-5,yy-3,xx+5,yy+3),"#795C3E","#A78D63",1)
        elif key=="magnifier":
            _,cx,cy=prop
            _line(d,[(cx-10,cy+23),(cx-20,cy+53)],INK,12)
            _line(d,[(cx-10,cy+23),(cx-20,cy+53)],WOOD,6)
            _ellipse(d,(cx-29,cy-29,cx+29,cy+29),"#A7D8CA",INK,6)
            _ellipse(d,(cx-20,cy-20,cx+20,cy+20),"#CDEBE0")
            _arc(d,(cx-17,cy-17,cx+17,cy+17),185,270,"#FFFFFF",5)
        elif key=="hammer":
            _,cx,cy=prop
            _line(d,[(cx-2,cy+15),(cx+10,cy-69)],INK,13)
            _line(d,[(cx-2,cy+15),(cx+10,cy-69)],WOOD,7)
            _round(d,(cx-12,cy-79,cx+40,cy-58),6,"#96A5A0",INK,5)
            _line(d,[(-106,-199),(-106,-112)],WOOD,10)
    _hand(d,L,htL);_hand(d,R,htR)
    # neck and head; head origin tilted subtly with emotion
    hy=-337+bob
    _round(d,(-22,-289+bob,22,-262+bob),10,SKIN_SHADE,INK,6)
    # side ears and hair
    _ellipse(d,(-99,hy-18,-62,hy+24),SKIN,INK,6)
    _ellipse(d,(62,hy-18,99,hy+24),SKIN,INK,6)
    _arc(d,(-91,hy-7,-72,hy+12),30,240,SKIN_SHADE,3)
    _arc(d,(72,hy-7,91,hy+12),85,310,SKIN_SHADE,3)
    # softly rounded-square face shape, graphic depth 
    _round(d,(-86,hy-70,86,hy+70),52,SKIN,INK,7)
    _round(d,(-77,hy-63,68,hy+55),48,SKIN_LIT)
    _arc(d,(-77,hy-57,76,hy+61),28,150,SKIN_SHADE,5)
    # hairline curls at temples
    _poly(d,[(-84,hy-49),(-59,hy-63),(-39,hy-52),(-58,hy-27),(-75,hy-12),(-80,hy-20)],DEEP,INK,3)
    _poly(d,[(84,hy-49),(58,hy-64),(48,hy-53),(61,hy-31),(72,hy-6),(81,hy-18)],DEEP,INK,3)
    # hat canvas field cap; compact crown + asymmetric bill; distinct to reference
    _round(d,(-79,hy-120,74,hy-43),25,TAN,INK,7)
    _round(d,(-69,hy-112,-42,hy-52),15,TAN_LIGHT)
    _arc(d,(-57,hy-117,56,hy-38),190,345,"#B78242",4)
    _round(d,(-83,hy-68,81,hy-45),8,"#B88D49",INK,5)
    _poly(d,[(-86,hy-53),(-60,hy-58),(54,hy-59),(112,hy-41),(104,hy-28),(9,hy-28),(-66,hy-35),(-91,hy-41)],TAN_LIGHT,INK,6)
    _line(d,[(-70,hy-40),(13,hy-31),(89,hy-33)],"#C58F4B",3)
    # tiny original woven leaf patch rather than logo
    _round(d,(-20,hy-104,20,hy-76),6,"#D69F58",DEEP,3)
    _leaf(d,-7,hy-82,-1.0,20,"#6A9E64")
    # expression: eyebrows, blink, eyes with warm vector style, nose and cheeks
    if not emotion:emotion=DEFAULT_EMO[i]
    e=str(emotion).lower()
    wary=any(z in e for z in ("worr","sad","upset","sợ","buồn","lo"))
    strain=any(z in e for z in ("strain","annoy","angry","effort","focus","cau"))
    curious=any(z in e for z in ("think","curious","surprise","ngạc","hỏi"))
    happy=any(z in e for z in ("happy","hope","proud","smile","vui","mừng"))
    blink=(quant%31 in (29,30))
    eyeY=hy-3
    for ex in (-32,32):
        if wary:
            _line(d,[(ex-14,eyeY-20+(7 if ex<0 else 0)),(ex+14,eyeY-20+(0 if ex<0 else 7))],DEEP,6)
        elif strain:
            _line(d,[(ex-14,eyeY-25+(0 if ex<0 else 7)),(ex+14,eyeY-25+(7 if ex<0 else 0))],DEEP,6)
        elif curious:
            _arc(d,(ex-16,eyeY-30-(4 if ex>0 else 0),ex+16,eyeY-13-(4 if ex>0 else 0)),190,345,DEEP,5)
        else:
            _arc(d,(ex-15,eyeY-27,ex+15,eyeY-11),195,345,DEEP,5)
        if blink:
            _arc(d,(ex-15,eyeY-4,ex+15,eyeY+9),0,180,DEEP,5)
        elif strain:
            _ellipse(d,(ex-10,eyeY-4,ex+10,eyeY+12),"#FAF8E7",DEEP,4)
            _ellipse(d,(ex-2,eyeY-2,ex+7,eyeY+10),"#374C45")
        else:
            _ellipse(d,(ex-13,eyeY-12,ex+13,eyeY+16),"#FCFAF1",DEEP,4)
            off=3 if i in (1,8,3) else 1
            _ellipse(d,(ex-6+off,eyeY-6,ex+7+off,eyeY+13),"#344A44")
            _ellipse(d,(ex-4+off,eyeY-5,ex+0+off,eyeY-1),"#FFFFFF")
        _ellipse(d,(ex-1+(18 if ex>0 else -18)-10,hy+19,ex-1+(18 if ex>0 else -18)+10,hy+27),"#ECA78A")
    _arc(d,(-9,hy+7,10,hy+27),0,145,"#C87A61",3)
    my=hy+39
    if wary:
        _arc(d,(-18,my-2,18,my+19),185,353,INK,5)
    elif strain:
        _round(d,(-19,my-3,19,my+11),5,"#845D4C",INK,4)
        _line(d,[(-14,my),(14,my)],"#FFF0D9",3)
    elif curious:
        _ellipse(d,(-8,my-4,8,my+12),"#A96152",INK,4)
    elif happy:
        _round(d,(-20,my-5,20,my+14),9,"#925B52",INK,4)
        _line(d,[(-14,my-1),(14,my-1)],"#FFF5DF",4)
        _ellipse(d,(-8,my+5,8,my+11),"#E79179")
    else:
        _arc(d,(-18,my-8,18,my+12),4,175,INK,5)
    if i==0 and wary:
        _ellipse(d,(84,hy+8,91,hy+28),"#8DD8D8","#4F9BA0",2)
    return im

def draw_character(im,x,y,h,pose,phase=0,emotion=None,face=1):
    """Composite single character, animated by phase, onto RGB or RGBA canvas in-place."""
    i=_pose_num(pose)
    q=int(round((float(phase)%1)*72))%72
    sprite=_sprite(i,q,str(emotion or DEFAULT_EMO[i]))
    s=max(.15,float(h)/DESIGN_H)
    # Actor's ground contact shadow, softened oval, not graphic floating.
    sw=max(10,int(218*s)); sh=max(4,int(30*s))
    shade=Image.new("RGBA",(sw+18,sh+18),(0,0,0,0)); ds=ImageDraw.Draw(shade)
    ds.ellipse((8,8,sw+8,sh+8),fill=(26,46,38,112))
    shade=shade.filter(ImageFilter.GaussianBlur(max(1,int(5*s))))
    sdest=(int(x-shade.width/2+10*s),int(y-shade.height/2+4*s))
    if im.mode=="RGBA": im.alpha_composite(shade,dest=sdest)
    else: im.paste(shade,sdest,shade)
    if face is not None and (str(face).lower() in ("-1","left","l") or (isinstance(face,(float,int)) and face<0)):
        sprite=sprite.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    sprite=sprite.resize((max(1,round(CANVAS[0]*s)),max(1,round(CANVAS[1]*s))),Image.Resampling.LANCZOS)
    # RGBA paste clipped correctly when actor partly offscreen
    dest=(round(x-CX*s),round(y-FY*s))
    if im.mode=="RGBA": im.alpha_composite(sprite,dest=dest)
    else: im.paste(sprite,dest,sprite)
    return im

