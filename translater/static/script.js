/* =====================================================
   🌌 NovaTranslate — script.js
   55 Languages · 1000+ Characters · Full Features
   ===================================================== */

// ======================================================
// 1. LANGUAGE DATA — 55 Languages
// ======================================================

const LANGUAGES = [
  // Code       Flag  Name
  { code:'en',  flag:'🇬🇧', name:'English'            },
  { code:'ta',  flag:'🇮🇳', name:'Tamil'              },
  { code:'hi',  flag:'🇮🇳', name:'Hindi'              },
  { code:'te',  flag:'🇮🇳', name:'Telugu'             },
  { code:'kn',  flag:'🇮🇳', name:'Kannada'            },
  { code:'ml',  flag:'🇮🇳', name:'Malayalam'          },
  { code:'mr',  flag:'🇮🇳', name:'Marathi'            },
  { code:'gu',  flag:'🇮🇳', name:'Gujarati'           },
  { code:'pa',  flag:'🇮🇳', name:'Punjabi'            },
  { code:'bn',  flag:'🇧🇩', name:'Bengali'            },
  { code:'ur',  flag:'🇵🇰', name:'Urdu'               },
  { code:'si',  flag:'🇱🇰', name:'Sinhala'            },
  { code:'ne',  flag:'🇳🇵', name:'Nepali'             },
  { code:'fr',  flag:'🇫🇷', name:'French'             },
  { code:'es',  flag:'🇪🇸', name:'Spanish'            },
  { code:'de',  flag:'🇩🇪', name:'German'             },
  { code:'it',  flag:'🇮🇹', name:'Italian'            },
  { code:'pt',  flag:'🇵🇹', name:'Portuguese'         },
  { code:'nl',  flag:'🇳🇱', name:'Dutch'              },
  { code:'pl',  flag:'🇵🇱', name:'Polish'             },
  { code:'ru',  flag:'🇷🇺', name:'Russian'            },
  { code:'uk',  flag:'🇺🇦', name:'Ukrainian'          },
  { code:'cs',  flag:'🇨🇿', name:'Czech'              },
  { code:'sk',  flag:'🇸🇰', name:'Slovak'             },
  { code:'ro',  flag:'🇷🇴', name:'Romanian'           },
  { code:'hu',  flag:'🇭🇺', name:'Hungarian'          },
  { code:'sv',  flag:'🇸🇪', name:'Swedish'            },
  { code:'da',  flag:'🇩🇰', name:'Danish'             },
  { code:'fi',  flag:'🇫🇮', name:'Finnish'            },
  { code:'no',  flag:'🇳🇴', name:'Norwegian'          },
  { code:'el',  flag:'🇬🇷', name:'Greek'              },
  { code:'tr',  flag:'🇹🇷', name:'Turkish'            },
  { code:'ar',  flag:'🇸🇦', name:'Arabic'             },
  { code:'he',  flag:'🇮🇱', name:'Hebrew'             },
  { code:'fa',  flag:'🇮🇷', name:'Persian (Farsi)'    },
  { code:'zh-CN',flag:'🇨🇳',name:'Chinese (Simplified)'},
  { code:'zh-TW',flag:'🇹🇼',name:'Chinese (Traditional)'},
  { code:'ja',  flag:'🇯🇵', name:'Japanese'           },
  { code:'ko',  flag:'🇰🇷', name:'Korean'             },
  { code:'vi',  flag:'🇻🇳', name:'Vietnamese'         },
  { code:'th',  flag:'🇹🇭', name:'Thai'               },
  { code:'id',  flag:'🇮🇩', name:'Indonesian'         },
  { code:'ms',  flag:'🇲🇾', name:'Malay'              },
  { code:'tl',  flag:'🇵🇭', name:'Filipino (Tagalog)' },
  { code:'km',  flag:'🇰🇭', name:'Khmer'              },
  { code:'my',  flag:'🇲🇲', name:'Burmese'            },
  { code:'sw',  flag:'🇰🇪', name:'Swahili'            },
  { code:'yo',  flag:'🇳🇬', name:'Yoruba'             },
  { code:'ig',  flag:'🇳🇬', name:'Igbo'               },
  { code:'ha',  flag:'🇳🇬', name:'Hausa'              },
  { code:'am',  flag:'🇪🇹', name:'Amharic'            },
  { code:'af',  flag:'🇿🇦', name:'Afrikaans'          },
  { code:'sq',  flag:'🇦🇱', name:'Albanian'           },
  { code:'bs',  flag:'🇧🇦', name:'Bosnian'            },
  { code:'hr',  flag:'🇭🇷', name:'Croatian'           },
];

