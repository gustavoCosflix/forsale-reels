from PIL import Image
I='../ia/dog_'
for k,f,l in [('a1','o0_21',520),('a2','c0',430),('a3','a0',576),('a4','A4_21',576),('b1','B1_21',576),('b2','B2_21',540),('b3','B3_21',500),('b4','B4_21',520)]:
    im=Image.open(f'{I}{f}.png').convert('RGB');h=round(l*832/480);h=min(h,im.height);l=min(l,round(h*480/832))
    x=(im.width-l)//2;y=min(max(0,int((im.height-h)*.6)),im.height-h)
    im.crop((x,y,x+l,y+h)).save(f'q_{k}.png');print(k,im.size,l,h)
