# 🐾 Project Planning: Meow-Chrome Pet

> A Chrome Extension virtual pet that lives at the bottom of your browser, reacts to your activities, and grows with you.

---

## 1. Project Overview

| Field | Detail |
|---|---|
| Name | Meow-Chrome |
| Type | Chrome Extension (Manifest V3) |
| Character | Kucing putih chibi kawaii, mata besar, pipi blush pink |
| Style | Flat 2D cartoon, outline hitam tipis, warna pastel |
| Position | Fixed bottom of viewport (draggable) |
| Core Loop | Interact → Gain XP → Level Up → Unlock Costumes |
| Target User | Casual browser users yang suka virtual pet |

---

## 2. Tech Stack & Architecture

- Frontend: HTML5, CSS3, Vanilla JavaScript (no framework)
- Chrome APIs:
  - `chrome.storage.local` — menyimpan stats, level, bahasa, timestamp
  - `chrome.tabs` — memantau URL aktif untuk reaksi/komentar
  - `chrome.runtime` — komunikasi popup ↔ content script
  - `chrome.alarms` — timer background untuk stat decay (lebih reliable dari setInterval)
  - `chrome.notifications` — notifikasi saat kucing sangat lapar/sedih
- Assets: Transparent PNG/GIF sprite sheet untuk animasi

---

## 3. Directory Structure

```
meow-chrome/
├── manifest.json              # Konfigurasi utama (MV3)
├── icons/                     # Ikon ekstensi (16, 48, 128px)
├── assets/
│   ├── sprites/               # Sprite kucing per state
│   │   ├── idle.png           # Base sitting (default)
│   │   ├── walk.gif           # 8-frame walking cycle
│   │   ├── purr.gif           # Purring + hearts
│   │   ├── eat.gif            # Feeding reaction + mangkuk
│   │   ├── neglected.gif      # Sedang Merajuk (cemberut)
│   │   ├── sleep.gif          # Tidur + ZZZ
│   │   ├── happy.gif          # Level up / senang
│   │   └── stretch.gif        # Idle variation / tail wag
│   ├── costumes/              # Overlay kostum (PNG transparan)
│   │   ├── hat_straw.png      # Level 5 - Straw Hat
│   │   ├── glasses_cool.png   # Level 10 - Cool Cat
│   │   ├── cape_super.png     # Level 20 - Supercat Cape
│   │   └── crown_golden.png   # Level 50 - Golden Crown
│   └── sounds/                # Audio opsional
│       ├── meow.mp3
│       ├── purr.mp3
│       └── eat.mp3
├── popup/                     # UI popup saat ikon diklik
│   ├── popup.html
│   ├── popup.css
│   └── popup.js
├── scripts/
│   ├── background.js          # Alarm handler, stat decay, URL listener
│   ├── content.js             # Inject kucing ke halaman web
│   └── lang.js                # i18n dictionary (ID & EN)
└── styles/
    └── pet.css                # Posisi, animasi, speech bubble
```

---

## 4. Game Mechanics

### A. Stats System

Stats berkurang otomatis berdasarkan selisih `Date.now()` dengan `lastSaved` timestamp — tetap berjalan meski browser ditutup.

UI stats ditampilkan sebagai bar dengan ikon sesuai gambar referensi:

| Stat | Ikon UI | Bar Color | Range | Decay Rate | Effect jika 0 |
|---|---|---|---|---|---|
| Hunger | 🐟 Fish Bar | Merah | 0–100 | -1 per 15 menit | Animasi `neglected`, XP tidak naik |
| Affection | ❤️ Heart Bar | Merah/Pink | 0–100 | -1 per 20 menit | Kucing "Sedang Merajuk" (cemberut + ikon marah) |
| Energy | 🔋 Battery Bar | Hijau | 0–100 | -5 per 10 menit aktif | Kucing tidur otomatis |

> Jika Hunger + Affection keduanya 0 selama 24 jam → kucing masuk mode "kritis", perlu interaksi untuk revival.

### B. XP & Leveling

| Aksi | XP Gained |
|---|---|
| Memberi makan | +10 XP |
| Mengelus (klik) | +5 XP |
| Membuka tab baru | +2 XP |
| Kucing tidur (energy pulih) | +1 XP/menit |
| Menonton video (YouTube) | +3 XP |

### C. Level & Costume Unlock

Kostum sesuai referensi gambar — overlay PNG transparan di atas sprite kucing:

