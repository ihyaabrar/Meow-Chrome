"""
crop_gemini2.py — Crop Gemini_Generated_Image_bz9zjgbz9zjgbz9z.png
Grid: 6 cols x 8 rows, background hitam
"""
from PIL import Image
import os

INPUT  = 'Gemini_Generated_Image_bz9zjgbz9zjgbz9z.png'
OUT    = 'sprites'
COLS   = 6
ROWS   = 8

# Row mapping sesuai gambar:
# 0 = idle duduk (frame 0-5)
# 1 = idle variasi (frame 6-11)
# 2 = idle mata setengah (frame 12-17)
# 3 = ngantuk/drowsy (frame 18-23)
# 4 = eat makan + hearts (frame 24-29)
# 5 = angry/neglected marah (frame 30-35)
# 6 = sleep tidur rebahan + ZZZ (frame 36-41)
# 7 = walk/run jalan (frame 42-47)

ANIMATIONS = {
    'idle':      {'rows': [0],    'frames': [0,1,2,3,4,5],       'duration': 180},
    'purr':      {'rows': [1],    'frames': [6,7,8,9,10,11],     'duration': 150},
    'blink':     {'rows': [2],    'frames': [12,13,14,15,16,17], 'duration': 120},
    'sleep':     {'rows': [3,6],  'frames': [18,19,20,21,36,37,38,39,40,41], 'duration': 400},
    'eat':       {'rows': [4],    'frames': [24,25,26,27,28,29], 'duration': 120},
    'neglected': {'rows': [5],    'frames': [30,31,32,33,34,35], 'duration': 150},
    'walk':      {'rows': [7],    'frames': [42,43,44,45,46,47], 'duration': 80},
    'happy':     {'rows': [4],    'frames': [27,28,29,26,25,24], 'duration': 100},
}

def remove_black(img, threshold=40):
    img = img.convert('RGBA')
    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if r < threshold and g < threshold and b < threshold:
                pixels[x, y] = (0, 0, 0, 0)
    return img

def make_square_transparent(img, size=128):
    img.thumbnail((size, size), Image.LANCZOS)
    out = Image.new('RGBA', (size, size), (0,0,0,0))
    ox = (size - img.width)  // 2
    oy = (size - img.height) // 2
    out.paste(img, (ox, oy), img)
    return out

def main():
    print(f"📂 Loading {INPUT}...")
    sheet = Image.open(INPUT).convert('RGBA')
    W, H  = sheet.size
    fw    = W // COLS
    fh    = H // ROWS
    print(f"   {W}x{H} → frame size: {fw}x{fh}\n")

    os.makedirs(OUT, exist_ok=True)

    # Crop semua frame dulu
    all_frames = []
    for row in range(ROWS):
        for col in range(COLS):
            x1, y1 = col * fw, row * fh
            frame = sheet.crop((x1, y1, x1+fw, y1+fh))
            frame = remove_black(frame)
            frame = make_square_transparent(frame, 128)
            all_frames.append(frame)

    print(f"✂️  Total frames: {len(all_frames)}\n")

    # Buat GIF per animasi
    for name, cfg in ANIMATIONS.items():
        indices = cfg['frames']
        dur     = cfg['duration']
        frames  = [all_frames[i] for i in indices if i < len(all_frames)]
        if not frames:
            continue

        out_path = os.path.join(OUT, f'{name}.gif')
        frames[0].save(
            out_path,
            save_all=True,
            append_images=frames[1:],
            loop=0,
            duration=dur,
            disposal=2,
            optimize=False,
        )
        print(f"  ✅ {name}.gif  ({len(frames)} frames @ {dur}ms)")

    # Juga save idle frame 0 sebagai PNG statis
    idle_png = os.path.join(OUT, 'idle.png')
    all_frames[0].save(idle_png)
    print(f"  ✅ idle.png (static fallback)")

    print(f"\n🐾 Done! Files saved to '{OUT}/'")
    print("   Reload extension di chrome://extensions/")

if __name__ == '__main__':
    main()
