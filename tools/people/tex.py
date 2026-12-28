import bpy,sys,glob,os,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from look import WORK
D=WORK+'tex/'; os.makedirs(D,exist_ok=True)
for f in glob.glob(WORK+'rocketbox/Assets/Avatars/*/*/Textures/*.tga'):
    o=D+os.path.basename(f)[:-4]+'.png'
    if os.path.exists(o): continue
    im=bpy.data.images.load(f); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=(a.reshape(h,w,4)[::-1]*255+.5).astype(np.uint8); cv2.imwrite(o,a[...,[2,1,0,3]] if 'opacity' in o else a[...,[2,1,0]],[cv2.IMWRITE_PNG_COMPRESSION,1])