// BCP-47 speech synthesis map for each language code
const SPEECH_MAP = {
  'en':'en-US','ta':'ta-IN','hi':'hi-IN','te':'te-IN','kn':'kn-IN',
  'ml':'ml-IN','mr':'mr-IN','gu':'gu-IN','pa':'pa-IN','bn':'bn-IN',
  'ur':'ur-PK','si':'si-LK','ne':'ne-NP','fr':'fr-FR','es':'es-ES',
  'de':'de-DE','it':'it-IT','pt':'pt-PT','nl':'nl-NL','pl':'pl-PL',
  'ru':'ru-RU','uk':'uk-UA','cs':'cs-CZ','sk':'sk-SK','ro':'ro-RO',
  'hu':'hu-HU','sv':'sv-SE','da':'da-DK','fi':'fi-FI','no':'no-NO',
  'el':'el-GR','tr':'tr-TR','ar':'ar-SA','he':'he-IL','fa':'fa-IR',
  'zh-CN':'zh-CN','zh-TW':'zh-TW','ja':'ja-JP','ko':'ko-KR',
  'vi':'vi-VN','th':'th-TH','id':'id-ID','ms':'ms-MY','tl':'tl-PH',
  'km':'km-KH','my':'my-MM','sw':'sw-KE','yo':'yo-NG','ig':'ig-NG',
  'ha':'ha-NG','am':'am-ET','af':'af-ZA','sq':'sq-AL','bs':'bs-BA','hr':'hr-HR',
};

// ======================================================
// 2. POPULATE SELECTORS
// ======================================================

function buildOptions(selectEl, selectedCode) {
  selectEl.innerHTML = '';
  LANGUAGES.forEach(lang => {
    const opt = document.createElement('option');
    opt.value = lang.code;
    opt.textContent = `${lang.flag} ${lang.name}`;
    if (lang.code === selectedCode) opt.selected = true;
    selectEl.appendChild(opt);
  });
}

const sourceLangEl = document.getElementById('sourceLang');
const targetLangEl = document.getElementById('targetLang');

// Default: source = English, target = Tamil
buildOptions(sourceLangEl, 'en');
buildOptions(targetLangEl, 'ta');

// ======================================================
// 3. LANGUAGE SEARCH (filters both dropdowns in real-time)
// ======================================================

const langSearchInput = document.getElementById('langSearchInput');
const searchHintEl    = document.getElementById('searchHint');

langSearchInput.addEventListener('input', () => {
  const query = langSearchInput.value.trim().toLowerCase();
  if (!query) {
    buildOptions(sourceLangEl, sourceLangEl.value);
    buildOptions(targetLangEl, targetLangEl.value);
    searchHintEl.textContent = '';
    return;
  }

  const matches = LANGUAGES.filter(l =>
    l.name.toLowerCase().includes(query) ||
    l.code.toLowerCase().includes(query)
  );

  filterSelect(sourceLangEl, matches);
  filterSelect(targetLangEl, matches);

  searchHintEl.textContent = matches.length > 0
    ? `${matches.length} found`
    : 'No match';
});

function filterSelect(selectEl, matches) {
  const current = selectEl.value;
  selectEl.innerHTML = '';
  matches.forEach(lang => {
    const opt = document.createElement('option');
    opt.value = lang.code;
    opt.textContent = `${lang.flag} ${lang.name}`;
    if (lang.code === current) opt.selected = true;
    selectEl.appendChild(opt);
  });
  // If current value not in filtered set, reset to first match
  if (matches.length > 0 && !matches.find(l => l.code === current)) {
    selectEl.value = matches[0].code;
  }
}