| Level | XP Total | Unlock | Deskripsi |
|---|---|---|---|
| 1–4 | 100/level | Default skin | Kucing putih polos |
| 5 | 500 | Straw Hat | Topi jerami coklat ala petani/Luffy |
| 10 | 1.500 | Cool Cat | Kacamata hitam besar |
| 20 | 6.000 | Supercat Cape | Cape merah dengan ikon ikan, dasi biru |
| 50 | 50.000 | Golden Crown | Mahkota emas dengan permata merah (MAX) |

### D. Animation States

Berdasarkan sprite sheet di gambar referensi:

| State | File | Trigger | Frame Count |
|---|---|---|---|
| Idle / Sitting | `idle.gif` | Default, tidak ada aktivitas | 1–2 frame (ekor gerak) |
| Walking | `walk.gif` | Idle > 30 menit, random patrol | 8 frame walking cycle |
| Purring | `purr.gif` | Setelah di-elus, Affection tinggi | 4 frame (mata setengah tutup, hati) |
| Feeding Reaction | `eat.gif` | Saat diberi makan | Animasi makan dari mangkuk + hearts |
| Neglected / Merajuk | `neglected.gif` | Hunger atau Affection = 0 | Pose cemberut + ikon marah merah |
| Sleeping | `sleep.gif` | Energy < 10 | Pose tidur + ZZZ bubble |
| Happy | `happy.gif` | Level up, costume unlock | Lompat + hearts |
| Tail Wag / Stretch | `stretch.gif` | Random idle variation | 3–4 frame |

### E. Behavior & Reaction System

Kucing bereaksi terhadap URL yang sedang dibuka:

| Domain | Reaksi |
|---|---|
| youtube.com | "Nonton bareng yuk~" + animasi purring |
| github.com | "Semangat coding!" + animasi duduk tegak |
| twitter.com / x.com | "Jangan doom-scrolling terus..." + neglected face |
| google.com/search | "Lagi nyari apa nih?" |
| Idle > 30 menit | Kucing berjalan bolak-balik (walk.gif) |
| Idle > 60 menit | Kucing tidur (sleep.gif) |

---

## 5. UI/UX Design

### Pet Container (content.js inject)
- Posisi: `fixed`, `bottom: 0`, `right: 20px`
- Ukuran sprite: 80x80px (tampil di browser), asset asli 64x64px
- Draggable: user bisa geser posisi, disimpan ke `chrome.storage`
- Z-index tinggi agar selalu di atas konten halaman
- Klik kiri: elus (Affection +5, trigger `purr.gif` + hearts)
- Klik kanan: context menu (Feed / Sleep / Toggle visibility)

### Speech Bubble
- Muncul otomatis saat stat rendah atau event tertentu
- Style: rounded bubble putih dengan outline, font cute
- Auto-dismiss setelah 4 detik
- Posisi: di atas kepala kucing

### Popup (popup.html)
- Stats bars dengan ikon sesuai referensi:
  - 🐟 Fish Bar → Hunger
  - ❤️ Heart Bar → Affection  
  - 🔋 Battery Bar → Energy
- Tombol: Feed, Pet, Toggle Sound, Ganti Bahasa (ID/EN)
- Preview kostum yang sudah di-unlock + tombol equip
- Level + XP progress bar
- Nama kucing (bisa dikustomisasi user)

---

## 6. Language System (i18n)

File `lang.js` berisi objek per bahasa:

```js
const LANG = {
  id: {
    hungry: "Laper nih, kasih makan dong!",
    sad: "Aku kesepian... elus aku dong 🥺",
    happy: "Makasih! Aku senang~",
    sleeping: "Zzz... jangan ganggu...",
    levelUp: "Hore! Aku naik level!",
    newCostume: "Kostum baru! Keren banget!",
  },
  en: {
    hungry: "I'm hungry, feed me please!",
    sad: "I'm lonely... pet me 🥺",
    happy: "Thank you! I'm so happy~",
    sleeping: "Zzz... don't disturb me...",
    levelUp: "Yay! I leveled up!",
    newCostume: "New costume! Looking good!",
  }
}
```

Bahasa dipilih dari popup dan disimpan ke `chrome.storage.local`.

---

## 7. manifest.json (Struktur MV3)

