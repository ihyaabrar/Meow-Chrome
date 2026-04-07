// Meow-Chrome Pet v2 — content.js
(function () {
  if (document.getElementById('meow-root')) return;
  if (location.protocol === 'chrome:' || location.protocol === 'chrome-extension:') return;

  const BASE = chrome.runtime.getURL('');
  const SPRITES = {
    idle:'assets/sprites/idle.gif', walk:'assets/sprites/walk.gif',
    purr:'assets/sprites/purr.gif', eat:'assets/sprites/eat.gif',
    happy:'assets/sprites/happy.gif', neglected:'assets/sprites/neglected.gif',
    sleep:'assets/sprites/sleep.gif', blink:'assets/sprites/blink.gif',
    stretch:'assets/sprites/stretch.gif',
  };
  const COSTUME_SVGS = {
    hat_straw:`<svg viewBox="0 0 130 130" xmlns="http://www.w3.org/2000/svg"><ellipse cx="65" cy="36" rx="42" ry="8" fill="#c8860a" stroke="#8B5E0A" stroke-width="1.5"/><path d="M38,36 Q40,12 65,10 Q90,12 92,36" fill="#e8a020" stroke="#8B5E0A" stroke-width="1.5"/><ellipse cx="65" cy="36" rx="42" ry="8" fill="none" stroke="#8B5E0A" stroke-width="1.5"/></svg>`,
    glasses_cool:`<svg viewBox="0 0 130 130" xmlns="http://www.w3.org/2000/svg"><rect x="22" y="46" width="34" height="20" rx="10" fill="#111" stroke="#222" stroke-width="1.5"/><rect x="74" y="46" width="34" height="20" rx="10" fill="#111" stroke="#222" stroke-width="1.5"/><line x1="56" y1="56" x2="74" y2="56" stroke="#222" stroke-width="2"/><line x1="8" y1="52" x2="22" y2="56" stroke="#222" stroke-width="1.8"/><line x1="108" y1="56" x2="122" y2="52" stroke="#222" stroke-width="1.8"/></svg>`,
    cape_super:`<svg viewBox="0 0 130 130" xmlns="http://www.w3.org/2000/svg"><path d="M28,100 Q18,122 24,128 Q65,120 106,128 Q112,122 102,100 Q84,112 65,110 Q46,112 28,100Z" fill="#e63946" stroke="#c1121f" stroke-width="1.5"/><rect x="56" y="92" width="18" height="12" rx="5" fill="#a8dadc" stroke="#457b9d" stroke-width="1.2"/></svg>`,
    crown_golden:`<svg viewBox="0 0 130 130" xmlns="http://www.w3.org/2000/svg"><path d="M24,44 L24,22 L44,34 L65,12 L86,34 L106,22 L106,44 Z" fill="#FFD700" stroke="#B8860B" stroke-width="1.5" stroke-linejoin="round"/><rect x="22" y="42" width="86" height="13" rx="4" fill="#FFD700" stroke="#B8860B" stroke-width="1.5"/><circle cx="65" cy="17" r="5.5" fill="#e63946"/><circle cx="32" cy="28" r="4" fill="#4cc9f0"/><circle cx="98" cy="28" r="4" fill="#4cc9f0"/></svg>`,
  };

  let data = {}, state = 'idle', stateTimer = null, bubbleTimer = null;
  let idleTimer = null, zzzInt = null, audioCtx = null;
  let dragging = false, dx = 0, dy = 0, startR = 20, startB = 0;

  // ── DOM ──────────────────────────────────────────
  const root = document.createElement('div');
  root.id = 'meow-root';
  root.className = 'meow-idle';
  root.innerHTML = `
    <div id="meow-levelup">🎉 Level Up!</div>
    <div id="meow-bubble"></div>
    <div id="meow-menu">
      <div class="meow-mi" data-a="feed">🐟 <span data-i="feed">Makan</span></div>
      <div class="meow-mi" data-a="pet">💕 <span data-i="pet">Elus</span></div>
      <div class="meow-mi" data-a="sleep">😴 Tidur</div>
      <div class="meow-mi" data-a="toggle">👁️ <span data-i="hide">Sembunyikan</span></div>
    </div>
    <div id="meow-container">
      <img id="meow-sprite" src="" alt="" draggable="false"/>
      <div id="meow-costume"></div>
    </div>`;
  document.body.appendChild(root);

  const sprite    = root.querySelector('#meow-sprite');
  const costume   = root.querySelector('#meow-costume');
  const bubble    = root.querySelector('#meow-bubble');
  const menu      = root.querySelector('#meow-menu');
  const lvlBanner = root.querySelector('#meow-levelup');
  const container = root.querySelector('#meow-container');

  // ── SPRITE ───────────────────────────────────────
  const loaded = {};
  function setSprite(s) {
    const url = BASE + (SPRITES[s] || SPRITES.idle);
    if (loaded[s] === false) return;
    if (loaded[s] === true) { sprite.src = url; return; }
    const img = new Image();
    img.onload  = () => { loaded[s] = true;  if (state === s) sprite.src = url; };
    img.onerror = () => { loaded[s] = false; };
    img.src = url;
  }

  // ── STATE ────────────────────────────────────────
  function go(s, dur) {
    clearTimeout(stateTimer);
    state = s;
    root.className = 'meow-' + s;
    setSprite(s);
    s === 'sleep' ? startZZZ() : stopZZZ();
    if (dur) stateTimer = setTimeout(() => go('idle'), dur);
  }

  function autoState() {
    if (!data.stats) return;
    const { hunger, affection, energy } = data.stats;
    if (energy < 10)                   { go('sleep');     return; }
    if (hunger <= 0 || affection <= 0) { go('neglected'); return; }
    if (state === 'neglected' || state === 'sleep') go('idle');
    if (hunger < 20)         bubble_show(t('veryHungry'), 5000);
    else if (affection < 20) bubble_show(t('sad'), 5000);
  }

  // ── BUBBLE ───────────────────────────────────────
  function bubble_show(txt, ms = 4000) {
    clearTimeout(bubbleTimer);
    bubble.textContent = txt;
    bubble.classList.add('show');
    bubbleTimer = setTimeout(() => bubble.classList.remove('show'), ms);
  }

  // ── PARTICLES ────────────────────────────────────
  function particles(emojis, n = 4) {
    for (let i = 0; i < n; i++) setTimeout(() => {
      const p = document.createElement('div');
      p.className = 'meow-particle';
      p.textContent = emojis[Math.floor(Math.random() * emojis.length)];
      p.style.cssText = `left:${10+Math.random()*100}px;bottom:${80+Math.random()*30}px;font-size:16px`;
      root.appendChild(p);
      setTimeout(() => p.remove(), 1400);
    }, i * 180);
  }

  function startZZZ() {
    stopZZZ(); let c = 0;
    zzzInt = setInterval(() => {
      const z = document.createElement('div');
      z.className = 'meow-zzz';
      z.textContent = ['z','Z','Z'][c%3];
      z.style.cssText = `right:${50+c*8}px;bottom:110px;font-size:${11+c*4}px`;
      root.appendChild(z);
      setTimeout(() => z.remove(), 2100);
      c = (c+1)%3;
    }, 900);
  }
  function stopZZZ() {
    clearInterval(zzzInt); zzzInt = null;
    root.querySelectorAll('.meow-zzz').forEach(e => e.remove());
  }

  // ── SOUND ────────────────────────────────────────
  let pendingSound = null; // sound yang menunggu gesture

  function sound(type) {
    if (!data.soundEnabled) return;
    // Jika belum ada AudioContext atau suspended, queue dulu
    if (!audioCtx || audioCtx.state !== 'running') {
      pendingSound = type;
      return;
    }
    _playSound(type);
  }

  function _playSound(type) {
    if (!audioCtx) return;
    try {
      const osc = audioCtx.createOscillator();
      const g   = audioCtx.createGain();
      osc.connect(g); g.connect(audioCtx.destination);
      const now = audioCtx.currentTime;
      if (type === 'meow') {
        osc.type = 'sine';
        osc.frequency.setValueAtTime(600, now);
        osc.frequency.exponentialRampToValueAtTime(900, now+.12);
        osc.frequency.exponentialRampToValueAtTime(500, now+.35);
        g.gain.setValueAtTime(.15, now);
        g.gain.exponentialRampToValueAtTime(.001, now+.45);
        osc.start(now); osc.stop(now+.45);
      } else if (type === 'purr') {
        osc.type = 'sawtooth';
        osc.frequency.setValueAtTime(80, now);
        g.gain.setValueAtTime(.05, now);
        g.gain.exponentialRampToValueAtTime(.001, now+.9);
        osc.start(now); osc.stop(now+.9);
      } else if (type === 'eat') {
        osc.type = 'sine';
        osc.frequency.setValueAtTime(400, now);
        osc.frequency.setValueAtTime(500, now+.1);
        osc.frequency.setValueAtTime(350, now+.2);
        g.gain.setValueAtTime(.1, now);
        g.gain.exponentialRampToValueAtTime(.001, now+.35);
        osc.start(now); osc.stop(now+.35);
      } else if (type === 'levelup') {
        osc.type = 'sine';
        [523,659,784,1047].forEach((f,i) => osc.frequency.setValueAtTime(f, now+i*.13));
        g.gain.setValueAtTime(.15, now);
        g.gain.exponentialRampToValueAtTime(.001, now+.65);
        osc.start(now); osc.stop(now+.65);
      }
    } catch(e){}
  }

  // Inisialisasi AudioContext saat user gesture pertama
  function initAudio() {
    if (!audioCtx) audioCtx = new AudioContext();
    if (audioCtx.state === 'suspended') {
      audioCtx.resume().then(() => {
        if (pendingSound) { _playSound(pendingSound); pendingSound = null; }
      });
    } else if (pendingSound) {
      _playSound(pendingSound); pendingSound = null;
    }
  }
  document.addEventListener('click',    initAudio, { passive: true });
  document.addEventListener('keydown',  initAudio, { passive: true });
  document.addEventListener('touchend', initAudio, { passive: true });

  // ── COSTUME ──────────────────────────────────────
  function setCostume(name) {
    if (!name || name === 'default') { costume.innerHTML = ''; return; }
    if (COSTUME_SVGS[name]) { costume.innerHTML = COSTUME_SVGS[name]; return; }
    const url = BASE + `assets/costumes/${name}.png`;
    costume.innerHTML = `<img src="${url}" onerror="this.parentNode.innerHTML=''">`;
  }

  // ── VISIBILITY ───────────────────────────────────
  function setVisible(v) {
    container.style.display = v ? '' : 'none';
    bubble.style.display    = v ? '' : 'none';
    lvlBanner.style.display = v ? '' : 'none';
    data.isVisible = v;
    const el = menu.querySelector('[data-a="toggle"] [data-i]');
    if (el) el.textContent = v ? t('hide') : t('show');
    chrome.runtime.sendMessage({ type:'SAVE', data: { isVisible: v } });
  }

  // ── ACTIONS ──────────────────────────────────────
  function doFeed() {
    chrome.runtime.sendMessage({ type:'FEED' }, res => {
      if (chrome.runtime.lastError || !res) return;
      data.stats = res.stats;
      go('eat', 2200); particles(['🐟','✨','💛'], 3); sound('eat');
      bubble_show(t('happy'), 3000);
      setTimeout(() => { if (state==='eat') { go('purr',3000); particles(['💕','💖'],3); } }, 2300);
    });
  }

  function doPet() {
    chrome.runtime.sendMessage({ type:'PET' }, res => {
      if (chrome.runtime.lastError || !res) return;
      data.stats = res.stats;
      go('purr', 3500); particles(['💕','💖','💗','❤️'], 4); sound('purr');
      bubble_show(t('purring'), 3500);
    });
  }

  function doSleep() {
    go('sleep'); bubble_show(t('sleeping'), 5000);
    chrome.runtime.sendMessage({ type:'SLEEP' }, res => { if (res) data.stats = res.stats; });
  }

  // ── DRAG ─────────────────────────────────────────
  container.addEventListener('mousedown', e => {
    if (e.button !== 0) return;
    dragging = true; dx = e.clientX; dy = e.clientY;
    const cs = getComputedStyle(root);
    startR = parseInt(cs.right)  || 20;
    startB = parseInt(cs.bottom) || 0;
    e.preventDefault();
  });
  document.addEventListener('mousemove', e => {
    if (!dragging) return;
    root.style.right  = Math.max(0, startR + (dx - e.clientX)) + 'px';
    root.style.bottom = Math.max(0, startB + (dy - e.clientY)) + 'px';
  });
  document.addEventListener('mouseup', () => {
    if (!dragging) return; dragging = false;
    const pos = { x: parseInt(root.style.right)||20, y: parseInt(root.style.bottom)||0 };
    chrome.runtime.sendMessage({ type:'SAVE', data: { position: pos } });
  });

  // ── CLICK / CONTEXT ──────────────────────────────
  container.addEventListener('click', e => {
    e.stopPropagation(); menu.classList.remove('show');
    if (!dragging) doPet();
  });
  container.addEventListener('contextmenu', e => {
    e.preventDefault(); e.stopPropagation(); menu.classList.toggle('show');
  });
  document.addEventListener('click', () => menu.classList.remove('show'));
  menu.addEventListener('click', e => {
    const a = e.target.closest('.meow-mi')?.dataset.a;
    if (!a) return;
    menu.classList.remove('show');
    if (a === 'feed')   doFeed();
    if (a === 'pet')    doPet();
    if (a === 'sleep')  doSleep();
    if (a === 'toggle') setVisible(!data.isVisible);
  });

  // ── IDLE WATCHER ─────────────────────────────────
  function resetIdle() {
    clearTimeout(idleTimer);
    if (state==='sleep'||state==='neglected') return;
    idleTimer = setTimeout(() => {
      if (state==='idle') { go('walk'); setTimeout(()=>{ if(state==='walk') go('idle'); }, 10000); }
    }, 35000);
  }
  document.addEventListener('mousemove', resetIdle, { passive: true });
  document.addEventListener('keydown',   resetIdle, { passive: true });

  // ── URL REACTION ─────────────────────────────────
  function urlReact() {
    const url = location.href;
    const map = [
      [/youtube\.com/,        t('youtube'), 'purr'],
      [/github\.com/,         t('github'),  'idle'],
      [/twitter\.com|x\.com/, t('twitter'), 'neglected'],
      [/google\.com\/search/, t('google'),  'idle'],
    ];
    for (const [re, msg, s] of map) {
      if (re.test(url)) {
        setTimeout(() => { bubble_show(msg, 5000); if (s!=='neglected') go(s,4000); else go(s); }, 2000);
        break;
      }
    }
  }

  // ── i18n ─────────────────────────────────────────
  function t(k) { return LANG[data.language||'id']?.[k] || LANG.id[k] || k; }
  function applyLang() {
    root.querySelectorAll('[data-i]').forEach(el => { el.textContent = t(el.dataset.i); });
  }

  // ── MESSAGES ─────────────────────────────────────
  chrome.runtime.onMessage.addListener((msg, _, sendResponse) => {
    if (msg.type === 'STATS_UPDATE')    { data.stats = msg.stats; if (state!=='sleep') autoState(); }
    if (msg.type === 'LEVEL_UP')        {
      data.level = msg.level; sound('levelup');
      particles(['⭐','✨','🌟','💫'], 6); go('happy', 3000);
      lvlBanner.textContent = `🎉 ${t('levelUp')} ${msg.level}!`;
      lvlBanner.classList.add('show');
      setTimeout(() => lvlBanner.classList.remove('show'), 3200);
      if (msg.newCostume) setTimeout(() => bubble_show(t('newCostume'), 4000), 3500);
    }
    if (msg.type === 'COSTUME_CHANGED') { data.activeCostume = msg.v; setCostume(msg.v); }
    if (msg.type === 'LANG_CHANGED')    { data.language = msg.v; applyLang(); }
    if (msg.type === 'SOUND_CHANGED')   { data.soundEnabled = msg.v; }
    if (msg.type === 'VISIBILITY')      { setVisible(msg.v); }
    if (msg.type === 'PING')            { sendResponse({ ok: true }); }
  });

  // ── INIT ─────────────────────────────────────────
  chrome.runtime.sendMessage({ type:'GET_DATA' }, res => {
    if (chrome.runtime.lastError || !res) return;
    data = res;
    const pos = data.position || {};
    root.style.right  = (pos.x || 20) + 'px';
    root.style.bottom = (pos.y || 0)  + 'px';
    if (!data.isVisible) container.style.display = 'none';
    applyLang();
    setCostume(data.activeCostume);
    autoState();
    go('idle');
    resetIdle();
    urlReact();
    setTimeout(() => bubble_show(t('greeting'), 4000), 800);
    // Sound greeting hanya saat user klik pertama kali
    document.addEventListener('click', () => sound('meow'), { once: true });
  });

})();
