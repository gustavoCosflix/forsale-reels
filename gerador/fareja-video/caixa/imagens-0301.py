import time,sys,openvino_genai as g
from PIL import Image
p=g.Text2ImagePipeline('klein','CPU')
D='Vertical 3D animated film still of a cute Brazilian caramel mixed-breed dog mascot, short golden caramel fur, floppy ears, big expressive brown eyes, wearing a plain bright orange bandana tied around his neck, bare head, standing upright like a person, '
E=', soft warm cinematic light, detailed fur, plain blurred background with empty space at the top, no text, no letters'
G='a tiny fluffy gray tabby kitten with white paws and big blue eyes'
F=', neutral closed mouth'
H=", full body, exactly two arms"
K=G.replace(' and big blue eyes','')
U=D.replace("wearing a plain bright orange bandana tied around his neck, ","bare neck with nothing around it, ")
P={
"M1":U+"worried sad face with raised eyebrows, looking at the camera"+F+", both paws touching his own bare furry neck"+H+", bedroom"+E,
"M2":U+"worried searching face looking down"+F+", standing beside a wicker laundry basket full of plain folded towels, one paw lifting a white towel"+H+", bedroom"+E,
"M3":U+"very surprised face with wide eyes looking down at the kitten"+F+", standing upright on his hind legs on a rug with his arms relaxed, smooth furry belly, beside "+G+", the kitten wears a bright orange bandana tied around its neck and sits proudly"+H+", living room"+E,
"M4":U+"tender happy closed smile, looking at the camera"+F+", holding "+G+" in his arms against his chest, the kitten wears a bright orange bandana around its neck"+H+", cozy living room"+E,
"N1":D+"friendly clever smiling face with one raised eyebrow, looking at the camera"+F+", sitting on a couch, holding one plain black rectangular smartphone upright in front of his chest with both paws"+H+", living room"+E,
"N2":D+"excited happy face"+F+", standing behind a small metal shopping cart overflowing with plain brown cardboard boxes, both paws on the cart handle"+H+", living room"+E,
"N3":D+"anxious impatient face with wide eyes staring at the phone"+F+", sitting on a couch holding one plain black smartphone close to his face with both paws"+H+", living room"+E,
"N4":D+"confused puzzled face looking at the camera"+F+", sitting on a rug beside one open plain brown cardboard box, one paw on the box"+H+", living room"+E}
for k in (sys.argv[1:] or P):
    t=time.time();im=p.generate(P[k],width=576,height=1024,num_inference_steps=4,generator=g.CppStdGenerator(int(__import__('os').environ['SEM'])))
    Image.fromarray(im.data[0]).save(f'dog_{k}_{__import__('os').environ['SEM']}.png');print(k,round(time.time()-t),flush=True)
