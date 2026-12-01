from pathlib import Path
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"output"/"pdf"; OUT.mkdir(parents=True,exist_ok=True)
W,H=letter
EGG=HexColor("#F4EFE2"); PAPER=HexColor("#FFFDF6"); INK=HexColor("#17383B")
TEAL=HexColor("#4F8F8D"); DEEP=HexColor("#245D61"); MIST=HexColor("#C9DEDA")
CORAL=HexColor("#E38C85"); BLUSH=HexColor("#F3D0CB"); GOLD=HexColor("#D9A34A")
SAGE=HexColor("#92A982"); SOFT=HexColor("#5D716F")

def txt(c,s,x,y,font="Helvetica",size=10,color=INK,align="left",track=None):
    c.saveState(); c.setFillColor(color)
    if track is not None:
        o=c.beginText(); o.setTextOrigin(x,y); o.setFont(font,size); o.setCharSpace(track); o.textLine(s); c.drawText(o)
    else:
        c.setFont(font,size)
        if align=="center": c.drawCentredString(x,y,s)
        elif align=="right": c.drawRightString(x,y,s)
        else: c.drawString(x,y,s)
    c.restoreState()

def wrap(s,font,size,width):
    out=[]; line=""
    for word in s.split():
        test=word if not line else line+" "+word
        if stringWidth(test,font,size)<=width: line=test
        else:
            if line: out.append(line)
            line=word
    if line: out.append(line)
    return out

def para(c,s,x,y,width,font="Helvetica",size=10,lead=14,color=INK,limit=None):
    for i,line in enumerate(wrap(s,font,size,width)[:limit]): txt(c,line,x,y-i*lead,font,size,color)

def feather(c,x,y,length=70,color=TEAL,angle=0):
    c.saveState(); c.translate(x,y); c.rotate(angle); c.setStrokeColor(color); c.setLineWidth(1.1)
    p=c.beginPath(); p.moveTo(0,0); p.curveTo(length*.25,length*.24,length*.72,length*.17,length,0); c.drawPath(p,stroke=1,fill=0)
    for i in range(1,8):
        t=i/8; px=length*t; lift=length*.08*(1-t)
        c.line(px,lift*.3,px-length*.13,lift+length*.05); c.line(px,-lift*.18,px-length*.12,-lift-length*.035)
    c.restoreState()

def product(c,x,y,scale=1):
    c.saveState(); c.translate(x,y); c.scale(scale,scale); c.setStrokeColor(INK); c.setLineWidth(1.5); c.setFillColor(PAPER)
    c.roundRect(-32,-84,64,168,31,fill=1,stroke=1); c.setFillColor(BLUSH); c.roundRect(-18,-61,36,122,18,fill=1,stroke=0); c.setFillColor(MIST)
    for side in (-1,1):
        p=c.beginPath(); p.moveTo(side*31,20); p.curveTo(side*84,49,side*103,18,side*85,-18); p.curveTo(side*67,-7,side*49,3,side*31,8); p.close(); c.drawPath(p,fill=1,stroke=1)
    c.restoreState()

def marks(c,x,y,w,h,n=8):
    c.setStrokeColor(SOFT); c.setLineWidth(.4)
    pts=[(x-n,y,x-2,y),(x,y-n,x,y-2),(x+w+2,y,x+w+n,y),(x+w,y-n,x+w,y-2),(x-n,y+h,x-2,y+h),(x,y+h+2,x,y+h+n),(x+w+2,y+h,x+w+n,y+h),(x+w,y+h+2,x+w,y+h+n)]
    for a,b,d,e in pts: c.line(a,b,d,e)

def footer(c,num=None,dark=False):
    color=Color(1,1,1,alpha=.55) if dark else SOFT
    txt(c,"SATIRICAL ARTIFACT / NOT MEDICAL EQUIPMENT / NOT A NAVIGATION AID",.42*inch,.23*inch,"Courier",6.5,color)
    if num: txt(c,f"{num:02d}",W-.42*inch,.23*inch,"Courier-Bold",7,color,"right")

