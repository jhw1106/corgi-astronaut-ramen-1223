#!/usr/bin/env python3
"""Zero-G Slurp, Extra Noodles.

Draws one original 1024x1024 picture of a corgi astronaut slurping
ramen in zero gravity (pure PIL, no external assets) to
/output/entry.png.
"""
import math, os, random
from PIL import Image, ImageDraw

S = 2
W = 1024 * S
NAVY = (16, 24, 58); INK = (24, 28, 52)
ORANGE = (232, 146, 62); ORANGE_D = (198, 110, 40); CREAM = (255, 243, 222)
WHITE = (250, 251, 255); SUIT_SH = (203, 214, 235)
RED = (214, 58, 58); PINK = (250, 150, 160)

def sc(v): return v * S
def box(x0,y0,x1,y1): return [sc(x0),sc(y0),sc(x1),sc(y1)]
def ellipse(d,b,fill,outline=None,width=5):
    d.ellipse(box(*b),fill=fill,outline=outline,width=sc(width) if outline else 1)
def circle(d,cx,cy,r,fill,outline=None,width=5):
    ellipse(d,(cx-r,cy-r,cx+r,cy+r),fill,outline,width)
def line(d,pts,fill,width=6,joint="curve"):
    d.line([(sc(x),sc(y)) for x,y in pts],fill=fill,width=sc(width),joint=joint)
def poly(d,pts,fill,outline=None,width=5):
    p=[(sc(x),sc(y)) for x,y in pts]
    d.polygon(p,fill=fill)
    if outline: d.line(p+[p[0]],fill=outline,width=sc(width),joint="curve")
def rrect(d,b,r,fill,outline=None,width=5):
    d.rounded_rectangle(box(*b),radius=sc(r),fill=fill,outline=outline,width=sc(width) if outline else 1)
def arc(d,b,start,end,fill,width=6):
    d.arc(box(*b),start,end,fill=fill,width=sc(width))

