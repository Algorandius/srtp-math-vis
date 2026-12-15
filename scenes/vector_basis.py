"""线性代数 01。Manim Cairo 相机直接绘制连续变形的网格、投影和箭头。
命令行可按普通 Scene 渲染，也可以用 tools/render_vector.py 分章输出。
"""
from functools import lru_cache
from math import cos, sin, pi, hypot, floor
import json
import cairo
import numpy as np
from manim import Scene, Camera, ValueTracker, linear, PURPLE_A, WHITE, BLACK
from _components import C_N, C_EPS, C_TERM, C_FAIL
from _vector_text import script, layer, writing_frame, TEXT, UNIT, ROOT

U,V,W,K,F,H = (tuple(c.to_rgb()[::-1]) for c in (C_N,C_EPS,C_TERM,PURPLE_A,C_FAIL,WHITE))
O = (0,0)
LO, HI = -6.82, .94
FLOOR, CEIL = -3.26, 2.72


def cues():
    data = json.loads((ROOT/"assets/voice/vector_basis/timeline.json").read_text(encoding="utf8"))
    rows = [dict(**a, **{k:v for k,v in b.items() if k not in a})
            for a,b in zip(script(),data,strict=True) if a["key"]==b["key"]]
    if len(rows)!=len(data):
        raise ValueError("镜头编号和配音不一致")
    chapters = list(dict.fromkeys(r["chapter"] for r in rows))
    for i,row in enumerate(rows):
        row["number"] = chapters.index(row["chapter"])+1
        row["chapter_start"] = i==0 or rows[i-1]["chapter"]!=row["chapter"]
        row["chapter_end"] = i+1==len(rows) or rows[i+1]["chapter"]!=row["chapter"]
    return rows


def s(t):
    t = min(1,max(0,t))
    return t*t*(3-2*t)


def step(t, lo, hi):
    return s((t-lo)/(hi-lo))


def path(t, *values):
    x = min(1,max(0,t))*(len(values)-1)
    i = min(floor(x),len(values)-2)
    return values[i]+s(x-i)*(values[i+1]-values[i])


@lru_cache(280)
def sprite(name, kind):
    return cairo.ImageSurface.create_from_png(str(layer(name,kind)))


