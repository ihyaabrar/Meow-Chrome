"""
crop_gemini.py — Auto-detect dan crop karakter dari Gemini_Generated_Image.png
Mendeteksi tiap pose kucing berdasarkan connected components (bounding box)
lalu menyimpan yang paling relevan sebagai sprite.
"""

from PIL import Image, ImageDraw
import os, sys

INPUT_FILE = 'Gemini_Generated_Image.png'
OUTPUT_DIR = 'sprites'
PREVIEW_FILE = 'gemini_preview_boxes.png'

# State yang dibutuhkan extension — assign manual setelah lihat preview
# Key = nama file output, Value = index crop (0-based, urut kiri→kanan, atas→bawah)
# Kosong dulu, akan diisi setelah preview
ASSIGN = {}

def find_bounding_boxes(img, min_size=80, padding=10):
    """
    Deteksi bounding box tiap objek dengan flood-fill sederhana.
    Cari area non-transparan yang terpisah.
    """
    import numpy as np
    arr = img.convert('RGBA')
    data = arr.load()
    w, h = arr.size

    # Buat mask: 1 = ada pixel, 0 = transparan/putih
    visited = [[False]*h for _ in range(w)]
    boxes = []

    def is_content(x, y):
        r, g, b, a = data[x, y]
        return a > 30  # ada konten jika alpha > 30

    def bfs(sx, sy):
        queue = [(sx, sy)]
        visited[sx][sy] = True
        min_x, min_y, max_x, max_y = sx, sy, sx, sy
        count = 0
        while queue:
            cx, cy = queue.pop()
            count += 1
            min_x = min(min_x, cx); max_x = max(max_x, cx)
            min_y = min(min_y, cy); max_y = max(max_y, cy)
            for dx, dy in [(-1,0),(1,0),(0,-1),(0,1),(-2,0),(2,0),(0,-2),(0,2)]:
                nx, ny = cx+dx, cy+dy
                if 0 <= nx < w and 0 <= ny < h and not visited[nx][ny] and is_content(nx, ny):
                    visited[nx][ny] = True
                    queue.append((nx, ny))
        return (min_x, min_y, max_x, max_y, count)

    # Sample setiap 4 pixel untuk speed
    for x in range(0, w, 4):
        for y in range(0, h, 4):
            if not visited[x][y] and is_content(x, y):
                box = bfs(x, y)
                bw = box[2] - box[0]
                bh = box[3] - box[1]
                if bw >= min_size and bh >= min_size:
                    boxes.append(box[:4])

    # Merge overlapping boxes
    merged = merge_boxes(boxes, gap=20)
    # Filter ukuran minimum
    merged = [(x1,y1,x2,y2) for x1,y1,x2,y2 in merged
              if (x2-x1) >= min_size and (y2-y1) >= min_size]
    # Sort: kiri→kanan, atas→bawah
    merged.sort(key=lambda b: (b[1]//200, b[0]))
    return merged

def merge_boxes(boxes, gap=20):
    if not boxes: return []
    boxes = sorted(boxes, key=lambda b: b[0])
    merged = [list(boxes[0])]
    for b in boxes[1:]:
        last = merged[-1]
        if b[0] <= last[2] + gap and b[1] <= last[3] + gap:
            last[0] = min(last[0], b[0])
            last[1] = min(last[1], b[1])
            last[2] = max(last[2], b[2])
            last[3] = max(last[3], b[3])
        else:
            merged.append(list(b))
    return [tuple(b) for b in merged]

def crop_with_padding(img, box, padding=15):
    x1, y1, x2, y2 = box
    w, h = img.size
    x1 = max(0, x1 - padding)
    y1 = max(0, y1 - padding)
    x2 = min(w, x2 + padding)
    y2 = min(h, y2 + padding)
    return img.crop((x1, y1, x2, y2))

def make_square(img, size=128):
    """Resize ke square dengan padding transparan"""
    img.thumbnail((size, size), Image.LANCZOS)
    result = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    offset = ((size - img.width) // 2, (size - img.height) // 2)
    result.paste(img, offset, img)
    return result

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"❌ {INPUT_FILE} tidak ditemukan!")
        sys.exit(1)

    print(f"📂 Loading {INPUT_FILE}...")
    img = Image.open(INPUT_FILE).convert('RGBA')
    print(f"   Size: {img.size}")

    print("🔍 Detecting characters...")
    boxes = find_bounding_boxes(img, min_size=100)
    print(f"   Found {len(boxes)} objects\n")

    # Simpan preview dengan kotak merah
    preview = img.copy().convert('RGB')
    draw = ImageDraw.Draw(preview)
    for i, (x1,y1,x2,y2) in enumerate(boxes):
        draw.rectangle([x1,y1,x2,y2], outline='red', width=3)
        draw.text((x1+4, y1+4), str(i), fill='red')
    preview.save(PREVIEW_FILE)
    print(f"📸 Preview saved: {PREVIEW_FILE}")
    print("   Buka file ini untuk lihat nomor tiap karakter\n")

    # Crop dan simpan semua sebagai PNG individual
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    frames_dir = os.path.join(OUTPUT_DIR, 'gemini_frames')
    os.makedirs(frames_dir, exist_ok=True)

    print("✂️  Cropping all characters...")
    for i, box in enumerate(boxes):
        cropped = crop_with_padding(img, box, padding=15)
        squared  = make_square(cropped, size=128)
        out_path = os.path.join(frames_dir, f'char_{i:02d}.png')
        squared.save(out_path)
        x1,y1,x2,y2 = box
        print(f"  [{i:2d}] {out_path}  ({x2-x1}x{y2-y1}px)")

    print(f"\n✅ {len(boxes)} characters saved to {frames_dir}/")
    print("\n📋 Sekarang:")
    print("   1. Buka gemini_preview_boxes.png untuk lihat nomor tiap pose")
    print("   2. Edit ASSIGN di script ini sesuai pose yang kamu mau")
    print("   3. Jalankan lagi: python crop_gemini.py --assign")
    print("\nContoh ASSIGN (edit sesuai gambar kamu):")
    print("ASSIGN = {")
    print("  'idle':      [0, 1],")
    print("  'happy':     [2, 3],")
    print("  'neglected': [4],")
    print("  'sleep':     [5],")
    print("  'eat':       [6],")
    print("  'purr':      [7],")
    print("}")

    # Jika dipanggil dengan --assign, buat GIF dari ASSIGN
    if '--assign' in sys.argv and ASSIGN:
        print("\n🎬 Creating GIFs from ASSIGN...")
        all_frames = []
        for i, box in enumerate(boxes):
            cropped = crop_with_padding(img, box, padding=15)
            all_frames.append(make_square(cropped, size=128))

        for state, indices in ASSIGN.items():
            frames = [all_frames[i] for i in indices if i < len(all_frames)]
            if not frames:
                continue
            out_path = os.path.join(OUTPUT_DIR, f'{state}.gif')
            dur = {'idle':300,'walk':80,'run':60,'happy':120,'purr':200,
                   'neglected':400,'sleep':600,'eat':150}.get(state, 200)
            frames[0].save(
                out_path, save_all=True, append_images=frames[1:],
                loop=0, duration=dur, disposal=2
            )
            print(f"  ✅ {out_path} ({len(frames)} frames)")
        print("\n🐾 Done! Reload extension di chrome://extensions/")

if __name__ == '__main__':
    main()
