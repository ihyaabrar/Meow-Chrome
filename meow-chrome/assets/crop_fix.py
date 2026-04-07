"""
crop_fix.py — Crop sprite sheet dengan auto-trim per cell
Mendeteksi bounding box konten di tiap cell dan crop dengan padding
"""
from PIL import Image
import numpy as np, os

INPUT = 'Gemini_Generated_Image_bz9zjgbz9zjgbz9z.png'
OUT   = 'sprites'
COLS  = 6
ROWS  = 8

# Row mapping (sesuai gambar yang dikirim):
# 0 = idle duduk
# 1 = idle variasi
# 2 = idle mata setengah / blink
# 3 = ngantuk / drowsy
# 4 = eat makan + hearts
# 5 = angry/neglected marah
# 6 = sleep tidur rebahan + ZZZ
# 7 = walk/run jalan

ANIMATIONS = {
    'idle':      {'rows': [0, 1], 'cols': range(6), 'duration': 200},
    'blink':     {'rows': [2],    'cols': range(6), 'duration': 120},
    'sleep':     {'rows': [3, 6], 'cols': range(6), 'duration': 350},
    'eat':       {'rows': [4],    'cols': range(6), 'duration': 110},
    'neglected': {'rows': [5],    'cols': range(6), 'duration': 140},
    'walk':      {'rows': [7],    'cols': range(6), 'duration': 75},
    'purr':      {'rows': [1],    'cols': range(6), 'duration': 150},
    'happy':     {'rows': [4],    'cols': [3,4,5,2,1,0], 'duration': 100},
}

def auto_trim(img_arr, pad=12):
    """Cari bounding box konten non-transparan, tambah padding"""
    alpha = img_arr[:,:,3]
    rows = np.any(alpha > 20, axis=1)
    cols = np.any(alpha > 20, axis=0)
    if not rows.any():
        return None
    rmin, rmax = np.where(rows)[0][[0,-1]]
    cmin, cmax = np.where(cols)[0][[0,-1]]
    h, w = img_arr.shape[:2]
    rmin = max(0, rmin - pad)
    rmax = min(h-1, rmax + pad)
    cmin = max(0, cmin - pad)
    cmax = min(w-1, cmax + pad)
    return (cmin, rmin, cmax+1, rmax+1)

def make_square(img, size=128):
    """Resize ke square dengan background transparan"""
    img.thumbnail((size, size), Image.LANCZOS)
    out = Image.new('RGBA', (size, size), (0,0,0,0))
    ox = (size - img.width)  // 2
    oy = (size - img.height) // 2
    out.paste(img, (ox, oy), img)
    return out

def main():
    print(f'Loading {INPUT}...')
    sheet = Image.open(INPUT).convert('RGBA')
    W, H  = sheet.size
    fw    = W // COLS
    fh    = H // ROWS
    print(f'Sheet: {W}x{H}, Cell: {fw}x{fh}, Grid: {COLS}x{ROWS}')

    os.makedirs(OUT, exist_ok=True)

    # Crop semua cell dengan auto-trim
    print('\nCropping cells...')
    cells = {}
    for row in range(ROWS):
        for col in range(COLS):
            x1 = col * fw
            y1 = row * fh
            cell = sheet.crop((x1, y1, x1+fw, y1+fh))
            arr  = np.array(cell)
            bbox = auto_trim(arr, pad=14)
            if bbox:
                trimmed = cell.crop(bbox)
            else:
                trimmed = cell
            cells[(row, col)] = make_square(trimmed, 128)

    # Preview: save semua cell individual
    frames_dir = os.path.join(OUT, 'cells')
    os.makedirs(frames_dir, exist_ok=True)
    for (row, col), img in cells.items():
        img.save(os.path.join(frames_dir, f'r{row}_c{col}.png'))
    print(f'  Saved {len(cells)} cells to {frames_dir}/')

    # Buat GIF per animasi
    print('\nBuilding GIFs...')
    for name, cfg in ANIMATIONS.items():
        frames = []
        for row in cfg['rows']:
            for col in cfg['cols']:
                if (row, col) in cells:
                    frames.append(cells[(row, col)])

        if not frames:
            print(f'  ⚠️  {name}: no frames')
            continue

        out_path = os.path.join(OUT, f'{name}.gif')
        frames[0].save(
            out_path,
            save_all=True,
            append_images=frames[1:],
            loop=0,
            duration=cfg['duration'],
            disposal=2,
            optimize=False,
        )
        print(f'  ✅ {name}.gif  ({len(frames)} frames @ {cfg["duration"]}ms)')

    # Static idle PNG
    cells[(0,0)].save(os.path.join(OUT, 'idle.png'))
    print(f'  ✅ idle.png')

    print(f'\n🐾 Done! Reload extension di chrome://extensions/')

if __name__ == '__main__':
    main()
