// background.js — Service Worker MV3 v2
const DEFAULTS = {
  stats: { hunger: 80, affection: 70, energy: 90 },
  xp: 0, level: 1, lastSaved: 0,
  language: "id", position: { x: 20, y: 0 },
  unlockedCostumes: ["default"], activeCostume: "default",
  soundEnabled: true, isVisible: true, catName: "Mochi",
  totalFeeds: 0, totalPets: 0, streak: 0, lastActiveDay: ""
};

// XP needed per level (cumulative threshold)
const XP_TABLE = [
  0,    // lv1→2
  100,  // lv2→3
  200,  // lv3→4
  300,  // lv4→5
  400,  // lv5→6
  600,  // lv6→7
  800,  // lv7→8
  1000, // lv8→9
  1300, // lv9→10
  1600, // lv10→11
  2000, // lv11→12
  2500, // lv12→13
  3000, // lv13→14
  3600, // lv14→15
  4200, // lv15→16
  5000, // lv16→17
  6000, // lv17→18
  7200, // lv18→19
  8500, // lv19→20
  10000,// lv20→...
  50000 // lv50 cap
];

const COSTUME_UNLOCKS = { 5:"hat_straw", 10:"glasses_cool", 20:"cape_super", 50:"crown_golden" };

// Decay per minute
const DECAY = { hunger: 1/15, affection: 1/20, energy: 1/10 };

// XP multipliers based on stats
function xpMultiplier(stats) {
  if (!stats) return 1;
  const avg = (stats.hunger + stats.affection + stats.energy) / 3;
  if (avg >= 80) return 1.5;  // bonus saat stats tinggi
  if (avg >= 50) return 1.0;
  return 0.5; // penalty saat stats rendah
}

chrome.runtime.onInstalled.addListener(async () => {
  const d = await chrome.storage.local.get(null);
  if (!d.stats) await chrome.storage.local.set({ ...DEFAULTS, lastSaved: Date.now() });
  setupAlarms();
});

chrome.runtime.onStartup.addListener(() => { setupAlarms(); applyDecay(); });

function setupAlarms() {
  chrome.alarms.clearAll(() => {
    chrome.alarms.create("decay",   { periodInMinutes: 1 });
    chrome.alarms.create("passive", { periodInMinutes: 5 }); // passive XP
  });
}

chrome.alarms.onAlarm.addListener(async (alarm) => {
  if (alarm.name === "decay")   await applyDecay();
  if (alarm.name === "passive") await passiveXP();
});

async function applyDecay() {
  const d = await chrome.storage.local.get(null);
  if (!d.stats) return;
  const now  = Date.now();
  const mins = Math.max(0, Math.min(1440, (now - (d.lastSaved || now)) / 60000)); // max 24h
  const stats = { ...d.stats };
  stats.hunger    = Math.max(0, stats.hunger    - DECAY.hunger    * mins);
  stats.affection = Math.max(0, stats.affection - DECAY.affection * mins);
  stats.energy    = Math.max(0, stats.energy    - DECAY.energy    * mins);
  await chrome.storage.local.set({ stats, lastSaved: now });
  notifyAll({ type: "STATS_UPDATE", stats });
}

async function passiveXP() {
  const d = await chrome.storage.local.get(null);
  if (!d.stats) return;
  // Passive XP hanya jika kucing tidak kritis
  const { hunger, affection, energy } = d.stats;
  if (hunger > 20 && affection > 20) {
    const bonus = energy > 50 ? 3 : 1;
    await addXP(bonus, d);
  }
}