def draw():
    img = Image.new("RGB",(W,W),NAVY)
    d = ImageDraw.Draw(img,"RGBA")
    # space gradient
    for y in range(0,1024,4):
        t=y/1024
        c=(int(10+22*t),int(16+20*t),int(48+44*t))
        d.rectangle(box(0,y,1024,y+4),fill=c)
    rnd=random.Random(42)
    for _ in range(220):
        x,y=rnd.uniform(0,1024),rnd.uniform(0,1024); r=rnd.uniform(1,3.2)
        circle(d,x,y,r,(255,255,255,rnd.randint(90,255)))
    for x,y,r in [(120,140,5),(880,110,6),(760,220,4),(180,760,4),(930,640,5)]:
        line(d,[(x-r*3,y),(x+r*3,y)],(255,255,255,220),3)
        line(d,[(x,y-r*3),(x,y+r*3)],(255,255,255,220),3)
        circle(d,x,y,r,(255,255,255))
    # Earth, lower left, behind porthole glow
    circle(d,150,1010,430,(70,150,235))
    circle(d,150,1010,430,None,(150,210,255,160),10)
    for pts in [[(-60,760),(120,700),(230,790),(150,900),(-20,920)],
                [(250,900),(390,860),(470,960),(360,1060),(240,1020)],
                [(-120,950),(30,920),(90,1030),(-60,1100)]]:
        poly(d,pts,(86,196,130))
    for cx,cy,rx,ry in [(80,820,150,34),(300,950,170,38),(40,980,180,36),(360,820,110,26)]:
        ellipse(d,(cx-rx,cy-ry,cx+rx,cy+ry),(255,255,255,150))
    # distant planet + floating bits
    circle(d,905,180,42,(245,170,110),INK,5)
    ellipse(d,(830,160,980,205),None,(255,220,170),9)
    # ---- corgi body (spacesuit), center-left, tilted float ----
    # tail puff behind
    circle(d,252,715,44,CREAM,INK,6)
    circle(d,232,690,30,CREAM,INK,5)
    # torso
    ellipse(d,(255,520,625,900),WHITE,INK,7)
    ellipse(d,(300,560,580,880),None,SUIT_SH,4)
    # short floating legs in front of suit hem
    for (x,y) in [(350,875),(530,885)]:
        rrect(d,(x-58,y-34,x+58,y+34),32,WHITE,INK,6)
        ellipse(d,(x-66,y-4,x-12,y+42),ORANGE,INK,5)
        for i in range(3):
            line(d,[(x-52+i*15,y+8),(x-52+i*15,y+28)],INK,4)
    # belly panel
    rrect(d,(360,640,540,790),28,(226,235,250),INK,6)
    for i,c in enumerate([RED,(70,190,120),(250,190,60),(80,150,240)]):
        circle(d,398+i*38,688,14,c,INK,4)
    rrect(d,(385,722,515,758),12,(40,60,110),INK,4)
    for i in range(5):
        line(d,[(398+i*24,748),(410+i*24,732)],(120,240,200),5)
    # mission patch
    circle(d,545,600,34,(250,190,60),INK,5)
    poly(d,[(545,578),(556,600),(578,600),(560,614),(566,636),(545,622),(524,636),(530,614),(512,600),(534,600)],RED)
    # left arm waving/floating
    line(d,[(300,610),(205,545)],WHITE,74)
    circle(d,198,538,46,ORANGE,INK,6)
    for i in range(3):
        line(d,[(178+i*20,512),(174+i*20,492)],INK,5)
    # suit collar ring
    ellipse(d,(300,470,590,575),(190,205,230),INK,7)
    ellipse(d,(322,486,568,558),(225,235,250),INK,4)
    # ---- head ----
    # ears
    poly(d,[(330,330),(300,140),(430,235)],ORANGE,INK,7)
    poly(d,[(340,300),(328,185),(405,245)],PINK)
    poly(d,[(560,330),(600,140),(470,235)],ORANGE,INK,7)
    poly(d,[(552,300),(570,185),(492,245)],PINK)
    # face
    ellipse(d,(300,225,600,545),ORANGE,INK,7)
    # white blaze + muzzle
    poly(d,[(425,240),(478,240),(505,430),(450,520),(398,430)],CREAM)
    ellipse(d,(365,400,545,545),CREAM)
    ellipse(d,(365,400,545,545),None,INK,0)
    # cheek fluff
    for cx in (318,582):
        circle(d,cx,445,44,ORANGE)
    # eyes: happy, looking down-right at noodles
    for cx in (385,515):
        ellipse(d,(cx-27,345,cx+27,405),(35,28,30))
        circle(d,cx+9,362,10,(255,255,255))
        circle(d,cx-8,388,5,(255,255,255,200))
    arc(d,(345,320,425,380),200,330,INK,7)
    arc(d,(475,320,555,380),210,340,INK,7)
    # blush
    ellipse(d,(322,425,385,462),(250,150,140,170))
    ellipse(d,(518,425,581,462),(250,150,140,170))
    # nose + open slurp mouth + tongue
    ellipse(d,(418,428,486,478),(45,35,40))
    ellipse(d,(432,436,462,452),(255,255,255,160))
    ellipse(d,(415,478,492,545),(120,45,55),INK,5)
    ellipse(d,(432,505,478,552),PINK,INK,4)
    line(d,[(455,512),(455,540)],(220,110,125),4)
    # helmet glass over head
    ellipse(d,(258,105,645,575),(180,225,255,42),(215,240,255),10)
    arc(d,(300,140,560,420),180,285,(255,255,255,230),13)
    arc(d,(330,165,520,380),195,260,(255,255,255,170),7)
    circle(d,600,300,10,(255,255,255,200))
    # helmet side lamp / comms
    rrect(d,(612,360,652,425),14,(250,190,60),INK,5)
    circle(d,632,392,13,(255,240,180),INK,4)
    # ---- ramen bowl floating lower right ----
    bx,by=740,745
    # broth droplets + floating toppings around
    for (x,y,r) in [(620,610,13),(880,585,16),(950,700,12),(660,860,11),(905,850,14),(575,720,9)]:
        circle(d,x,y,r,(250,196,90,235),INK,4)
        circle(d,x-r*0.35,y-r*0.35,r*0.3,(255,255,255,220))
    # narutomaki floating
    circle(d,905,505,30,(255,250,240),INK,5)
    arc(d,(888,488,922,522),0,300,PINK,8)
    # egg half floating
    ellipse(d,(855,330,920,390),(255,250,240),INK,5)
    circle(d,888,360,17,(250,170,40),INK,4)
    # chopsticks from right paw to noodles
    # right arm
    line(d,[(575,640),(680,600)],WHITE,72)
    circle(d,688,598,44,ORANGE,INK,6)
    # sticks
    line(d,[(672,575),(800,690)],(150,95,50),11)
    line(d,[(700,560),(828,672)],(170,110,58),11)
    # noodle strands: bowl -> chopsticks -> mouth (wavy)
    for k in range(7):
        off=(k-3)*9
        pts=[]
        for i in range(41):
            t=i/40
            # quadratic-ish path mouth(470,515) via sticks(790,665) to bowl(745,720)
            x=(1-t)**2*472+2*(1-t)*t*800+t*t*(745+off*1.6)
            y=(1-t)**2*520+2*(1-t)*t*640+t*t*715
            x+=math.sin(t*22+k)*7*(1-t*0.4)
            pts.append((x+off*0.35,y+off*0.25))
        line(d,pts,(252,214,120),9)
        line(d,pts,(255,236,170),3)
    # bowl body
    poly(d,[(bx-185,by),(bx+185,by),(bx+128,by+150),(bx-128,by+150)],RED,INK,7)
    rrect(d,(bx-80,by+148,bx+80,by+182),12,(170,40,45),INK,6)
    ellipse(d,(bx-185,by-42,bx+185,by+42),(255,214,140),INK,7)  # broth
    ellipse(d,(bx-160,by-32,bx+160,by+32),(250,196,95))
    # toppings in bowl
    ellipse(d,(bx-130,by-38,bx-45,by+22),(255,250,240),INK,5)
    circle(d,bx-88,by-8,20,(250,170,40),INK,4)
    circle(d,bx+95,by-6,30,(255,250,240),INK,5)
    arc(d,(bx+78,by-23,bx+112,by+11),0,300,PINK,8)
    rrect(d,(bx+18,by-58,bx+78,by+2),6,(35,70,60),INK,4)  # nori
    for (x,y) in [(bx-20,by-18),(bx+30,by+8),(bx-55,by+12),(bx+140,by+6)]:
        circle(d,x,y,9,(90,190,110),INK,3)
    # noodle swirls on broth
    for cx,cy in [(bx-30,by-5),(bx+55,by+12)]:
        arc(d,(cx-34,cy-16,cx+34,cy+16),0,330,(255,238,180),6)
    # bowl pattern stripe
    line(d,[(bx-150,by+62),(bx+150,by+62)],(255,220,150),10)
    for i in range(5):
        circle(d,bx-96+i*48,by+98,11,(255,220,150))
    # a few escaped green-onion rings drifting up from the bowl,
    # plus a broth shine so the surface reads as liquid, not flat
    for (x,y) in [(640,545),(705,500),(845,470)]:
        circle(d,x,y,13,None,(90,190,110),6)
        circle(d,x,y,5,(200,240,205))
    arc(d,(bx-140,by-30,bx+40,by+22),180,285,(255,255,255,190),6)
    # steam curls (zero-g wisp)
    for cx in (660,740,820):
        pts=[(cx+math.sin(i/5)*13,648-i*6) for i in range(11)]
        line(d,pts,(255,255,255,110),7)
    # tether cord curling
    pts=[]
    for i in range(60):
        t=i/59; pts.append((300-180*t+math.sin(t*12)*26, 760+150*t))
    line(d,pts,(200,215,240),8)
    # spaceship window frame with rivets
    rrect(d,(14,14,1010,1010),64,None,(120,140,180),16)
    rrect(d,(30,30,994,994),52,None,(60,75,120),5)
    for (x,y) in [(70,70),(954,70),(70,954),(954,954),(512,26),(512,998),(26,512),(998,512)]:
        circle(d,x,y,10,(170,190,225),INK,4)
        circle(d,x-3,y-3,3,(255,255,255))
    return img.resize((1024,1024),Image.LANCZOS)

def main():
    os.makedirs("/output",exist_ok=True)
    draw().save("/output/entry.png")

if __name__=="__main__":
    main()
