"""Create contact sheets for actual human/model visual inspection, not auto-pass."""
from common import *
from PIL import Image,ImageDraw,ImageFont

SELECTION={9:'a',10:'b',12:'e',13:'d',14:'b',15:'b',16:'ac',17:'bc',18:'ce',19:'abcdg',20:'fg',24:'f',25:'acf',26:'d',28:'a',29:'cd',30:'b'}
def make():
    out=ROOT/'artifacts/paper_figures_v4/qa';out.mkdir(parents=True,exist_ok=True);records=[]
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
    files=[('independent',f'figures/paper_v4/individual_panels/Fig_{n:02}/Fig_{n:02}_{letter}.png') for n,letters in SELECTION.items() for letter in letters]
    files += [('auxiliary',f'figures/paper_v4/auxiliary_boards/{fid}.png') for fid in ['Original_Performance_01','Original_Performance_02','Original_Performance_03','Selected_2193_Complete','Candidate_c44_Full_Evidence','Query_Q4','Relation_hostedBy','Relation_bounds','Relation_pairedWith','Spatial_2193_Complete','Transition_All_Strata','R04_Thresholds']]
    files += [('auxiliary','figures/paper_v3/auxiliary_boards/S08.png'),('auxiliary','figures/paper_v3/auxiliary_boards/S12.png')]
    for offset in range(0,len(files),4):
        canvas=Image.new('RGB',(1900,2300),'#edf2f3');d=ImageDraw.Draw(canvas);members=[]
        for i,(group,p) in enumerate(files[offset:offset+4]):
            a=Image.open(path(p)).convert('RGB');a.thumbnail((925,1090));x=i%2*950;y=i//2*1150;canvas.paste(a,(x+(950-a.width)//2,y+45));d.text((x+10,y+10),Path(p).stem,fill='#22404a',font=font);members.append(dict(group=group,path=p,sha256=sha(p)))
        name=f'QA_{offset//4+1:02}.jpg';canvas.save(out/name,quality=95);records.append(dict(sheet=rel(out/name),members=members))
    dump(out/'members.json',records);print('Prepared',len(records),'review sheets;',len(files),'images. Visual inspection still required.',flush=True)

if __name__=='__main__':make()