class Board:
    def __init__(self, ctx):
        self.c = ctx
        self.opacity = 1
        self.scale = .91
        self.origin = [-3.1,-.24]
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)

    def ink(self, color, alpha=1):
        self.c.set_source_rgba(*color,max(0,min(self.opacity*alpha,1)))

    def blit(self,pic,p,alpha,scale=1):
        w,h = pic.get_width(),pic.get_height()
        c = self.c
        c.save()
        c.translate(*p)
        c.scale(scale/UNIT,-scale/UNIT)
        c.translate(-w/2,-h/2)
        c.rectangle(0,0,w,h)
        c.clip()
        c.set_source_surface(pic,0,0)
        c.paint_with_alpha(alpha)
        c.restore()

    def text(self,name,p,kind="label",alpha=1,scale=1):
        # 图上的字母和实时读数跟随图元，避免数值变化时重启书写动画。
        if alpha>0:
            self.blit(sprite(name,kind),p,alpha*self.opacity,scale)

    def write_line(self,name,p,kind,sec,start,end,write_time,erase_time,opacity=1):
        if sec<start or sec>=end:
            return
        if sec<start+write_time:
            pic=writing_frame(name,kind,(sec-start)/write_time,erase=False)
        elif sec>end-erase_time:
            pic=writing_frame(name,kind,(sec-end+erase_time)/erase_time,erase=True)
        else:
            pic=sprite(name,kind)
        self.blit(pic,p,opacity)

    def digits(self,value,p,scale=1,alpha=1):
        label = str(value).replace("-","−")
        for i,ch in enumerate(label):
            y=p[1]-(.074*scale if ch in ".," else 0)
            self.text(ch,(p[0]+(i-(len(label)-1)/2)*.137*scale,y),"tick",alpha,scale)

    def stroke(self,p,q,col=H,width=.018,alpha=1,dash=False):
        c = self.c
        self.ink(col,alpha)
        c.set_line_width(width)
        if dash:
            c.set_dash([.075,.065])
        c.move_to(*p)
        c.line_to(*q)
        c.stroke()
        if dash:
            c.set_dash([])

    def poly(self,points,col,alpha):
        self.ink(col,alpha)
        self.c.move_to(*points[0])
        for pt in points[1:]:
            self.c.line_to(*pt)
        self.c.close_path()
        self.c.fill()

    def point(self,p,col=W,r=.063,alpha=1,ring=False):
        self.ink(col,alpha)
        self.c.arc(*p,r,0,2*pi)
        if ring:
            self.c.set_line_width(.021)
            self.c.stroke()
        else:
            self.c.fill()

    def arrow(self,p,q,col,alpha=1,width=.043,name="",side=1):
        dx,dy=q[0]-p[0],q[1]-p[1]
        length=hypot(dx,dy)
        if length<.035:
            return
        ux,uy=dx/length,dy/length
        tip=min(.192,length*.32,width*4.8)
        x,y=q[0]-ux*tip,q[1]-uy*tip
        self.stroke(p,(x+.025*ux,y+.025*uy),col,min(width,.15*length),alpha)
        self.poly([q,(x-uy*tip*.425,y+ux*tip*.425),(x+uy*tip*.425,y-ux*tip*.425)],col,alpha)
        if name and length>.62:
            offset=.51 if name in ("aU","bV") else .29
            lx,ly=p[0]+.51*dx-offset*side*uy,p[1]+.51*dy+offset*side*ux
            visible=step(length,.62,1.05)
            if name in ("aU","bV"):
                visible*=step(abs(lx-self.origin[0]),.26,.51)*step(abs(ly-self.origin[1]),.3,.48)
            self.text(name,(lx,ly),alpha=alpha*visible)

    def P(self,x,y):
        return self.origin[0]+x*self.scale,self.origin[1]+y*self.scale

    def begin(self):
        self.c.save()
        self.c.rectangle(LO,FLOOR,HI-LO,CEIL-FLOOR)
        self.c.clip()

    def grid(self,skew=0,alpha=1,ticks=True):
        self.begin()
        p=self.P
        for n in range(-9,10):
            if n or skew:
                self.stroke(p(n-5*skew,-5),p(n+5*skew,5),V if skew else H,.012,(.29 if skew else .15)*alpha)
            if n:
                self.stroke(p(-6,n),p(6,n),H,.012,.15*alpha)
        x,y=self.origin
        self.arrow((LO,y),(HI-.12,y),H,alpha*.79,.021)
        self.arrow((x,FLOOR),(x,CEIL-.06),H,alpha*.79,.021)
        self.text("x",(HI-.18,y-.25),alpha=alpha)
        self.text("y",(x+.24,CEIL-.2),alpha=alpha)
        self.text("O",(x-.19,y-.22),alpha=alpha*.9,scale=.8)
        if ticks:
            for n in [-3,-2,-1,1,2,3,4]:
                if LO+.23<p(n,0)[0]<HI-.48:
                    self.digits(n,p(n,-.26/self.scale),alpha=alpha*.9)
                if FLOOR+.22<p(0,n)[1]<CEIL-.45:
                    self.digits(n,p(-.22/self.scale,n),alpha=alpha*.9)
        self.c.restore()

    def readout(self,values,letters="ab"):
        for i,(val,name,color) in enumerate(zip(values,letters,[U,V,K])):
            x=4.01+1.66*(i-(len(values)-1)/2)
            y=-1.61
            self.text(name,(x-.46,y))
            self.digits("=", (x-.23,y),1.15)
            self.digits(f"{val if abs(val)>.049 else 0:.1f}",(x+.22,y),1.18)
            self.stroke((x-.6,y-.35),(x+.6,y-.35),H,.014,.27)
            self.stroke((x,y-.35),(x+.18*val,y-.35),color,.024)
            self.point((x+.18*val,y-.35),color,.05)

    def combo(self,a,b,vx=1,vy=1,labels=("aU","bV"),show=True,result=1,proj=False,tag=""):
        p=self.P
        x,y=a+vx*b,vy*b
        if proj:
            self.stroke(p(x,y),p(0,y),H,.014,.58,True)
            self.stroke(p(x,y),p(x,0),H,.014,.58,True)
        if show:
            self.readout((a,b))
        v1,v2=labels
        if abs(y)>.12:
            self.arrow(p(0,0),p(x,y),W,result,.037)
        self.arrow(p(0,0),p(a,0),U,1,.046,v1,-1 if a*y>=0 else 1)
        self.arrow(p(a,0),p(x,y),V,1,.046,v2,-1 if a*y>=0 else 1)
        self.point(p(x,y),W,.064)
        if tag:
            self.text(tag,(p(x,y)[0]+.13,p(x,y)[1]+.28))
        return p(x,y)

    def goal(self,x,y,t,label="P"):
        q=self.P(x,y)
        self.point(q,W,.12+.06*(1+sin(t*4*pi)),.82,True)
        if label:
            self.text(label,(q[0]+.06,q[1]+.33))
        self.point(q,W,.046)

    def shot(self,row,seconds):
        key,n=row["key"],row["number"]
        dur=row["length"]
        t=seconds/dur
        u=step(t,.052,.91)
        self.write_line(row["title"],(0,3.43),"caption",seconds,0,dur,1.55,1)
        self.write_line(row["chapter"],(4.01,2.18),"chapter",seconds,0,dur,
                        1.2 if row["chapter_start"] else 0,
                        .9 if row["chapter_end"] else 0,opacity=.82)
        # 开场改换目标点时，先擦掉上一个终点的分解式。
        end=.55*dur if key=="opening" else dur
        first=.65 if key=="opening" else 1.35
        second=(.19 if key=="opening" else .48)*dur
        self.write_line(row["f1"],(4.01,1.04),"math",seconds,first,end,1.35,.82)
        self.write_line(row["f2"],(4.01,-.23),"math",seconds,second,end,1.45,.95)
        self.opacity=step(seconds,0,.36)*step(dur-seconds,0,.38)
        if n==7:
            self.spatial(key,t,u)
        elif n<=4 or n>=9:
            self.basic(key,t,u)
        elif n==5 or n==6:
            self.span(key,t,u)
        else:
            self.dependence(key,t,u)

    def intro(self,secs):
        self.write_line(TEXT[0],(0,.31),"title",secs,0,5.5,1.7,1.1)
        self.write_line(TEXT[1],(0,-.62),"sub",secs,1.7,5.28,1.6,.96)

    def basic(self,key,t,u):
        p=self.P
        if key in ("shift","add","scale","zero","axes","xpart","ypart","tilt","readnew","next","contrast"):
            self.scale=.96
        if key in ("axes","xpart","ypart"):
            self.scale+=.26*(1-u) if key=="axes" else 0
        if key=="next":
            self.scale=.85
            self.origin[0]= -3.32
        if key=="scale":
            self.scale=.84
        if key=="shift":
            self.origin[0]+=.28*sin(t*pi)
        h=0
        if key in ("readnew","tilt","next"):
            h=step(t,.17,.79)
        if key in ("grid","answer","quiz"):
            h=1
        if key=="contrast":
            h=1-step(t,.32,.72)
        self.grid(h)
        if key=="target":
            self.goal(3,1,t)
            self.arrow(p(0,0),p(3,1),W,step(t,.05,.28))
            self.combo(3*step(t,.34,.63),step(t,.64,.86),0,labels=("",""),show=False,result=0)
        elif key=="puzzle":
            self.goal(3,1,t)
            self.arrow(p(0,0),p(1,0),U,name="U",side=-1)
            self.arrow(p(0,0),p(step(t,.1,.5),1),V,name="V")
            for r in [-2,-1,1,2]:
                self.stroke(p(r,0),p(r+1,1),V,.022,step(t,.5,.84)*.55,True)
        elif key=="opening":
            a=2*step(t,.04,.28)-3*step(t,.57,.85)
            b=step(t,.26,.46)-2*step(t,.57,.85)
            self.combo(a,b,proj=True)
            self.goal(3,1,t) if t<.55 else self.goal(-2,-1,t,"")
        elif key=="shift":
            x=path(t,0,0,-2,1,0)
            y=path(t,0,0,.9,-1.5,0)
            self.arrow(p(0,0),p(2,1),U,.24)
            self.stroke(p(x,y),p(x+2,y),H,.021,.76,True)
            self.stroke(p(x+2,y),p(x+2,y+1),H,.021,.76,True)
            self.arrow(p(x,y),p(x+2,y+1),U,name="A")
            self.point(p(x,y),U)
        elif key=="add":
            a=step(t,.22,.5)
            self.arrow(p(0,0),p(2,1),U,name="A",side=-1)
            self.arrow(p(0,0),p(-1,1),V,.3)
            self.arrow(p(2*a,a),p(2*a-1,a+1),V,name="B",side=-1)
            b=step(t,.51,.73)
            self.arrow(p(0,0),p(b,2*b),W)
            self.stroke(p(1,2),p(1,0),H,.018,step(t,.72,.85)*.67,True)
            self.stroke(p(1,2),p(0,2),H,.018,step(t,.72,.85)*.67,True)
        elif key in ("scale","zero"):
            a=path(step(t,.22,.92),1,2,.5,-1) if key=="scale" else 1-step(t,.03,.47)
            self.arrow(p(0,0),p(2,1),U,.31 if key=="scale" else step(t,.66,.85))
            self.arrow(p(0,0),p(2*a,a),U,name="A" if a==1 else "")
            self.point(p(2*a,a),W)
            self.digits(f"{a:.2f}",(4,-1.65),1.65)
            if key=="zero":
                self.point(p(0,0),W,.13,step(t,.4,.65),True)
                self.text(r"\mathbf0",p(-.42,.41),alpha=step(t,.45,.6))
        elif key=="axes":
            self.arrow(p(0,0),p(step(t,.03,.36),0),U,name="I")
            self.arrow(p(0,0),p(0,step(t,.38,.7)),V,name="J",side=-1)
            self.point(p(0,0),H,.043)
        elif key in ("xpart","ypart","readstd"):
            a=3 if key=="ypart" else 3*step(t,.08,.72 if key=="xpart" else .43)
            b=0 if key=="xpart" else step(t,.26 if key=="ypart" else .5,.74)
            self.stroke(p(3,1),p(3,0),H,.018,.6,True)
            self.goal(3,1,t)
            for i in range(3):
                self.arrow(p(i,0),p(i+min(1,max(0,a-i)),0),U)
            self.arrow(p(3,0),p(3,b),V,name="J",side=-1)
            self.arrow(p(0,0),p(3,1),W,.3+.7*b)
        elif key in ("tilt","readnew","contrast","next","grid"):
            a=3 if key=="next" else 3-h
            self.combo(a,1,h,labels=("",""),show=False)
            self.stroke(p(3,1),p(3,0),H,.017,.6 if key=="grid" else .25,True)
            self.arrow(p(0,0),p(h,1),V,.86,name="V" if h>.99 else "")
            self.point(p(a,0),U)
            if key=="grid":
                r=1-step(t,.14,.63)
                self.point(p(2+r,r),W,.075)
                self.point(p(2,0),U,.12+.06*sin(t*5*pi),.82,True)
            else:
                self.digits(f"({a:.1f},1)",(4,-1.7),1.5)
        elif key in ("quiz","answer"):
            self.arrow(p(0,0),p(1,2),W)
            r=step(t,.43,.9) if key=="quiz" else 1
            self.stroke(p(1,2),p(1-2*r,2-2*r),H,.023,.76,True)
            self.point(p(1-2*r,2-2*r),W)
            if key=="answer":
                self.combo(-step(t,.1,.39),2*step(t,.42,.75),result=0)
        elif key=="reverse":
            self.combo(3-5*u,1,0,labels=("",""),show=False,proj=True,tag="Q" if u==1 else "")
        elif key=="free":
            self.combo(path(t,-2,2.5,2,-1.5,3),path(t,1,2,-1.5,-2,1),0,labels=("",""),show=False,proj=True)
        elif key=="basis":
            self.arrow(p(0,0),p(1,0),U,.5)
            self.arrow(p(0,0),p(1,1),V,.5)
            self.combo(path(u,1,2,-1,2),path(u,0,1,2,1))
        elif key=="fixedb":
            self.stroke(p(-3.6,1),p(4.15,1),W,.018,.78,True)
            self.combo(path(u,2,0,-3,1),1)
        elif key=="fixeda":
            self.stroke(p(-2,-3),p(4,3),W,.018,.78,True)
            self.combo(1,path(u,1,-2,2.4,1.5))
        elif key=="fraction":
            self.combo(1-2*step(t,.12,.47),1.5,proj=True)
            self.point(p(.5,1.5),W,.14,step(t,.5,.63),True)
        elif key in ("solve","solve2","expand","exist","recap"):
            if key=="solve":
                self.goal(-2,-1,t,"")
                self.arrow(p(0,0),p(-1,-1),V,.45)
                self.combo(-step(t,.54,.87),-step(t,.17,.42),proj=True)
            else:
                a=path(u,-1,1,2,-.5,2)
                b=path(u,-1,-2,1,2,1)
                if key=="recap":
                    self.poly([p(-4,-2.9),p(4,-2.9),p(4,3),p(-4,3)],W,.115*step(t,.35,.73))
                self.combo(a,b,proj=True)
        elif key in ("unique","subtract","defbasis"):
            self.arrow(p(0,0),p(3,1),W,.8)
            self.goal(3,1,t)
            if key=="subtract":
                self.arrow(p(3,1),p(1,1),U,.4)
                self.arrow(p(1,1),p(0,0),V,.4)
                self.combo(2*(1-u),1-u,show=False)
                self.point(p(0,0),W,.13,step(t,.72,.9),True)
            else:
                self.combo(2*step(t,.11,.41),step(t,.39,.73),result=0)
        elif key=="extra":
            self.arrow(p(0,0),p(3,1),W)
            r=step(t,.4,.72)
            self.arrow(p(0,0),p(2,0),U,1-.78*r)
            self.arrow(p(2,0),p(3,1),V,1-.78*r)
            self.arrow(p(0,0),p(1,0),U,r,name="U")
            self.arrow(p(1,0),p(3,1),K,r,name="K",side=-1)
        elif key=="missing":
            self.arrow(p(0,0),p(3,1),W)
            self.goal(3,1,t)
            self.stroke(p(3,0),p(3,1),F,.025,step(t,.47,.72),True)
            self.arrow(p(0,0),p(path(u,1,-3,3.8,3),0),U)


    def span(self,key,t,u):
        p=self.P
        if key in ("flatten","almost","large"):
            self.scale=.91+.19*sin(t*pi)**2
        self.grid()
        if key in ("proof","large","almost"):
            if key=="proof":
                a,b=path(u,2,-1,-2,1,2),path(u,1,-1,2,-2,1)
                self.combo(a,b,proj=True)
                self.point(p(a+b,b),W,.125,.8,True)
            else:
                h=.5 if key=="large" else 1-.68*u
                self.goal(0,1,t,"")
                self.arrow(p(0,0),p(1,h),V,.74,name="V")
                if key=="large":
                    b=2*step(t,.2,.51)
                    self.arrow(p(0,0),p(b,.5*b),V)
                    a=-2*step(t,.57,.86)
                    self.arrow(p(b,b*.5),p(a+b,b*.5),U)
                    self.point(p(a+b,b*.5),W)
                    self.readout((a,b))
                else:
                    self.combo(-1/h,1/h,1,h,labels=("",""))
            return
        if key=="dot":
            self.begin()
            for i in range(21):
                x,y=3.25*cos(2.4*i)*(i+2)/23,2.68*sin(2.4*i)*(i+2)/23
                a=step(t,.018*i,.018*i+.09)
                self.arrow(p(0,0),p(x,y),W,.72*a*(1-step(t,.47,.8)))
                self.point(p(x,y),W,.06,a)
            self.c.restore()
            return
        if key in ("single","lineone","linetwo","sweep","fill","span"):
            y=0
            self.begin()
            if key=="single":
                x=path(u,0,3.6,-3.7,0)
                self.stroke(p(0,0),p(4.5*step(t,.1,.36),0),W,.04,.63)
                self.stroke(p(0,0),p(-4.5*step(t,.47,.72),0),W,.04,.63)
                self.arrow(p(0,0),p(x,0),U)
                self.point(p(x,0),W,.085)
            elif key in ("lineone","linetwo"):
                y=(1 if key=="lineone" else -1)*step(t,.21,.66)
                for i in range(-5,6):
                    self.arrow(p(i,0),p(i+y,y),V,.73,.027)
                    self.point(p(i+y,y),W,.05)
                self.stroke(p(-5,y),p(5,y),W,.028,.88)
                self.point(p(path(step(t,.64,.93),y,-2.6,2.8),y),W,.085)
            elif key=="sweep":
                for b in range(-3,4):
                    self.stroke(p(-5,b),p(5,b),W,.027,.67*step(t,(b+3)*.043,(b+3)*.043+.088))
                y=path(step(t,.3,.92),1,.5,.01,1.47)
                self.stroke(p(-5,y),p(5,y),V,.037)
                self.point(p(0,y),V,.072)
            else:
                y=-3.3+6.6*step(t,.05,.85) if key=="fill" else path(u,1,-1.8,2,0)
                limit=y if key=="fill" else 3.4*step(t,.38,.81)
                self.poly([p(-6,-4),p(6,-4),p(6,limit),p(-6,limit)],W,.145)
                for j in range(-12,13):
                    if j/4<=limit:
                        self.stroke(p(-5,j/4),p(5,j/4),W,.012,.23)
                self.stroke(p(-5,y),p(5,y),W,.034)
                if key=="fill":
                    self.point(p(2,1),W,.08)
                    self.point(p(2,1),W,.15,.95,True)
                else:
                    self.point(p(path(u,3,-1,-2,0),y),W,.083)
            self.c.restore()
            if key!="single":
                self.digits(f"{y:.2f}",(4,-1.68),1.4)
                self.text("y",(3.26,-1.68))
                self.digits("=",(3.49,-1.68),1.2)
            return
        if key in ("flatten","compare"):
            h=1-step(t,.07,.86) if key=="flatten" else 1-step(t,.23,.44)
            a=1-step(t,.59,.72) if key=="compare" else 1
            self.begin()
            for i in range(-7,8):
                for j in range(-5,6):
                    self.point(p(a*i*.5,h*j*.5),W,.044,.74)
            self.c.restore()
            self.arrow(p(0,0),p(a,0),U)
            self.arrow(p(0,0),p(a,h),V,name="V" if h>.25 else "")
            self.point(p(0,0),W,.075)
        elif key=="parallel":
            self.arrow(p(0,.58),p(1,.58),U,name="U")
            self.arrow(p(0,-.75),p(1+step(t,.12,.36),-.75),V,name="V",side=-1)
            a=path(u,1,0,-1,1,-1)
            b=path(u,0,1,1,-1,-1)
            self.readout((a,b))
            self.stroke(p(-3.85,0),p(4.2,0),W,.03,.55)
            self.arrow(p(0,0),p(a+(1+step(t,.12,.36))*b,0),W)
            self.point(p(a+(1+step(t,.12,.36))*b,0),W)
        elif key=="many":
            ylist=[1.55,.54,-1.16]
            self.stroke(p(3,-1.56),p(3,2.05),W,.017,.62,True)
            for i,y in enumerate(ylist):
                a,b=3-2*i,i
                tt=step(t,.03+i*.28,.28+i*.28)
                if tt>0:
                    self.arrow(p(0,y),p(a*min(1,tt*2),y),U)
                    x=a+2*b*max(0,2*tt-1)
                    offset=.16 if i==2 else 0
                    self.arrow(p(a,y+offset),p(x,y+offset),V)
                    if i==2:
                        self.stroke(p(-1,y),p(-1,y+offset),H,.013,.65,True)
                        self.arrow(p(-1,y+offset),p(min(1,x),y+offset),V)
                    self.point(p(3,y+offset),W,.067,step(tt,.82,1))
            self.point(p(3,0),W)
        elif key=="onezero":
            self.arrow(p(0,.75),p(2*(1-step(t,.05,.4)),.75),V)
            self.point(p(0,.75),V)
            self.stroke(p(-3.85,0),p(4.2,0),W,.033,.58)
            self.combo(path(u,1,-2,3,-1),path(u,0,2,-2,1),0,0,labels=("",""))
        elif key=="bothzero":
            r=1-step(t,.03,.42)
            self.stroke(p(-3.85*r,0),p(4.2*r,0),W,.042)
            self.arrow(p(0,0),p(r,0),U)
            self.point(p(0,0),W,.079)
            self.point(p(0,0),W,.15+.05*sin(t*pi*5),.82,True)
            self.readout((path(u,1,-2,3,-1),path(u,0,2,-2,1)))

    def spatial(self,key,t,u):
        # 正交投影，绕竖轴旋转。所有平面、轴、点、箭头共用同一个观察矩阵。
        az=.59+.35*sin(pi*t)
        el=.43-.12*sin(2*pi*t)
        if key=="orbit":
            az=.2+.55*u
            el=1.19-.84*u
        if key=="plane":
            el=path(u,.33,.105,.76,.51)
        def p(x,y,z=0):
            return (-3.02+.94*(x*cos(az)-y*sin(az)),
                    -.26+.94*((x*sin(az)+y*cos(az))*sin(el)+z*cos(el)))
        def plane(z,intensity=1):
            self.poly([p(x,y,z) for x,y in [(-2.5,-2.5),(2.5,-2.5),(2.5,2.5),(-2.5,2.5)]],U,.15*intensity)
            for j in range(-5,6):
                for pts in [(p(j/2,-2.5,z),p(j/2,2.5,z)),(p(-2.5,j/2,z),p(2.5,j/2,z))]:
                    self.stroke(*pts,U,.011,.42*intensity)
        self.begin()
        for axis,name in [((3.53,0,0),"x"),((0,3.53,0),"y"),((0,0,2.85),"z")]:
            q=p(*axis)
            self.arrow(p(*[-i for i in axis]),q,H,.68,.016)
            self.text(name,(q[0]+.19,q[1]),scale=.91)
        plane(0,.56 if key in ("rise","stack","space") else 1)
        self.arrow(p(0,0),p(1,0),U)
        self.arrow(p(0,0),p(0,1),V)
        self.point(p(0,0),H,.043)
        if key in ("orbit","plane"):
            a,b=path(u,1,2,-2,1),path(u,0,2,1,-1)
            self.arrow(p(0,0),p(a,0),U)
            self.arrow(p(a,0),p(a,b),V)
            self.arrow(p(0,0),p(a,b),W,.95,.036)
            self.point(p(a,b),W)
            if key=="plane":
                v=5*step(t,.43,.92)-2.5
                self.stroke(p(-2.5,v),p(2.5,v),W,.038)
                self.poly([p(-2.5,-2.5),p(2.5,-2.5),p(2.5,v),p(-2.5,v)],W,.17)
            self.c.restore()
            self.readout((a,b))
            return
        elif key in ("inplane","noheight"):
            self.arrow(p(1,0),p(1,1),V,.8)
            self.arrow(p(0,0),p(1,1),K)
            a=path(u,1,2,-1.8,1)
            self.arrow(p(0,0),p(a,a),K,.82)
            self.point(p(a,a),W)
            if key=="noheight":
                self.stroke(p(1,1),p(1,1,1.55),H,.02,.88,True)
                self.point(p(1,1,1.55),W,.076)
                self.point(p(1,1,1.55),W,.16+.04*sin(t*5*pi),.8,True)
        elif key=="oblique":
            k=step(t,.12,.52)
            self.arrow(p(0,0),p(k,0,1),K)
            self.arrow(p(0,0),p(1.65*k,0,1.65),K,.8)
            self.arrow(p(1.65*k,0,1.65),p(1.65*k*(1-step(t,.55,.85)),0,1.65),U)
            self.stroke(p(0,0),p(0,0,1.65),H,.017,.75,True)
            self.point(p(0,0,1.65),W)
        else:
            if key=="rise":
                z=step(t,.36,.83)
                for a in [-1.6,0,1.6]:
                    for b in [-1.6,0,1.6]:
                        self.arrow(p(a,b),p(a,b,z),K,.61,.028)
            elif key=="stack":
                z=path(u,1,-1,0,1.24)
                for h in (-1,1):
                    plane(h,.32)
            else:
                z=path(step(t,.05,.58),-1.25,1.16)
                for h in (-1.25,-.65,0,.65,1.25):
                    plane(h,.25)
            plane(z)
            self.arrow(p(0,0),p(0,0,z),K)
            self.point(p(0,0,z),K)
            self.c.restore()
            if key=="space":
                self.point(p(1.72,-1.13,1.16),W,.075)
                a,b=1.72*step(t,.56,.69),-1.13*step(t,.7,.84)
                self.arrow(p(0,0,z),p(a,0,z),U)
                self.arrow(p(a,0,z),p(a,b,z),V)
                self.arrow(p(0,0),p(a,b,z),W,.95,.039)
                self.readout((a,b,z),"abc")
            else:
                self.text("z",(3.27,-1.69))
                self.digits("=",(3.52,-1.69),1.22)
                self.digits(f"{z:.2f}",(4,-1.69),1.4)
            return
        self.c.restore()

    def dependence(self,key,t,u):
        self.scale=1.15+.2*sin(t*pi)**2
        self.origin=[-3.84,-.78]
        p=self.P
        self.grid(ticks=False)
        if key in ("redundant","loop","nontrivial","divide"):
            if key=="divide":
                a=b=1
                r=1-step(t,.47,.78)
            else:
                a=step(t,.04,.26)
                b=step(t,.25,.47)
                r=step(t,.49,.79)
            self.arrow(p(0,0),p(a,0),U,name="U",side=-1)
            self.arrow(p(1,0),p(1+b,b),V,name="V",side=-1)
            if key=="redundant":
                self.arrow(p(0,0),p(2*r,r),K,1-step(t,.8,.93),name="K")
                self.point(p(2,1),W,.06,step(t,.45,.6))
            else:
                self.arrow(p(2,1),p(2-2*r,1-r),K,name="-K",side=-1)
                if key=="divide":
                    self.arrow(p(0,0),p(2*(1-r),1-r),K,name="K")
                self.point(p(0,0),W,.12,r,True)
                if key=="nontrivial":
                    self.readout((a,b,-r),"abc")
        elif key in ("trivial","zerotest"):
            a=1-step(t,.14,.6) if key=="trivial" else 1
            self.arrow(p(0,0),p(a,0),U,name="U",side=-1)
            self.arrow(p(0,0),p(a,a),V,name="V")
            if key=="trivial":
                self.arrow(p(0,0),p(2*a,a),K)
            else:
                self.text(r"\mathbf0",p(-.35,.26),alpha=step(t,.15,.48))
            self.point(p(0,0),K,.084)
            self.point(p(0,0),W,.15+.045*sin(6*pi*t),.81,True)
            self.readout((a,a,a) if key=="trivial" else (0,0,step(t,.43,.7)),"abc")
        elif key=="somezero":
            self.arrow(p(0,0),p(1,1),V,.34)
            self.arrow(p(0,0),p(2*step(t,.08,.39),0),U)
            self.arrow(p(2,-.12),p(2*(1-step(t,.48,.81)),-.12),K,name="-K",side=1)
            self.readout((2,0,-1),"abc")
        else:
            a=1 if key=="only" else 1-step(t,.09,.56)
            b=path(u,1,-1,.8,0) if key=="only" else 0
            self.combo(a,b,proj=True)
            self.point(p(0,0),W,.14,.86,True)


class LinearCamera(Camera):
    """将 Manim 的时间轴与二维投影分开，预览、成片共用同一绘制函数。"""
    cue = None

    @staticmethod
    def paint(c, row, sec):
        c.save()
        c.set_source_rgb(0,0,0)
        c.paint()
        board=Board(c)
        if row is None:
            board.intro(sec)
        else:
            board.shot(row,sec)
        c.restore()

    def capture_mobjects(self, mobjects, **kwargs):
        if hasattr(self,"clock"):
            self.paint(self.get_cairo_context(self.pixel_array),self.cue,self.clock.get_value())


class VectorBasis(Scene):
    def __init__(self, **kwargs):
        super().__init__(camera_class=LinearCamera, **kwargs)

    def construct(self):
        self.camera.background_color=BLACK
        section=None
        for row in cues():
            if row["chapter"]!=section:
                section=row["chapter"]
                self.next_section(section)
                if row["number"]==1:
                    self.take(None,5.5)
            self.take(row,row["length"])

    def take(self,row,length):
        clock=ValueTracker(0)
        self.camera.cue=row
        self.camera.clock=clock
        self.play(clock.animate.set_value(length),run_time=length,rate_func=linear)
        self.remove(clock)