```json
{
  "manifest_version": 3,
  "name": "Meow-Chrome Pet",
  "version": "1.0.0",
  "description": "Your virtual cat companion in the browser",
  "permissions": ["storage", "tabs", "alarms", "notifications"],
  "background": {
    "service_worker": "scripts/background.js"
  },
  "content_scripts": [{
    "matches": ["<all_urls>"],
    "js": ["scripts/content.js"],
    "css": ["styles/pet.css"]
  }],
  "action": {
    "default_popup": "popup/popup.html",
    "default_icon": "icons/icon48.png"
  },
  "icons": {
    "16": "icons/icon16.png",
    "48": "icons/icon48.png",
    "128": "icons/icon128.png"
  }
}
```

---

## 8. Data Storage Schema

```js
// chrome.storage.local
{
  stats: {
    hunger: 80,
    affection: 60,
    energy: 90,
    happiness: 75
  },
  xp: 340,
  level: 4,
  lastSaved: 1712345678000,   // timestamp ms
  language: "id",
  position: { x: 20, y: 0 }, // posisi kucing
  unlockedCostumes: ["default", "hat_straw"],
  activeCostume: "hat_straw",
  soundEnabled: true,
  isVisible: true
}
```

---

## 9. Edge Cases & Handling

| Skenario | Handling |
|---|---|
| Browser ditutup lama (> 3 hari) | Stat tidak bisa < 0, clamp ke 0 |
| Multiple tab terbuka | Content script hanya aktif di tab yang focused |
| Halaman dengan CSP ketat | Graceful fallback, kucing tidak muncul tapi stats tetap berjalan |
| User disable extension | Stats di-pause, resume saat aktif kembali |
| Animasi GIF tidak load | Fallback ke emoji 🐱 sebagai placeholder |

---

## 10. Development Roadmap

### Phase 1 — MVP (v1.0)
- [ ] Setup manifest.json + struktur folder
- [ ] Inject kucing statis ke halaman (content.js)
- [ ] Stats system + decay via chrome.alarms
- [ ] Popup UI dengan stats bar
- [ ] Feed & Pet interaction
- [ ] Simpan/load data dari chrome.storage

### Phase 2 — Polish (v1.1)
- [ ] Animasi sprite lengkap (idle, walk, eat, sleep, happy, sad)
- [ ] Speech bubble system
- [ ] URL reaction system
- [ ] Language toggle (ID/EN)
- [ ] Sound effects (opsional, bisa di-mute)

### Phase 3 — Content (v1.2)
- [ ] XP & leveling system
- [ ] Costume unlock & equip
- [ ] Notifikasi saat kucing kritis
- [ ] Draggable position

### Phase 4 — Extra (v2.0)
- [ ] Mini-game sederhana (klik tikus yang lewat)
- [ ] Seasonal events (kostum Lebaran, Natal, dll.)
- [ ] Export/import save data
- [ ] Chrome Web Store publish

---

## 7. Asset Requirements

### Sprite States (dari referensi gambar)

| Asset | File | Format | Size | Keterangan |
|---|---|---|---|---|
| Base sitting | `idle.png` | PNG | 64x64px | Pose duduk default, ekor melingkar |
| Walking cycle | `walk.gif` | GIF | 64x64px | 8 frame, loop |
| Purring | `purr.gif` | GIF | 64x64px | Mata setengah tutup, hati melayang |
| Feeding reaction | `eat.gif` | GIF | 80x64px | Mangkuk + hearts, animasi makan |
| Neglected/Merajuk | `neglected.gif` | GIF | 64x64px | Cemberut, ikon marah merah |
| Sleeping | `sleep.gif` | GIF | 64x64px | Pose tidur + ZZZ |
| Happy/Level up | `happy.gif` | GIF | 64x64px | Lompat + confetti |
| Stretch/Tail wag | `stretch.gif` | GIF | 64x64px | Variasi idle |

### Costumes (overlay PNG transparan)

| Asset | File | Unlock |
|---|---|---|
| Straw Hat | `hat_straw.png` | Level 5 |
| Cool Cat Glasses | `glasses_cool.png` | Level 10 |
| Supercat Cape | `cape_super.png` | Level 20 |
| Golden Crown | `crown_golden.png` | Level 50 |

### Icons & UI

| Asset | Format | Size |
|---|---|---|
| Extension icon | PNG | 16/48/128px |
| Fish icon (hunger) | PNG/SVG | 20x20px |
| Heart icon (affection) | PNG/SVG | 20x20px |
| Battery icon (energy) | PNG/SVG | 20x20px |

### Sounds (opsional)

| Asset | File | Size |
|---|---|---|
| Meow | `meow.mp3` | < 50KB |
| Purr | `purr.mp3` | < 50KB |
| Eating | `eat.mp3` | < 50KB |
