"""draw.py: paints the flat 'drawing' of the demo from outline.py, so that no foreign picture is in the package"""
import outline as O; from PIL import Image,ImageDraw
def flat(P,c=424): return [(c,p[1]) if p[0]=='c' else p for p in P]
def main(out='drawing.png'):
    im=Image.new('RGB',(900,1100),(203,206,210)); q=ImageDraw.Draw(im); mir=lambda P,c:[(2*c-x,y) for x,y in P]; B=flat(O.BREAST)
    q.polygon(O.CAPE,fill=(52,72,112)); q.polygon(O.TEAR[0],fill=(203,206,210)); q.polygon([(292,452),(606,452),(620,600),(560,830),(340,830),(280,600)],fill=(58,54,60)); q.polygon([(276,1100),(616,1100),(556,970),(566,850),(330,850),(342,970)],fill=(140,138,134))
    q.ellipse((378,140,518,390),fill=(236,195,166)); q.polygon(B,fill=(120,132,150),outline=(200,160,74)); q.polygon(mir(B,424),fill=(112,124,142),outline=(200,160,74)); q.line(O.SWEEP,fill=(200,160,74),width=4); [q.line(r,fill=(200,160,74),width=4) for r in O.RAYS]
    P=O.PAD+[(735,520),(720,460)]; q.polygon(P,fill=(120,132,150),outline=(200,160,74)); q.polygon(mir(P,446),fill=(112,124,142),outline=(200,160,74))
    for i,y in enumerate((420,440,460)): q.arc((322-i*14,y-70,566+i*14,y+40+i*6),10,170,fill=(150,44,40),width=24)
    for L in O.LOCKS: q.line([p[:2] for p in L],fill=(74,50,34),width=20,joint='curve')
    im.save(out)
if __name__=='__main__': main()