// ======================================================
// 4. ANIMATED STAR FIELD
// ======================================================

const canvas = document.getElementById('starCanvas');
const ctx    = canvas.getContext('2d');
let stars    = [];

function resizeCanvas() {
  canvas.width  = window.innerWidth;
  canvas.height = window.innerHeight;
  spawnStars();
}

function spawnStars() {
  stars = [];
  const count = Math.floor((canvas.width * canvas.height) / 4800);
  for (let i = 0; i < count; i++) {
    stars.push({
      x:      Math.random() * canvas.width,
      y:      Math.random() * canvas.height,
      radius: Math.random() * 1.5 + 0.2,
      alpha:  Math.random(),
      speed:  Math.random() * 0.008 + 0.003,
      phase:  Math.random() * Math.PI * 2,
      drift:  (Math.random() - 0.5) * 0.12,
    });
  }
}

function drawStars(time) {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  for (const s of stars) {
    const alpha = 0.35 + 0.65 * Math.abs(Math.sin(time * s.speed + s.phase));
    ctx.beginPath();
    ctx.arc(s.x, s.y, s.radius, 0, Math.PI * 2);
    ctx.fillStyle = s.radius > 1.1
      ? `rgba(103,232,249,${alpha * 0.8})`
      : `rgba(255,255,255,${alpha})`;
    ctx.fill();
    s.x += s.drift;
    if (s.x < 0)             s.x = canvas.width;
    if (s.x > canvas.width)  s.x = 0;
  }
  requestAnimationFrame(drawStars);
}

window.addEventListener('resize', resizeCanvas);
resizeCanvas();
requestAnimationFrame(drawStars);

// ======================================================
// 5. DOM REFERENCES
// ======================================================

const sourceText     = document.getElementById('sourceText');
const outputText     = document.getElementById('outputText');
const translateBtn   = document.getElementById('translateBtn');
const swapBtn        = document.getElementById('swapBtn');
const clearBtn       = document.getElementById('clearBtn');
const copyBtn        = document.getElementById('copyBtn');
const speakSourceBtn = document.getElementById('speakSourceBtn');
const speakOutputBtn = document.getElementById('speakOutputBtn');
const downloadBtn    = document.getElementById('downloadBtn');
const charCountEl    = document.getElementById('charCount');
const charBarEl      = document.getElementById('charBar');
const toastEl        = document.getElementById('toast');

let currentTranslation = '';
const MAX_CHARS = 1000;

// ======================================================
// 6. CHARACTER COUNTER + PROGRESS BAR
// ======================================================

sourceText.addEventListener('input', () => {
  const len = sourceText.value.length;
  charCountEl.textContent = len;
  const pct = (len / MAX_CHARS) * 100;
  charBarEl.style.width = pct + '%';
  charBarEl.classList.remove('warn', 'full');
  if (pct >= 100) charBarEl.classList.add('full');
  else if (pct >= 80) charBarEl.classList.add('warn');
});

// ======================================================
// 7. TRANSLATION ENGINE
//    MyMemory API — chunks text over 500 chars into
//    multiple requests and joins results seamlessly
// ======================================================

/**
 * Translate a single chunk (≤ 500 chars) via MyMemory API.
 */
async function translateChunk(text, source, target) {
  const url = `https://api.mymemory.translated.net/get?q=${encodeURIComponent(text)}&langpair=${source}|${target}`;
  const res  = await fetch(url);
  if (!res.ok) throw new Error(`Network error ${res.status}`);
  const data = await res.json();
  if (data.responseStatus !== 200) throw new Error(data.responseMessage || 'API error');
  return data.responseData.translatedText;
}

/**
 * Split text into sentence-aware chunks of ≤ 500 chars
 * so long texts translate correctly.
 */
