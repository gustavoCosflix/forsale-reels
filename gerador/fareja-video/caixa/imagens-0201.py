import time,sys,openvino_genai as g
from PIL import Image
p=g.Text2ImagePipeline('klein','CPU')
D='Vertical 3D animated film still of a cute Brazilian caramel mixed-breed dog mascot, short golden caramel fur, floppy ears, big expressive brown eyes, wearing a plain bright orange bandana tied around his neck, bare head, standing upright like a person, '
E=', soft warm cinematic light, detailed fur, plain blurred background with empty space at the top, no text, no letters'
G='a tiny fluffy gray tabby kitten with white paws and big blue eyes'
F=', neutral closed mouth'
H=", full body, exactly two arms"
K=G.replace(' and big blue eyes','')
P={
"J1":D+"hopeful face with raised eyebrows looking down at the kitten"+F+", crouching on a rug beside "+G+" who sits with its head turned away, ignoring him"+H+", living room"+E,
"J2":D+"confused disappointed face with droopy ears"+F+", sitting on a rug, next to him "+K+" sits with its back turned to him and to the camera, seen from behind, tail on the rug"+H+", living room"+E,
"J3":D+"happily surprised wide eyes"+F+", kneeling on a rug, holding up one single round golden cookie in one paw, in front of him "+G+" stretches up toward the cookie with excited eyes"+H+", living room"+E,
"J4":D+"happy proud gentle closed smile, looking at the camera"+F+", holding "+G+" in his arms against his chest, the kitten hugs one round golden cookie with its front paws"+H+", cozy living room"+E,
"L1":D+"shocked worried face, wide eyes looking at the camera"+F+", holding an open completely empty brown leather wallet upside down with both paws"+H+", living room"+E,
"L2":D+"embarrassed guilty face looking at the camera"+F+", standing in the middle of many stacked plain brown cardboard boxes piled high around him"+H+", living room"+E,
"L3":D+"concentrated serious face looking down"+F+", sitting at a wooden table writing with a pencil in one paw on a small open blank notebook"+H+", desk lamp"+E,
"L4":D+"curious friendly face with raised eyebrows, looking at the camera"+F+", hugging one pink ceramic piggy bank against his chest with both paws"+H+", living room"+E}
for k in (sys.argv[1:] or P):
    t=time.time();im=p.generate(P[k],width=576,height=1024,num_inference_steps=4,generator=g.CppStdGenerator(int(__import__('os').environ['SEM'])))
    Image.fromarray(im.data[0]).save(f'dog_{k}_{__import__('os').environ['SEM']}.png');print(k,round(time.time()-t),flush=True)