async function addXP(baseAmount, existingData) {
  const d = existingData || await chrome.storage.local.get(null);
  if (!d.stats) return;

  const mult   = xpMultiplier(d.stats);
  const amount = Math.round(baseAmount * mult);
  let xp       = (d.xp || 0) + amount;
  let level    = d.level || 1;
  const costumes = [...(d.unlockedCostumes || ["default"])];
  let leveledUp = false, newCostume = null;

  while (level < XP_TABLE.length && xp >= XP_TABLE[Math.min(level-1, XP_TABLE.length-1)]) {
    const needed = XP_TABLE[Math.min(level-1, XP_TABLE.length-1)];
    if (xp >= needed) {
      xp -= needed; level++; leveledUp = true;
      const c = COSTUME_UNLOCKS[level];
      if (c && !costumes.includes(c)) { costumes.push(c); newCostume = c; }
    } else break;
  }

  await chrome.storage.local.set({ xp, level, unlockedCostumes: costumes });
  if (leveledUp) notifyAll({ type: "LEVEL_UP", level, newCostume });
  return { xp, level };
}

async function notifyAll(msg) {
  // Kirim ke semua tab aktif
  const tabs = await chrome.tabs.query({});
  for (const tab of tabs) {
    if (tab.id && tab.url && !tab.url.startsWith("chrome://") && !tab.url.startsWith("chrome-extension://")) {
      chrome.tabs.sendMessage(tab.id, msg).catch(() => {});
    }
  }
}

// Update daily streak
async function updateStreak() {
  const d = await chrome.storage.local.get(null);
  const today = new Date().toDateString();
  if (d.lastActiveDay !== today) {
    const yesterday = new Date(Date.now() - 86400000).toDateString();
    const streak = d.lastActiveDay === yesterday ? (d.streak || 0) + 1 : 1;
    await chrome.storage.local.set({ streak, lastActiveDay: today });
    return streak;
  }
  return d.streak || 1;
}

chrome.runtime.onMessage.addListener((msg, _, sendResponse) => {
  (async () => {
    const d = await chrome.storage.local.get(null);

    if (msg.type === "GET_DATA") {
      sendResponse({ ...d, xpMultiplier: xpMultiplier(d.stats) });
      return;
    }

    if (msg.type === "FEED") {
      // Hunger recovery — diminishing returns jika sudah tinggi
      const current = d.stats?.hunger || 0;
      const gain = current > 70 ? 10 : current > 40 ? 20 : 30;
      const stats = {
        ...d.stats,
        hunger:    Math.min(100, current + gain),
        energy:    Math.min(100, (d.stats?.energy || 0) + 5),
        affection: Math.min(100, (d.stats?.affection || 0) + 3),
      };
      const totalFeeds = (d.totalFeeds || 0) + 1;
      await chrome.storage.local.set({ stats, totalFeeds });
      const xpGain = 10 + Math.floor(totalFeeds / 10); // bonus XP tiap 10x makan
      const xpResult = await addXP(xpGain, { ...d, stats });
      await updateStreak();
      sendResponse({ stats, ...xpResult, totalFeeds });
    }

    if (msg.type === "PET") {
      const current = d.stats?.affection || 0;
      const gain = current > 70 ? 8 : current > 40 ? 15 : 20;
      const stats = { ...d.stats, affection: Math.min(100, current + gain) };
      const totalPets = (d.totalPets || 0) + 1;
      await chrome.storage.local.set({ stats, totalPets });
      const xpGain = 5 + Math.floor(totalPets / 20);
      const xpResult = await addXP(xpGain, { ...d, stats });
      sendResponse({ stats, ...xpResult, totalPets });
    }

    if (msg.type === "SLEEP") {
      const stats = { ...d.stats, energy: Math.min(100, (d.stats?.energy || 0) + 30) };
      await chrome.storage.local.set({ stats });
      sendResponse({ stats });
    }

    if (msg.type === "SAVE") {
      await chrome.storage.local.set(msg.data);
      sendResponse({ ok: true });
    }

    if (msg.type === "RESET") {
      await chrome.storage.local.set({ ...DEFAULTS, lastSaved: Date.now() });
      sendResponse({ ok: true });
    }
  })();
  return true;
});

// XP saat pindah tab
chrome.tabs.onActivated.addListener(async (info) => {
  const tab = await chrome.tabs.get(info.tabId).catch(() => null);
  if (tab?.url && !tab.url.startsWith("chrome://")) {
    addXP(2);
    updateStreak();
  }
});
