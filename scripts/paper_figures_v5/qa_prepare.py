"""Prepare readable review copies. Does not mark visual acceptance."""
from common import *
from PIL import Image,ImageDraw,ImageFont

SELECT={9:'a',10:'b',12:'cf',13:'d',14:'b',15:'b',16:'ac',17:'ac',18:'ab',19:'abcdg',20:'efg',24:'l',25:'df',26:'d',28:'a',29:'cd',30:'b'}
def run():
    out=ROOT/'artifacts/paper_figures_v5/qa';out.mkdir(parents=True,exist_ok=True);records=[]
    for n in range(7,31):
        p=FIG/'main'/f'Fig_{n:02}.png';a=Image.open(p);a.thumbnail((1300,1900));a.save(out/p.name);records.append(dict(group='main',path=rel(p),sha256=sha(p),preview=rel(out/p.name)))
    files=[('independent',FIG/'individual_panels'/f'Fig_{n:02}'/f'Fig_{n:02}_{letter}.png') for n,letters in SELECT.items() for letter in letters]
    files += [('auxiliary',p) for p in sorted((FIG/'auxiliary_boards').glob('*.png'))]
    files += [('auxiliary',ROOT/f'figures/paper_v3/auxiliary_boards/{fid}.png') for fid in ['S08','S12']]
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
    for off in range(0,len(files),2):
        canvas=Image.new('RGB',(1600,2100),'#edf2f3');d=ImageDraw.Draw(canvas);members=[]
        for i,(group,p) in enumerate(files[off:off+2]):
            a=Image.open(p).convert('RGB');a.thumbnail((1560,995));canvas.paste(a,((1600-a.width)//2,i*1050+45));d.text((12,i*1050+12),p.stem,font=font,fill='#25424b');members.append(dict(group=group,path=rel(p),sha256=sha(p)))
        name=f'Detail_{off//2+1:02}.jpg';canvas.save(out/name,quality=94);records.append(dict(preview=rel(out/name),members=members))
    dump(out/'members.json',records);print('QA PREPARED; inspection required',len(records),flush=True)

if __name__=='__main__':run()
