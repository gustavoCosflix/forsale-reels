import time,sys,openvino_genai as g
from PIL import Image
p=g.Text2ImagePipeline('klein','CPU')
D='Vertical 3D animated film still of a cute Brazilian caramel mixed-breed dog mascot, short golden caramel fur, floppy ears, big expressive brown eyes, wearing a plain bright orange bandana tied around his neck, bare head, standing upright like a person, '
E=', soft warm cinematic light, detailed fur, plain blurred background with empty space at the top, no text, no letters'
G='a tiny fluffy gray tabby kitten with white paws and big blue eyes'
F=', neutral closed mouth'
H=", full body, exactly two arms"
P={
"G1":D+"shocked worried face, wide eyes, both paws on his cheeks"+F+", in a living room standing behind an open empty cardboard box"+H+", soft morning light"+E,
"G2":D+"confused disappointed face"+F+", kneeling on a rug in front of a sofa, holding up one single striped sock with one paw"+H+E,
"G3":D+"tender relieved face"+F+", leaning over an open cardboard box, inside the box "+G+" sleeps curled up on a soft blanket, warm light"+E,
"G4":D+"happy curious gentle closed smile, looking at the camera"+F+", holding "+G+" in his arms against his chest, the kitten looks at the camera"+H+", living room with a few golden balloons"+E,
"H1b":D+"disappointed deadpan face looking at the camera"+F+", holding out in his open paws one tiny miniature round gray plush pet bed cushion the size of a cupcake, presenting it to the camera"+H+", living room"+E,
"G3b":D+"tender relieved face looking down"+F+", standing behind an open cardboard box, inside the box "+G.replace(' and big blue eyes','')+" is fast asleep with eyes closed, curled up on a soft beige blanket, warm light"+E,
"H1":D+"disappointed deadpan face looking at the camera"+F+", standing behind a ridiculously tiny doll-sized pet bed on the floor, the bed is as small as his foot, an open cardboard delivery box beside"+H+", living room"+E,
"H2":D+"focused smart face"+F+", holding a long yellow measuring tape stretched between his two paws"+H+", living room"+E,
"H3":D+"surprised worried face"+F+", standing at a wooden table with a small closed plain brown cardboard box on the left and a tall pile of gold coins on the right"+H+E,
"H4":D+"curious attentive face looking down at the phone"+F+", holding a plain dark smartphone with both paws, the back of the phone faces the camera"+H+", living room"+E}
for k in (sys.argv[1:] or P):
    t=time.time();im=p.generate(P[k],width=576,height=1024,num_inference_steps=4,generator=g.CppStdGenerator(int(__import__('os').environ['SEM'])))
    Image.fromarray(im.data[0]).save(f'dog_{k}_{__import__('os').environ['SEM']}.png');print(k,round(time.time()-t),flush=True)
