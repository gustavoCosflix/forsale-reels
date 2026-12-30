import time,sys,openvino_genai as g
from PIL import Image
p=g.Text2ImagePipeline('klein','CPU')
D='Vertical 3D animated film still of a cute Brazilian caramel mixed-breed dog mascot, short golden caramel fur, floppy ears, big expressive brown eyes, wearing a plain bright orange bandana tied around his neck, bare head, standing upright like a person, '
E=', soft warm cinematic light, detailed fur, plain blurred background with empty space at the top, no text, no letters'
G='a tiny fluffy gray tabby kitten with white paws and big blue eyes'
F=', neutral closed mouth'
P={
"P1":D+"very hot exhausted melting face, half closed eyes, ears drooping"+F+", slumped on a sofa in front of a small electric fan, a few sweat drops on his forehead, exactly two arms, bright hot summer daylight, living room"+E,
"P2":D+"amazed face, wide eyes looking up at the box"+F+", standing in a sunny green backyard next to a huge closed plain brown cardboard box much taller than him, "+G+" standing beside his feet, exactly two arms, bright summer daylight, hedge behind"+E,
"P3":D+"excited joyful gentle closed smile, looking at the camera"+F+", full body, one arm raised high to the side presenting something above him, exactly two arms, isolated on a plain solid flat bright chroma key green background, green screen, even light, no shadow, no floor, no text, detailed fur",
"P4":D+"happy proud gentle closed smile, looking at the camera"+F+", full body, "+G+" sitting beside his feet looking up, one arm raised pointing up, exactly two arms, isolated on a plain solid flat bright chroma key green background, green screen, even light, no shadow, no floor, no text, detailed fur",
"P5":D+"eager excited gentle closed smile, looking at the camera"+F+", full body, wearing a round blue and white striped inflatable swim ring around his waist, exactly two arms, isolated on a plain solid flat bright chroma key green background, green screen, even light, no shadow, no floor, no text, detailed fur",
"PF":"Vertical 3D animated film still background, empty sunny backyard with a wide flat green lawn, low hedge and wooden fence far behind, blue summer sky with small clouds, nobody, no pool, no objects, bright soft daylight, no text"}
for k in (sys.argv[1:] or P):
    t=time.time();im=p.generate(P[k],width=576,height=1024,num_inference_steps=4,generator=g.CppStdGenerator(int(__import__('os').environ['SEM'])))
    Image.fromarray(im.data[0]).save(f'dog_{k}_{__import__('os').environ['SEM']}.png');print(k,round(time.time()-t),flush=True)
