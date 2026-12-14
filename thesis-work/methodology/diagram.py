from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "TeaGuard_Methodology_Diagram.png"
SCALE = 2
W, H = 1800, 1012
image = Image.new("RGB", (W*SCALE, H*SCALE), "#F8F8F1")
d = ImageDraw.Draw(image)
ink, muted, green, deep = "#142B25", "#45625A", "#226748", "#12382C"
mint, pale, line_color, paper = "#DEECDF", "#EEF3E9", "#CDDCCE", "#FFFFFF"
fonts = Path("C:/Windows/Fonts")

def rect(box, fill, radius=0, outline=None):
    coords = tuple(n*SCALE for n in box)
    if radius:
        d.rounded_rectangle(coords, radius*SCALE, fill=fill, outline=outline, width=SCALE)
    else:
        d.rectangle(coords, fill=fill, outline=outline, width=SCALE)

def text(x, y, value, size, color=ink, bold=False):
    f = ImageFont.truetype(str(fonts / ("arialbd.ttf" if bold else "arial.ttf")), size*SCALE)
    assert x + d.textlength(value, font=f)/SCALE < W - 25, value
    d.text((x*SCALE,y*SCALE), value, font=f, fill=color, anchor="lt")
    return d.textlength(value,font=f)/SCALE

def label(x,y,value,color=green):
    return text(x,y,value,20,color,True)

def flow(points, arrow=True):
    d.line([(x*SCALE,y*SCALE) for x,y in points], fill=green, width=4*SCALE, joint="curve")
    if arrow:
        x,y = points[-1]
        d.polygon([(x*SCALE,y*SCALE),((x-14)*SCALE,(y-8)*SCALE),((x-14)*SCALE,(y+8)*SCALE)],fill=green)

def block(x,y,w,h,title,lines,fill):
    rect((x,y,x+w,y+h),fill,12)
    assert text(x+22,y+22,title,27,ink,True) <= w-44, title
    for i, value in enumerate(lines):
        assert text(x+22,y+63+i*30,value,23,muted) <= w-44, value

text(70,56,"TeaGuard methodology", 60, deep,True)
text(72,130,"Knowledge-based tea leaf disease prediction",29,muted)
label(73,206,"MODEL AND ONTOLOGY DEVELOPMENT")
rect((72,243,1728,354),pale,12)
rect((895,264,896,332),line_color)
text(94,267,"Image classifier",26,deep,True)
text(94,308,"3,572 labelled photos · preprocessing · MobileNetV2 transfer learning",23,muted)
text(921,267,"Tea disease ontology",26,deep,True)
text(921,308,"Handbook on Tea and expert input · OWL ontology with 21 SWRL rules",23,muted)

label(73,404,"DIAGNOSIS WORKFLOW")
block(72,451,322,124,"Leaf photograph",["288 × 288 RGB input"],paper)
block(72,606,322,153,"Field context",["Capture date and location","Maturity and symptoms"],paper)
block(452,451,434,124,"MobileNetV2",["Five class probabilities"],mint)
block(452,606,434,153,"Ontology + SPARQL",["14-day weather and season","Maturity and symptom matches"],mint)
flow([(399,513),(444,513)])
flow([(399,679),(444,679)])
flow([(892,513),(929,513),(929,605),(968,605)])
flow([(892,679),(929,679),(929,605)],False)

rect((976,480,1304,731),deep,12)
text(998,506,"Weighted fusion",28,paper,True)
for i, (weight, caption) in enumerate((("0.50","Image probability"),("0.20","Weather and season"),("0.15","Symptom match"),("0.15","Maturity match"))):
    y=561+i*37
    text(999,y,weight,24,"#D6EA91",True)
    assert text(1070,y,caption,22,paper) < 215
flow([(1310,605),(1365,605)])
rect((1373,480,1728,731),"#F0E5CE",12)
text(1395,507,"Diagnosis output",28,ink,True)
for i,t in enumerate(("Ranked disease candidates","Confirmed, possible","or uncertain","Rule-based explanation","Treatment guidance")):
    text(1395,562+i*31,t,23,muted)

rect((72,795,1728,864),pale,10)
text(94,818,"Healthy branch",23,green,True)
text(299,818,"If Healthy has the highest CNN probability and no symptoms are reported, TeaGuard returns Healthy directly.",23,ink)
rect((72,901,1728,902),line_color)
label(73,935,"EVALUATION")
text(250,932,"545 held-out images for the CNN",23,muted)
text(680,932,"462 separate images for the paired CNN vs. hybrid comparison",23,muted)
image.save(OUT,optimize=True)
print(OUT)

