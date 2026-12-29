import time,sys,openvino_genai as g
from PIL import Image
p=g.Text2ImagePipeline('klein','CPU')
D='Vertical 3D animated film still of a cute Brazilian caramel mixed-breed dog mascot, short golden caramel fur, floppy ears, big expressive brown eyes, wearing a plain bright orange bandana tied around his neck, bare head, standing upright like a person, '
E=', soft warm cinematic light, detailed fur, plain blurred background with empty space at the top, no text, no letters'
G='a tiny fluffy gray tabby kitten with white paws and big blue eyes'
F=', neutral closed mouth'
P={
'C1':D+'exhausted sleepy annoyed face with half closed eyes'+F+', lying in a dog bed at night, '+G+' sitting right next to his ear looking at him wide awake, exactly two arms, dark cozy bedroom, moonlight'+E,
'C2':D+'confused puzzled face, looking down'+F+', sitting on the rug next to an open brown cardboard box, '+G+' curled up happily inside the box, exactly two arms, night, cozy living room'+E,
'C3':'Vertical 3D animated film still, '+G+' sitting innocently on the floor beside a knocked over plant pot with spilled soil, looking straight at the camera, closed mouth, cozy living room, soft warm cinematic light, detailed fur, blurred background with empty space at the top, no text, no letters',
'C4':D+'awake with wide open eyes, resigned face'+F+', lying on his back on a sofa, '+G+' sleeping peacefully on his belly with eyes closed, exactly two arms, early morning light, cozy living room'+E,
'D1':D+'frightened face, ears down, wide eyes looking to the side'+F+', standing next to a window at night with colorful distant fireworks glow outside, exactly two arms, dark cozy living room'+E,
'D2':'Vertical 3D animated film still, close-up of '+G+' hiding under a beige blanket on a sofa, only its scared face visible, big wet eyes, closed mouth, night, cozy living room, soft warm lamp light, detailed fur, blurred background with empty space at the top, no text, no letters',
'D3':D+'protective loving face, eyes gently closed'+F+', sitting on a sofa hugging '+G+' tightly, a beige blanket around both of them, exactly two arms, night, warm lamp light'+E,
'D4':D+'calm sweet gentle smile, looking at the camera'+F+', sitting on a sofa with '+G+' sleeping leaning against him, night, warm lamp light, window with soft distant colorful fireworks glow behind'+E}
for k in (sys.argv[1:] or P):
    t=time.time();im=p.generate(P[k],width=576,height=1024,num_inference_steps=4,generator=g.CppStdGenerator(int(__import__('os').environ['SEM'])))
    Image.fromarray(im.data[0]).save(f'dog_{k}_{__import__('os').environ['SEM']}.png');print(k,round(time.time()-t),flush=True)