function chunkText(text, maxLen = 490) {
  if (text.length <= maxLen) return [text];

  const chunks = [];
  // Split on sentence boundaries: . ! ? followed by space or end
  const sentences = text.match(/[^.!?\n]+[.!?\n]?\s*/g) || [text];
  let current = '';

  for (const sentence of sentences) {
    if ((current + sentence).length > maxLen) {
      if (current) chunks.push(current.trim());
      // If single sentence > maxLen, force-split by word
      if (sentence.trim().length > maxLen) {
        const words = sentence.trim().split(' ');
        let wordChunk = '';
        for (const word of words) {
          if ((wordChunk + ' ' + word).trim().length > maxLen) {
            if (wordChunk) chunks.push(wordChunk.trim());
            wordChunk = word;
          } else {
            wordChunk = (wordChunk + ' ' + word).trim();
          }
        }
        if (wordChunk) current = wordChunk + ' ';
        else current = '';
      } else {
        current = sentence;
      }
    } else {
      current += sentence;
    }
  }
  if (current.trim()) chunks.push(current.trim());
  return chunks;
}

/**
 * Translate full text (handles 1000 chars via chunking).
 */
async function fetchTranslation(text, source, target) {
  const chunks  = chunkText(text, 490);
  const results = [];
  for (const chunk of chunks) {
    const translated = await translateChunk(chunk, source, target);
    results.push(translated);
  }
  return results.join(' ');
}

// ======================================================
// 8. TYPEWRITER EFFECT
// ======================================================

let typewriterTimer = null;

function typewriterOutput(text) {
  // Cancel any ongoing typewriter
  if (typewriterTimer) clearInterval(typewriterTimer);

  outputText.innerHTML = '';
  outputText.classList.add('typing-cursor');
  let i = 0;

  typewriterTimer = setInterval(() => {
    // For long texts, write faster to avoid slow rendering
    const step = text.length > 400 ? 4 : 1;
    outputText.textContent += text.slice(i, i + step);
    i += step;
    if (i >= text.length) {
      clearInterval(typewriterTimer);
      typewriterTimer = null;
      outputText.classList.remove('typing-cursor');
    }
  }, text.length > 400 ? 10 : 20);
}

// ======================================================
// 9. TRANSLATE HANDLER
// ======================================================

async function handleTranslate() {
  const text   = sourceText.value.trim();
  const source = sourceLangEl.value;
  const target = targetLangEl.value;

  if (!text) {
    showToast('✦ Enter text to translate.'); sourceText.focus(); return;
  }
  if (source === target) {
    showToast('✦ Source and target must differ.'); return;
  }

  // Loading state
  translateBtn.classList.add('loading');
  translateBtn.disabled = true;
  outputText.innerHTML  = '<span class="output-placeholder">📡 Transmitting signal…</span>';
  currentTranslation    = '';

  try {
    const translated   = await fetchTranslation(text, source, target);
    currentTranslation = translated;
    typewriterOutput(translated);
  } catch (err) {
    console.error(err);
    outputText.innerHTML = `<span class="output-placeholder" style="color:#f87171;">⚠ ${err.message || 'Translation failed'}</span>`;
    showToast('⚠ Translation failed. Check connection.');
  } finally {
    translateBtn.classList.remove('loading');
    translateBtn.disabled = false;
  }
}

translateBtn.addEventListener('click', handleTranslate);

// Ctrl/Cmd + Enter shortcut
sourceText.addEventListener('keydown', e => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') handleTranslate();
});

// ======================================================
// 10. SWAP LANGUAGES
// ======================================================

swapBtn.addEventListener('click', () => {
  const tmpCode        = sourceLangEl.value;
  sourceLangEl.value   = targetLangEl.value;
  targetLangEl.value   = tmpCode;

  if (currentTranslation) {
    sourceText.value      = currentTranslation;
    charCountEl.textContent = sourceText.value.length;
    const pct = (sourceText.value.length / MAX_CHARS) * 100;
    charBarEl.style.width = pct + '%';
    currentTranslation    = '';
    outputText.innerHTML  = '<span class="output-placeholder">Your translation will appear here…</span>';
  }
  showToast('↕ Languages swapped!');
});

