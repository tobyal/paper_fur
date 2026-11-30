from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
root=Path(__file__).resolve().parents[1]/"figures/v1"
files=sorted(root.glob("fig*.png"))
cols=3
w,h=520,320
sheet=Image.new("RGB",(cols*w,((len(files)+cols-1)//cols)*h),"#e7ebef")
draw=ImageDraw.Draw(sheet)
for i,p in enumerate(files):
    img=Image.open(p).convert("RGB")
    img.thumbnail((w-16,h-34))
    x=(i%cols)*w+(w-img.width)//2
    y=(i//cols)*h+28+(h-34-img.height)//2
    sheet.paste(img,(x,y))
    draw.text(((i%cols)*w+8,(i//cols)*h+8),p.stem,fill="#253448")
sheet.save(root/"contact_sheet.jpg",quality=90)
