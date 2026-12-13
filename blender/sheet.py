# blender -b -P sheet.py -- out.png img1 img2 ...   (2-column contact sheet)
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
out, files = a[0], a[1:]
ims = [bpy.data.images.load(f) for f in files]
w, h = ims[0].size
cols = 2; rows = (len(ims) + 1) // 2
buf = np.zeros((h * rows, w * cols, 4), dtype=np.float32)
for i, im in enumerate(ims):
    px = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)[:h, :w]
    r = rows - 1 - i // cols; c = i % cols
    buf[r * h:(r + 1) * h, c * w:(c + 1) * w] = px
img = bpy.data.images.new('sheet', w * cols, h * rows)
img.pixels = buf.ravel(); img.filepath_raw = out; img.file_format = 'PNG'; img.save()