// ======================================================
// 11. CLEAR
// ======================================================

clearBtn.addEventListener('click', () => {
  sourceText.value        = '';
  charCountEl.textContent = '0';
  charBarEl.style.width   = '0%';
  charBarEl.classList.remove('warn','full');
  outputText.innerHTML    = '<span class="output-placeholder">Your translation will appear here…</span>';
  currentTranslation      = '';
  if (typewriterTimer) { clearInterval(typewriterTimer); typewriterTimer = null; }
  sourceText.focus();
});

// ======================================================
// 12. COPY
// ======================================================

copyBtn.addEventListener('click', async () => {
  if (!currentTranslation) { showToast('✦ Nothing to copy yet.'); return; }
  try {
    await navigator.clipboard.writeText(currentTranslation);
    showToast('✓ Translation copied!');
  } catch {
    const el = document.createElement('textarea');
    el.value = currentTranslation;
    Object.assign(el.style, { position:'fixed', opacity:'0' });
    document.body.appendChild(el);
    el.select();
    document.execCommand('copy');
    document.body.removeChild(el);
    showToast('✓ Translation copied!');
  }
});

// ======================================================
// 13. DOWNLOAD (save as .txt)
// ======================================================

downloadBtn.addEventListener('click', () => {
  if (!currentTranslation) { showToast('✦ Translate first to save.'); return; }

  const srcLang  = LANGUAGES.find(l => l.code === sourceLangEl.value)?.name || sourceLangEl.value;
  const tgtLang  = LANGUAGES.find(l => l.code === targetLangEl.value)?.name || targetLangEl.value;
  const content  = `NovaTranslate\n\nSource (${srcLang}):\n${sourceText.value}\n\nTranslation (${tgtLang}):\n${currentTranslation}`;
  const blob     = new Blob([content], { type: 'text/plain' });
  const url      = URL.createObjectURL(blob);
  const a        = document.createElement('a');
  a.href         = url;
  a.download     = `nova-translation-${tgtLang.toLowerCase().replace(/\s/g,'-')}.txt`;
  a.click();
  URL.revokeObjectURL(url);
  showToast('💾 Saved as .txt file!');
});

// ======================================================
// 14. TEXT-TO-SPEECH
// ======================================================

function speakText(text, langCode) {
  if (!text?.trim()) { showToast('✦ No text to speak.'); return; }
  window.speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text);
  u.lang  = SPEECH_MAP[langCode] || 'en-US';
  u.rate  = 0.95;
  u.pitch = 1.0;
  window.speechSynthesis.speak(u);
}

speakSourceBtn.addEventListener('click', () => speakText(sourceText.value, sourceLangEl.value));
speakOutputBtn.addEventListener('click', () => {
  if (!currentTranslation) { showToast('✦ Translate first.'); return; }
  speakText(currentTranslation, targetLangEl.value);
});

// ======================================================
// 15. SAME-LANGUAGE GUARD
// ======================================================

sourceLangEl.addEventListener('change', () => {
  if (sourceLangEl.value === targetLangEl.value) {
    const other = LANGUAGES.find(l => l.code !== sourceLangEl.value);
    if (other) targetLangEl.value = other.code;
  }
});
targetLangEl.addEventListener('change', () => {
  if (targetLangEl.value === sourceLangEl.value) {
    const other = LANGUAGES.find(l => l.code !== targetLangEl.value);
    if (other) sourceLangEl.value = other.code;
  }
});

// ======================================================
// 16. TOAST
// ======================================================

let toastTimer;
function showToast(msg, ms = 2800) {
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastEl.classList.remove('show'), ms);
}

// ======================================================
// 17. WELCOME TOAST
// ======================================================

window.addEventListener('load', () => {
  setTimeout(() => showToast('✦ 55 languages ready · Type & translate · Ctrl+Enter = quick translate ✦', 4000), 1200);
});