def goose(c,x,y,scale=1):
    c.saveState(); c.translate(x,y); c.scale(scale,scale); c.setStrokeColor(INK); c.setLineWidth(2)
    c.setFillColor(Color(0,0,0,alpha=.08)); c.ellipse(-72,-8,78,28,fill=1,stroke=0)
    c.setFillColor(PAPER); c.ellipse(-70,0,58,82,fill=1,stroke=1)
    p=c.beginPath(); p.moveTo(34,42); p.curveTo(55,64,40,112,66,140); p.curveTo(80,156,104,150,102,130); p.curveTo(99,112,80,110,76,92); p.curveTo(70,67,74,48,58,35); p.close(); c.drawPath(p,fill=1,stroke=1)
    c.circle(84,142,25,fill=1,stroke=1); c.setFillColor(GOLD)
    p=c.beginPath(); p.moveTo(103,145); p.lineTo(137,137); p.lineTo(103,129); p.close(); c.drawPath(p,fill=1,stroke=0)
    c.setFillColor(INK); c.circle(92,149,2.5,fill=1,stroke=0); c.setFillColor(CORAL)
    p=c.beginPath(); p.moveTo(44,93); p.curveTo(61,83,80,84,91,94); p.lineTo(85,107); p.curveTo(69,98,55,100,39,108); p.close(); c.drawPath(p,fill=1,stroke=1)
    p=c.beginPath(); p.moveTo(54,98); p.lineTo(35,57); p.lineTo(55,67); p.lineTo(66,96); p.close(); c.drawPath(p,fill=1,stroke=1)
    c.setFillColor(MIST); p=c.beginPath(); p.moveTo(-42,55); p.curveTo(-5,75,33,61,39,29); p.curveTo(10,45,-11,34,-42,55); p.close(); c.drawPath(p,fill=1,stroke=1)
    c.setStrokeColor(GOLD); c.setLineWidth(2.4); c.line(-35,2,-36,-17); c.line(11,4,12,-17); c.line(-36,-17,-48,-19); c.line(12,-17,24,-19); c.restoreState()

def poster(c,num=None):
    c.setFillColor(EGG); c.rect(0,0,W,H,fill=1,stroke=0); c.setFillColor(TEAL); c.rect(0,H-28,W,28,fill=1,stroke=0)
    txt(c,"MIGRATORY WELLNESS / YOUR ROUTE, YOUR PROFILE",.48*inch,H-18,"Courier-Bold",7,PAPER,track=1)
    c.setFillColor(CORAL); c.roundRect(W-1.72*inch,H-23,1.24*inch,14,7,fill=1,stroke=0); txt(c,"GOOSEFRABA IS ONLINE",W-1.1*inch,H-19,"Courier-Bold",5.5,PAPER,"center")
    txt(c,"MOVE FREELY.",.48*inch,H-1.25*inch,"Times-Bold",37); txt(c,"MIGRATE CONFIDENTLY.",.48*inch,H-1.72*inch,"Times-Bold",30,TEAL)
    para(c,"Never let seasonal discomfort interrupt your patrol route.",.5*inch,H-2.22*inch,3.55*inch,"Helvetica",13,18,SOFT)
    txt(c,"GOOSEFRABA",.48*inch,H-3.13*inch,"Helvetica-Bold",13,CORAL,track=2.1); txt(c,"Soft confidence for unstable waterfowl intelligence.",.48*inch,H-3.45*inch,"Times-Italic",12)
    goose(c,4.72*inch,2.95*inch,1.32); feather(c,4.75*inch,6.35*inch,96,TEAL,-10); feather(c,5.22*inch,6.14*inch,68,CORAL,-15)
    c.setFillColor(DEEP); c.roundRect(.43*inch,.55*inch,W-.86*inch,1.66*inch,13,fill=1,stroke=0); txt(c,'"She does not honk."',.75*inch,1.68*inch,"Times-Bold",24,PAPER)
    para(c,"She expresses herself clearly, even on heavy-flow days. Breeze through the feathers. Keep the route. Keep your jurisdiction.",.76*inch,1.36*inch,5.8*inch,"Helvetica",10,14,MIST)
    txt(c,"WITH WINGS. FOR REASONS.",W-.72*inch,.78*inch,"Courier-Bold",7,GOLD,"right",1); footer(c,num)

