import time,sys,openvino_genai as g
from PIL import Image
p=g.Text2ImagePipeline('klein','CPU')
D='Vertical 3D animated film still of a cute Brazilian caramel mixed-breed dog mascot, short golden caramel fur, floppy ears, big expressive brown eyes, wearing a plain bright orange bandana tied around his neck, bare head, standing upright like a person, '
E=', soft warm cinematic light, detailed fur, plain blurred background with empty space at the top, no text, no letters'
G='a tiny fluffy gray tabby kitten with white paws and big blue eyes'
F=', neutral closed mouth'
P={
"E1":D+"surprised raised eyebrows, looking at the kitten"+F+", sitting at a low wooden table, next to him "+G+" proudly holding a small blank sheet of paper with a few crayon scribbles, exactly two arms, daylight, cozy living room"+E,
"E2":"Vertical 3D animated film still, "+G+" standing on a wooden table pushing a blue ceramic mug to the very edge of the table with one paw, mischievous look at the camera, closed mouth, daylight, cozy kitchen, soft warm cinematic light, detailed fur, blurred background with empty space at the top, no text, no letters",
"E3":D+"resigned bored face, eyes looking up"+F+", sitting on a rug, "+G+" sleeping curled up on top of his head, exactly two arms, daylight, cozy living room"+E,
"E4":D+"tender loving gentle smile, looking down at the kitten"+F+", sitting on the rug, "+G+" leaning against his chest and looking up at him, exactly two arms, golden sunset light, cozy living room"+E,
"F1":D+"excited happy gentle closed smile, looking at the camera"+F+", sitting on a sofa with "+G+" beside him, small golden string lights and a few golden balloons behind, exactly two arms, night, cozy living room"+E,
"F2":D+"tender emotional look, looking down"+F+", kneeling next to an open brown cardboard box, "+G+" peeking out of the box looking up at him, exactly two arms, night, warm lamp light, small golden string lights behind, cozy living room"+E,
"F3":D+"happy peaceful face with eyes closed"+F+", touching foreheads with "+G+" on a rug, side view, exactly two arms, night, warm lamp light, small golden string lights behind"+E,
"F4":D+"joyful gentle closed smile, looking at the camera"+F+", standing by a big window at night with "+G+" sitting on his shoulder, colorful distant fireworks outside, exactly two arms, cozy living room"+E}
for k in (sys.argv[1:] or P):
    t=time.time();im=p.generate(P[k],width=576,height=1024,num_inference_steps=4,generator=g.CppStdGenerator(int(__import__('os').environ['SEM'])))
    Image.fromarray(im.data[0]).save(f'dog_{k}_{__import__('os').environ['SEM']}.png');print(k,round(time.time()-t),flush=True)
