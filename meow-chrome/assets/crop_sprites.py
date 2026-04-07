"""
crop_sprites.py — Auto crop sprite sheet jadi GIF animasi per state
Usage: python crop_sprites.py

Letakkan spritesheet.png di folder yang sama, lalu jalankan script ini.
Output: sprites/idle.gif, sprites/walk.gif, dll.
"""

from PIL import Image, ImageSequence
import os, sys

# =============================================
# KONFIGURASI SPRITE SHEET
# Grid: 6 kolom x 6 baris = 36 frame
# Ukuran sheet: 1024x1024 (auto-detect)
# =============================================

SHEET_FILE = 'sprite-sheet-6x6-transparent.png'
OUTPUT_DIR = 'sprites'
COLS = 6
ROWS = 6

# Mapping: nama state → list index frame (row*6 + col, mulai dari 0)
# Sesuaikan dengan posisi frame di sprite sheet kamu
ANIMATIONS = {
    'idle':      [0, 1],           # Row 0: frame 0-1 (duduk, ekor gerak)
    'walk':      [6, 7, 8, 9, 10, 11, 12, 13],  # Row 1-2: walking cycle
    'run':       [18, 19, 20, 21, 22, 23],       # Row 3: run
    'stretch':   [24, 25, 26],                   # Row 4: stretch/idle var
    'happy':     [27, 28, 29],                   # Row 4 lanjut
    'neglected': [30, 31],                       # Row 5
    'sleep':     [32, 33],                       # Row 5 lanjut
    'eat':       [34, 35],                       # Row 5 akhir
}

# Durasi per frame dalam ms
FRAME_DURATION = {
    'idle':      200,
    'walk':      80,
    'run':       60,
    'stretch':   150,
    'happy':     100,
    'neglected': 300,
    'sleep':     500,
    'eat':       120,
}

def remove_black_bg(img, threshold=30):
    """Hapus background hitam → transparan (skip jika sudah transparan)"""
    img = img.convert('RGBA')
    data = img.getdata()
    new_data = []
    for r, g, b, a in data:
        if a == 0:
            new_data.append((0, 0, 0, 0))
        elif r < threshold and g < threshold and b < threshold:
            new_data.append((0, 0, 0, 0))
        else:
            new_data.append((r, g, b, a))
    img.putdata(new_data)
    return img

def crop_frame(sheet, col, row, frame_w, frame_h):
    """Crop satu frame dari sprite sheet"""
    x = col * frame_w
    y = row * frame_h
    frame = sheet.crop((x, y, x + frame_w, y + frame_h))
    return remove_black_bg(frame)

def make_gif(frames, output_path, duration_ms=150):
    """Buat GIF animasi dari list frame PIL Image"""
    if not frames:
        print(f"  ⚠️  Tidak ada frame untuk {output_path}")
        return
    # Convert ke RGBA dulu, lalu ke P mode untuk GIF
    gif_frames = []
    for f in frames:
        # Resize ke 128x128 untuk kualitas lebih baik
        f = f.resize((128, 128), Image.LANCZOS)
        gif_frames.append(f)

    gif_frames[0].save(
        output_path,
        save_all=True,
        append_images=gif_frames[1:],
        optimize=False,
        loop=0,
        duration=duration_ms,
        disposal=2,
    )
    print(f"  ✅ {output_path} ({len(gif_frames)} frames, {duration_ms}ms/frame)")

def main():
    if not os.path.exists(SHEET_FILE):
        print(f"❌ File '{SHEET_FILE}' tidak ditemukan!")
        print(f"   Simpan sprite sheet ke: meow-chrome/assets/{SHEET_FILE}")
        sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print(f"📂 Loading {SHEET_FILE}...")
    sheet = Image.open(SHEET_FILE).convert('RGBA')
    w, h = sheet.size
    frame_w = w // COLS
    frame_h = h // ROWS
    print(f"   Sheet size: {w}x{h}, Frame size: {frame_w}x{frame_h}")
    print(f"   Grid: {COLS} cols x {ROWS} rows = {COLS*ROWS} frames\n")

    # Preview semua frame dulu
    print("🔍 Preview frame layout:")
    for row in range(ROWS):
        line = f"  Row {row}: "
        for col in range(COLS):
            idx = row * COLS + col
            line += f"[{idx:2d}] "
        print(line)
    print()

    # Crop dan buat GIF per animasi
    print("✂️  Cropping animations...")
    for anim_name, frame_indices in ANIMATIONS.items():
        frames = []
        for idx in frame_indices:
            row = idx // COLS
            col = idx % COLS
            if row < ROWS and col < COLS:
                frame = crop_frame(sheet, col, row, frame_w, frame_h)
                frames.append(frame)

        duration = FRAME_DURATION.get(anim_name, 150)
        output_path = os.path.join(OUTPUT_DIR, f'{anim_name}.gif')
        make_gif(frames, output_path, duration)

    # Juga save semua frame individual sebagai PNG
    print("\n📸 Saving individual frames...")
    frames_dir = os.path.join(OUTPUT_DIR, 'frames')
    os.makedirs(frames_dir, exist_ok=True)
    for row in range(ROWS):
        for col in range(COLS):
            idx = row * COLS + col
            frame = crop_frame(sheet, col, row, frame_w, frame_h)
            frame = frame.resize((128, 128), Image.LANCZOS)
            frame.save(os.path.join(frames_dir, f'frame_{idx:02d}.png'))
    print(f"  ✅ {COLS*ROWS} frames saved to {frames_dir}/")

    print(f"\n🐾 Done! GIF files saved to '{OUTPUT_DIR}/'")
    print("   Load extension di chrome://extensions/ untuk melihat hasilnya.")

if __name__ == '__main__':
    main()