def broadside(c,num=None):
    c.setFillColor(DEEP); c.rect(0,0,W,H,fill=1,stroke=0); txt(c,"GOOSEFRABA / PROFILE + PACKAGE INFORMATION",.48*inch,H-.55*inch,"Courier-Bold",7,GOLD,track=1.1)
    txt(c,"SHE DOESN'T",.48*inch,H-1.35*inch,"Times-Bold",43,PAPER); txt(c,"HONK.",.48*inch,H-1.95*inch,"Times-Bold",55,CORAL)
    para(c,"She expresses herself clearly, even on heavy-flow days.",.5*inch,H-2.32*inch,3.25*inch,"Times-Italic",15,20,MIST)
    c.setFillColor(PAPER); c.roundRect(4.25*inch,H-3.02*inch,3.76*inch,2.2*inch,12,fill=1,stroke=0); txt(c,"GOOSEFRABA'S SPACE",4.48*inch,H-1.18*inch,"Helvetica-Bold",9,track=1.15)
    c.setFillColor(CORAL); c.circle(7.7*inch,H-1.24*inch,5,fill=1,stroke=0); txt(c,"ONLINE",7.61*inch,H-1.29*inch,"Courier-Bold",5.5,CORAL,"right")
    for i,(k,v) in enumerate((("status:","migrating confidently"),("mood:","buoyant"),("route:","south pond -> wherever"))):
        yy=H-(1.6+i*.28)*inch; txt(c,k,4.48*inch,yy,"Courier-Bold",6.4,TEAL); txt(c,v,5.03*inch,yy,"Helvetica-Bold",8.3)
    txt(c,"TOP 4 FLOCK",4.48*inch,H-2.52*inch,"Courier-Bold",6,CORAL,track=.8)
    for i,L in enumerate("MPQC"):
        c.setFillColor((TEAL,CORAL,GOLD,SAGE)[i]); c.circle(5.58*inch+i*.43*inch,H-2.55*inch,10,fill=1,stroke=0); txt(c,L,5.58*inch+i*.43*inch,H-2.59*inch,"Helvetica-Bold",7,PAPER,"center")
    product(c,7.62*inch,H-2.3*inch,.29); c.setStrokeColor(Color(1,1,1,alpha=.2)); c.line(.5*inch,H-3.25*inch,W-.5*inch,H-3.25*inch)
    cols=(("FLOW","Soft structure under changing conditions. No surrender of pond authority required.",TEAL),("FLIGHT","Designed around range of motion, patrol continuity, and emergency migration.",CORAL),("FLOCK","Communicate boundaries clearly. Group honking remains optional.",GOLD))
    for i,(head,copy,color) in enumerate(cols):
        x=.5*inch+i*2.58*inch; c.setFillColor(color); c.circle(x+8,H-3.68*inch,8,fill=1,stroke=0); txt(c,head,x+24,H-3.75*inch,"Helvetica-Bold",12,PAPER,track=1.3); para(c,copy,x,H-4.1*inch,2.35*inch,"Helvetica",9.2,13,MIST)
    c.setFillColor(EGG); c.roundRect(.5*inch,1.2*inch,W-inch,2.48*inch,16,fill=1,stroke=0); txt(c,"PATROL DIRECTIONS",.76*inch,3.25*inch,"Courier-Bold",8,CORAL,track=1.2)
    dirs=("Center before dawn patrol.","Breathe across four counts.","Refuse unsolicited pond governance.","Move freely. Migrate confidently.")
    for i,s in enumerate(dirs):
        x=.78*inch+(i%2)*3.55*inch; y=2.82*inch-(i//2)*.82*inch; c.setFillColor(CORAL if i%2 else TEAL); c.circle(x+11,y+5,11,fill=1,stroke=0); txt(c,f"{i+1:02d}",x+11,y+2,"Courier-Bold",7,PAPER,"center"); txt(c,s,x+31,y,"Helvetica-Bold",9.4)
    footer(c,num,True)

def card(c,x,y,w,h,title,copy,bg,fg,accent,n):
    c.setFillColor(bg); c.setStrokeColor(Color(.09,.22,.23,alpha=.22)); c.roundRect(x,y,w,h,13,fill=1,stroke=1)
    txt(c,"GOOSEFRABA",x+.24*inch,y+h-.34*inch,"Helvetica-Bold",9,fg,track=1.5); txt(c,n,x+w-.23*inch,y+h-.34*inch,"Courier-Bold",7,accent,"right")
    feather(c,x+.25*inch,y+h-.78*inch,min(74,w*.38),accent,-5); para(c,title,x+.24*inch,y+h-1.25*inch,w-.48*inch,"Times-Bold",23,25,fg,3)
    para(c,copy,x+.25*inch,y+.86*inch,w-.5*inch,"Helvetica",9.3,13,fg,5); txt(c,"FIELD AFFIRMATION / CUT ALONG MARKS",x+.24*inch,y+.22*inch,"Courier",5.8,accent,track=.55)

def cards(c,num=None):
    c.setFillColor(PAPER); c.rect(0,0,W,H,fill=1,stroke=0); txt(c,"GOOSEFRABA / PATROL AFFIRMATION CARDS",.32*inch,H-.25*inch,"Courier-Bold",6.5,track=1)
    mx=.34*inch; my=.38*inch; gap=.16*inch; cw=(W-2*mx-gap)/2; ch=(H-2*my-gap)/2
    data=(("MOVE FREELY.","Your route is not a request. The body may change conditions without surrendering command.",EGG,INK,TEAL),("MIGRATE CONFIDENTLY.","The weather may revise itself. Your jurisdiction remains legible from altitude.",DEEP,PAPER,GOLD),("HEAVY-FLOW DAY.","Patrol continues at your pace. Efficiency is not a moral obligation.",CORAL,INK,PAPER),("CLEAR EXPRESSION.","Honking is available but not mandatory. A boundary stated once is still a boundary.",MIST,INK,CORAL))
    for i,d in enumerate(data):
        x=mx+(i%2)*(cw+gap); y=my+(1-i//2)*(ch+gap); card(c,x,y,cw,ch,*d,f"0{i+1}"); marks(c,x,y,cw,ch,7)
    if num: txt(c,f"{num:02d}",W-.25*inch,.13*inch,"Courier-Bold",6.5,SOFT,"right")

def label(c,x,y,w,h,title,sub,bg,fg,accent,style):
    c.setFillColor(bg); c.setStrokeColor(Color(.09,.22,.23,alpha=.3)); c.roundRect(x,y,w,h,12,fill=1,stroke=1)
    if style%2==0:
        c.setFillColor(accent); c.circle(x+.34*inch,y+h/2,.16*inch,fill=1,stroke=0); feather(c,x+.22*inch,y+h/2,25,fg,-25); tx=x+.68*inch
    else: product(c,x+.48*inch,y+h/2,.18); tx=x+.82*inch
    txt(c,"GOOSEFRABA",tx,y+h-.36*inch,"Helvetica-Bold",7.8,accent,track=1.1); para(c,title,tx,y+h-.72*inch,w-(tx-x)-.2*inch,"Times-Bold",15,17,fg,2); txt(c,sub,tx,y+.22*inch,"Courier",5.8,fg,track=.35)

def labels(c,num=None):
    c.setFillColor(EGG); c.rect(0,0,W,H,fill=1,stroke=0); txt(c,"GOOSEFRABA / FIELD LABELS",.42*inch,H-.34*inch,"Courier-Bold",7,track=1.1)
    txt(c,"Print at 100%. Cut by hand. Apply to objects with inexplicable wings.",W-.42*inch,H-.34*inch,"Helvetica",6.6,SOFT,"right")
    mx=.43*inch; top=H-.66*inch; gx=.18*inch; gy=.15*inch; lw=(W-2*mx-gx)/2; lh=2.35*inch
    data=(("MOVE FREELY.","MIGRATION-GRADE CONFIDENCE",PAPER,INK,TEAL),("HEAVY-FLOW PATROL","ROUTE CONTINUITY SYSTEM",DEEP,PAPER,GOLD),("THIS PRODUCT HAS WINGS","COPYWRITER DECLINES COMMENT",BLUSH,INK,CORAL),("SEASONAL DISCOMFORT","DENIED BOARDING",CORAL,INK,PAPER),("CLEAR EXPRESSION","HONKING REMAINS OPTIONAL",MIST,INK,DEEP),("POND JURISDICTION","MAINTAINED AT ALL ALTITUDES",SAGE,INK,PAPER),("SOFT CONFIDENCE","BREEZE THROUGH THE FEATHERS",PAPER,INK,GOLD),("PROFILE STATUS: ONLINE","UNSTABLE WATERFOWL INTELLIGENCE",INK,PAPER,CORAL))
    for i,d in enumerate(data):
        x=mx+(i%2)*(lw+gx); y=top-(i//2+1)*lh-(i//2)*gy; label(c,x,y,lw,lh,*d,i); marks(c,x,y,lw,lh,6)
    if num: txt(c,f"{num:02d}",W-.25*inch,.13*inch,"Courier-Bold",6.5,SOFT,"right")

def field(c,name,x,y,w,h,border=TEAL,multi=True,size=9):
    c.acroForm.textfield(name=name,tooltip=name.replace("_"," ").title(),x=x,y=y,width=w,height=h,borderStyle="solid",borderWidth=1,borderColor=border,fillColor=PAPER,textColor=INK,forceBorder=True,fontName="Helvetica",fontSize=size,fieldFlags=4096 if multi else 0)

def chain_letter(c,num=None):
    c.setFillColor(EGG); c.rect(0,0,W,H,fill=1,stroke=0); c.setFillColor(DEEP); c.rect(0,H-1.48*inch,W,1.48*inch,fill=1,stroke=0)
    txt(c,"GOOSEFRABA'S SPACE / BULLETIN 001",.46*inch,H-.34*inch,"Courier-Bold",7,GOLD,track=1); txt(c,"COPY / PASTA / MIGRATE",.46*inch,H-1.02*inch,"Times-Bold",30,PAPER)
    txt(c,"a chain letter for friends with hands, keyboards, or wings",.48*inch,H-1.3*inch,"Helvetica",8.5,MIST); c.setFillColor(CORAL); c.roundRect(W-2.05*inch,H-.54*inch,1.55*inch,18,9,fill=1,stroke=0); txt(c,"CURRENTLY FORWARDING",W-1.275*inch,H-.485*inch,"Courier-Bold",5.5,PAPER,"center")
    info=("1. Write one line in any open block.","2. Copy the whole page, including everyone before you.","3. Pass it to another goose. Do not optimize the route.","4. When the blocks fill, read it aloud and build the paper chain.")
    for i,s in enumerate(info): txt(c,s,.5*inch+(i%2)*3.9*inch,H-1.78*inch-(i//2)*.27*inch,"Helvetica-Bold" if i in (0,2) else "Helvetica",7.3)
    fw=3.62*inch; fh=1.23*inch; sy=H-3.62*inch; colors=(TEAL,CORAL,GOLD,SAGE,DEEP,CORAL)
    prompts=("PASTE 01 / WHAT ARE YOU CARRYING?","PASTE 02 / WHAT SHOULD THE FLOCK COPY?","PASTE 03 / WHAT SHOULD NOT REPLICATE?","PASTE 04 / LEAVE A ROUTE FOR THE NEXT GOOSE","PASTE 05 / ADD A RULE, RUMOR, OR REFUSAL","PASTE 06 / REMIX SOMETHING ALREADY HERE")
    for i,prompt in enumerate(prompts):
        x=.48*inch+(i%2)*3.9*inch; y=sy-(i//2)*1.48*inch; txt(c,prompt,x,y+fh+6,"Courier-Bold",5.8,colors[i],track=.35); field(c,f"chain_block_{i+1}",x,y,fw,fh,colors[i],True,8.5)
    c.setStrokeColor(Color(.09,.22,.23,alpha=.24)); c.line(.48*inch,1.35*inch,W-.48*inch,1.35*inch); txt(c,"CHAIN METADATA",.48*inch,1.15*inch,"Courier-Bold",6.3,CORAL,track=.8)
    txt(c,"origin",.48*inch,.88*inch,"Courier",6,SOFT); field(c,"chain_origin",.95*inch,.72*inch,1.55*inch,.32*inch,TEAL,False,7.5)
    txt(c,"current route",2.75*inch,.88*inch,"Courier",6,SOFT); field(c,"chain_route",3.55*inch,.72*inch,1.65*inch,.32*inch,CORAL,False,7.5)
    txt(c,"next goose",5.45*inch,.88*inch,"Courier",6,SOFT); field(c,"chain_next_goose",6.14*inch,.72*inch,1.68*inch,.32*inch,GOLD,False,7.5); footer(c,num)

def chain_strip(c,x,y,w,h,prompt,index,accent):
    c.setFillColor(PAPER if index%2==0 else EGG)
    c.setStrokeColor(accent); c.setLineWidth(1)
    c.roundRect(x,y,w,h,8,fill=1,stroke=1)
    c.setFillColor(accent); c.rect(x,y,.18*inch,h,fill=1,stroke=0)
    txt(c,f"{index+1:02d}",x+.28*inch,y+h-.28*inch,"Courier-Bold",6,accent)
    txt(c,prompt,x+.68*inch,y+h-.3*inch,"Helvetica-Bold",8,INK)
    txt(c,"WRITE / COPY / LINK / PASS",x+w-.22*inch,y+h-.28*inch,"Courier-Bold",5.2,accent,"right",.45)
    c.setStrokeColor(Color(.09,.22,.23,alpha=.32)); c.setLineWidth(.6)
    c.line(x+.7*inch,y+.25*inch,x+w-.25*inch,y+.25*inch)
    c.line(x+.7*inch,y+.48*inch,x+w-.25*inch,y+.48*inch)
    feather(c,x+w-.68*inch,y+.5*inch,33,accent,-8)

def construction_chain(c,num=None):
    c.setFillColor(PAPER); c.rect(0,0,W,H,fill=1,stroke=0)
    txt(c,"GOOSEFRABA / HARDCORE CONSTRUCTION PAPER SOCIAL GRAPH",.42*inch,H-.28*inch,"Courier-Bold",6.6,DEEP,track=.82)
    txt(c,"Print on loud paper. Write. Cut. Loop. Staple or tape. Pass the flock forward.",.42*inch,H-.52*inch,"Helvetica-Bold",7.6,CORAL)
    prompts=("CURRENT MOOD","ROUTE STATUS","ONE THING THE FLOCK NEEDS","A RULE WORTH BREAKING","A RULE WORTH KEEPING","WHAT THE POND SAID","WHO GETS THE KEYS","ADD YOUR OWN COPY PASTA")
    accents=(TEAL,CORAL,GOLD,SAGE,DEEP,CORAL,TEAL,GOLD)
    x=.42*inch; w=W-.84*inch; h=1.09*inch; top=H-.79*inch; gap=.08*inch
    for i,prompt in enumerate(prompts):
        y=top-(i+1)*h-i*gap
        chain_strip(c,x,y,w,h,prompt,i,accents[i])
        marks(c,x,y,w,h,5)
    if num: txt(c,f"{num:02d}",W-.25*inch,.13*inch,"Courier-Bold",6.5,SOFT,"right")

PAGES=(poster,broadside,cards,labels,chain_letter,construction_chain)

def make_pdf(path,pages,numbered=False):
    c=canvas.Canvas(str(path),pagesize=letter,pageCompression=1)
    c.setTitle("Goosefraba Print Pack")
    c.setAuthor("Goosefraba Field Office")
    c.setSubject("Migratory wellness artifacts for unstable waterfowl intelligence")
    for i,page in enumerate(pages,1):
        page(c,i if numbered else None)
        c.showPage()
    c.save()

def main():
    jobs=(
        ("goosefraba-print-pack-letter.pdf",PAGES,True),
        ("goosefraba-poster-letter.pdf",(poster,),False),
        ("goosefraba-product-broadside-letter.pdf",(broadside,),False),
        ("goosefraba-patrol-cards-letter.pdf",(cards,),False),
        ("goosefraba-label-sheet-letter.pdf",(labels,),False),
        ("goosefraba-copy-pasta-chain-letter-fillable.pdf",(chain_letter,),False),
        ("goosefraba-construction-paper-chain-letter.pdf",(construction_chain,),False),
    )
    for name,pages,numbered in jobs:
        make_pdf(OUT/name,pages,numbered)
        print(OUT/name)

if __name__=="__main__":
    main()
