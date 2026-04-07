# 🐾 Meow-Chrome Pet

> Virtual cat companion yang hidup di browser kamu — berinteraksi, tumbuh, dan menemanimu setiap saat.

![Meow-Chrome](meow-chrome/assets/sprites/idle.gif)

---

## ✨ Fitur

- 🐱 **Kucing virtual** yang muncul di pojok kanan bawah setiap halaman web
- 🎮 **Sistem stats** — Hunger (🐟), Affection (❤️), Energy (🔋) yang berkurang otomatis
- ⭐ **XP & Level Up** — dengan multiplier berdasarkan kondisi kucing
- 🎩 **Kostum** — Straw Hat, Cool Cat, Supercat Cape, Golden Crown (unlock per level)
- 💬 **Speech bubble** — kucing bereaksi terhadap website yang kamu buka
- 🎵 **Sound effects** — meow, purr, eat, level up
- 🌐 **Bilingual** — Bahasa Indonesia & English
- 👁️ **Show/Hide** — sembunyikan kucing kapan saja dari popup
- 🖱️ **Draggable** — geser posisi kucing sesukamu
- 😴 **Animasi lengkap** — idle, walk, purr, eat, sleep, neglected, happy

---

## 🚀 Cara Install

### Manual (Developer Mode)

1. Clone atau download repo ini
   ```bash
   git clone https://github.com/ihyaabrar/Meow-Chrome.git
   ```

2. Buka Chrome → `chrome://extensions/`

3. Aktifkan **Developer mode** (toggle kanan atas)

4. Klik **Load unpacked**

5. Pilih folder `meow-chrome/`

6. Kucing langsung muncul di browser! 🐾

---

## 🎮 Cara Pakai

| Aksi | Cara |
|---|---|
| Elus kucing | Klik kiri kucing |
| Menu aksi | Klik kanan kucing |
| Beri makan | Menu → 🐟 Makan |
| Tidurkan | Menu → 😴 Tidur |
| Show/Hide | Popup → tombol 👁️ |
| Ganti kostum | Popup → pilih kostum |
| Ganti bahasa | Popup → tombol 🌐 |
| Mute suara | Popup → tombol 🔊 |
| Ganti nama | Popup → input nama |

---

## 📊 Sistem XP

XP didapat dari berbagai aktivitas dengan **multiplier** berdasarkan kondisi kucing:

| Kondisi Stats | XP Multiplier |
|---|---|
| Rata-rata ≥ 80 | ⚡ 1.5x |
| Rata-rata 50–79 | 1x |
| Rata-rata < 50 | 0.5x |

| Aktivitas | Base XP |
|---|---|
| Beri makan | +10 (bonus tiap 10x makan) |
| Elus | +5 (bonus tiap 20x elus) |
| Pindah tab | +2 |
| Passive (tiap 5 menit) | +1–3 |

---

## 🎩 Kostum & Level

| Level | Kostum |
|---|---|
| 1 | 🐱 Default |
| 5 | 🎩 Straw Hat |
| 10 | 🕶️ Cool Cat |
| 20 | 🦸 Supercat Cape |
| 50 | 👑 Golden Crown |

---

## 🗂️ Struktur Folder

```
meow-chrome/
├── manifest.json
├── icons/                  # Extension icons
├── assets/
│   ├── sprites/            # GIF animasi kucing
│   └── costumes/           # PNG overlay kostum
├── popup/                  # UI popup extension
│   ├── popup.html
│   ├── popup.css
│   └── popup.js
├── scripts/
│   ├── background.js       # Service worker, stats, XP
│   ├── content.js          # Inject kucing ke halaman
│   └── lang.js             # i18n ID/EN
└── styles/
    └── pet.css             # Animasi & styling
```

---

## 🛠️ Tech Stack

- **Manifest V3** Chrome Extension
- Vanilla JavaScript (no framework)
- CSS Animations
- Web Audio API
- `chrome.storage.local`, `chrome.alarms`, `chrome.tabs`

---

## 📝 Lisensi

Lihat [LICENSE](LICENSE) untuk detail lengkap.

Dibuat dengan ❤️ oleh [ihyaabrar](https://github.com/ihyaabrar)
