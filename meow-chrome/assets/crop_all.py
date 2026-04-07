"""
crop_all.py — Crop semua sprite dari 3 file gambar
- atas.png:    2048x743,  4 rows x 12 cols → idle, idle2, blink, drowsy
- bawah.png:   2048x1314, 4 rows x 6 cols  → eat, angry, sleep, walk
- sprite-sheet-6x6-transparent.png: 2048x2048, 6 rows x 6 cols → walk cycle
"""
from PIL import Image
import numpy as np, os

OUT = 'sprites'
os.makedirs(OUT, exist_ok=True)

def remove_black(img, threshold=35):
    arr = np.array(img.convert('RGBA'))
    r,g,b,a = arr[:,:,0],arr[:,:,1],arr[:,:,2],arr[:,:,3]
    mask = (r < threshold) & (g < threshold) & (b < threshold)
    arr[mask, 3] = 0
    return Image.fromarray(arr)

def auto_trim(img, pad=10):
    arr = np.array(img)
    alpha = arr[:,:,3]
    rows = np.any(alpha > 20, axis=1)
    cols = np.any(alpha > 20, axis=0)
    if not rows.any(): return img
    r0,r1 = np.where(rows)[0][[0,-1]]
    c0,c1 = np.where(cols)[0][[0,-1]]
    h,w = arr.shape[:2]
    return img.crop((max(0,c0-pad), max(0,r0-pad), min(w,c1+pad+1), min(h,r1+pad+1)))

def make_square(img, size=128):
    img = auto_trim(img)
    img.thumbnail((size, size), Image.LANCZOS)
    out = Image.new('RGBA', (size, size), (0,0,0,0))
    out.paste(img, ((size-img.width)//2, (size-img.height)//2), img)
    return out

def crop_grid(filepath, cols, rows):
    sheet = Image.open(filepath).convert('RGBA')
    W, H = sheet.size
    fw, fh = W//cols, H//rows
    print(f'  {filepath}: {W}x{H}, cell={fw}x{fh}')
    cells = []
    for row in range(rows):
        for col in range(cols):
            cell = sheet.crop((col*fw, row*fh, (col+1)*fw, (row+1)*fh))
            cell = remove_black(cell)
            cell = make_square(cell, 128)
            cells.append(cell)
    return cells, cols

def make_gif(frames, path, duration):
    if not frames: return
    frames[0].save(path, save_all=True, append_images=frames[1:],
                   loop=0, duration=duration, disposal=2, optimize=False)
    print(f'  ✅ {path} ({len(frames)}f @ {duration}ms)')

print('=== atas.png (4 rows x 12 cols) ===')
# Row 0: idle duduk (12 frame)
# Row 1: idle variasi / walk duduk (12 frame)
# Row 2: blink / mata setengah (12 frame)
# Row 3: drowsy / ngantuk (12 frame)
atas, atas_cols = crop_grid('atas.png', 12, 4)

print('\n=== bawah.png (4 rows x 6 cols) ===')
# Row 0: eat makan + hearts (6 frame)
# Row 1: angry/neglected marah (6 frame)
# Row 2: sleep tidur + ZZZ (6 frame)
# Row 3: walk/run jalan (6 frame)
bawah, bawah_cols = crop_grid('bawah.png', 6, 4)

print('\n=== sprite-sheet-6x6 (6 rows x 6 cols) ===')
# Semua walk cycle
sprite6, s6_cols = crop_grid('sprite-sheet-6x6-transparent.png', 6, 6)

print('\n=== Building GIFs ===')

# IDLE — atas row 0, frame 0-5 (6 frame cukup)
make_gif(atas[0:6],   f'{OUT}/idle.gif',      200)

# PURR — atas row 0, frame 6-11 (variasi idle senang)
make_gif(atas[6:12],  f'{OUT}/purr.gif',      180)

# BLINK — atas row 2, frame 0-11
make_gif(atas[24:36], f'{OUT}/blink.gif',     120)

# SLEEP/DROWSY — atas row 3 + bawah row 2
drowsy = atas[36:42]
sleep_frames = bawah[12:18]
make_gif(drowsy + sleep_frames, f'{OUT}/sleep.gif', 350)

# EAT — bawah row 0
make_gif(bawah[0:6],  f'{OUT}/eat.gif',       110)

# NEGLECTED/ANGRY — bawah row 1
make_gif(bawah[6:12], f'{OUT}/neglected.gif', 140)

# WALK — bawah row 3 + sprite6 rows 1-2 (walk cycle terbaik)
walk_bawah = bawah[18:24]
walk_sprite = sprite6[6:18]  # row 1-2 dari sprite6
make_gif(walk_bawah + walk_sprite, f'{OUT}/walk.gif', 80)

# HAPPY — atas row 1 (variasi gerak)
make_gif(atas[12:18], f'{OUT}/happy.gif',     100)

# STRETCH — atas row 1 frame 6-11
make_gif(atas[18:24], f'{OUT}/stretch.gif',   150)

# Static idle PNG
atas[0].save(f'{OUT}/idle.png')
print(f'  ✅ {OUT}/idle.png')

print('\n🐾 Done! Reload extension di chrome://extensions/')
