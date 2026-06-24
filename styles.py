CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap');

/* ─────────────────────────────────────────
   DESIGN TOKENS
───────────────────────────────────────── */
:root {
  --bg:          #080810;
  --bg-card:     rgba(255,255,255,0.03);
  --bg-card-h:   rgba(255,255,255,0.06);
  --teal:        #00f5d4;
  --teal-dim:    rgba(0,245,212,0.12);
  --teal-glow:   rgba(0,245,212,0.35);
  --purple:      #9b72ff;
  --purple-dim:  rgba(155,114,255,0.15);
  --pink:        #ff6eb4;
  --red:         #ff4757;
  --green:       #2ed573;
  --text-1:      #ffffff;
  --text-2:      #9ca3af;
  --text-3:      #4b5563;
  --border:      rgba(255,255,255,0.07);
  --border-h:    rgba(0,245,212,0.4);
  --ease:        cubic-bezier(0.16,1,0.3,1);
  --ease-bounce: cubic-bezier(0.34,1.56,0.64,1);
}

/* ─────────────────────────────────────────
   GLOBAL RESET & BASE
───────────────────────────────────────── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

.stApp {
  background: var(--bg) !important;
  font-family: 'Inter', sans-serif;
  color: var(--text-1);
  overflow-x: hidden;
}

/* Grain overlay — subtle cinematic texture */
.stApp::after {
  content: "";
  position: fixed;
  inset: 0;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)' opacity='1'/%3E%3C/svg%3E");
  opacity: 0.045;
  pointer-events: none;
  z-index: 99999;
}

/* ─────────────────────────────────────────
   STREAMLIT ELEMENT OVERRIDES
───────────────────────────────────────── */
#MainMenu, footer, header, .stDeployButton { visibility: hidden !important; }

.block-container {
  max-width: 1280px !important;
  padding: 0 2rem !important;
}

/* Scrollbar */
::-webkit-scrollbar { width: 4px; background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(0,245,212,0.2); border-radius: 99px; }

/* Sliders */
div[data-testid="stSlider"] [role="slider"] {
  background: var(--teal) !important;
  box-shadow: 0 0 12px var(--teal-glow) !important;
}
div[data-testid="stSlider"] > div > div > div {
  background: linear-gradient(90deg, var(--teal), var(--purple)) !important;
}

/* Select boxes */
div[data-baseweb="select"] > div {
  background: rgba(255,255,255,0.04) !important;
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
  color: var(--text-1) !important;
  transition: border 0.3s;
}
div[data-baseweb="select"] > div:focus-within {
  border-color: var(--teal) !important;
  box-shadow: 0 0 0 3px var(--teal-dim) !important;
}

/* Number input */
div[data-testid="stNumberInput"] input {
  background: rgba(255,255,255,0.04) !important;
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
  color: var(--text-1) !important;
}

/* ─────────────────────────────────────────
   TABS — ZEPTO PILL STYLE
───────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
  gap: 6px !important;
  background: rgba(255,255,255,0.04) !important;
  border-radius: 999px !important;
  border: 1px solid var(--border) !important;
  padding: 6px !important;
  width: fit-content !important;
  margin: 0 auto 2.5rem auto !important;
}
.stTabs [data-baseweb="tab"] {
  border-radius: 999px !important;
  background: transparent !important;
  color: var(--text-2) !important;
  border: none !important;
  font-size: 0.85rem !important;
  font-weight: 500 !important;
  padding: 8px 20px !important;
  transition: all 0.3s var(--ease) !important;
  letter-spacing: 0.3px;
}
.stTabs [aria-selected="true"] {
  background: rgba(0,245,212,0.12) !important;
  color: var(--teal) !important;
  box-shadow: 0 0 16px var(--teal-dim) !important;
}
.stTabs [data-baseweb="tab-highlight"] { background: transparent !important; }

/* ─────────────────────────────────────────
   BUTTON — ZEPTO PILL CTA
───────────────────────────────────────── */
.stButton > button {
  background: linear-gradient(135deg, var(--teal) 0%, #00c4a7 100%) !important;
  color: #000 !important;
  font-weight: 700 !important;
  font-family: 'Inter', sans-serif !important;
  font-size: 0.9rem !important;
  letter-spacing: 0.5px !important;
  padding: 0.75rem 2.5rem !important;
  border: none !important;
  border-radius: 999px !important;
  cursor: pointer !important;
  transition: all 0.3s var(--ease-bounce) !important;
  position: relative;
  overflow: hidden;
}
.stButton > button::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, rgba(255,255,255,0.2), transparent);
  opacity: 0;
  transition: opacity 0.3s;
}
.stButton > button:hover {
  transform: scale(1.05) translateY(-2px) !important;
  box-shadow: 0 8px 32px var(--teal-glow), 0 0 0 1px rgba(0,245,212,0.3) !important;
}
.stButton > button:hover::before { opacity: 1; }
.stButton > button:active { transform: scale(0.98) !important; }

/* ─────────────────────────────────────────
   HERO SECTION
───────────────────────────────────────── */
.hero-wrap {
  text-align: center;
  padding: 7rem 2rem 5rem;
  position: relative;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: var(--teal-dim);
  border: 1px solid rgba(0,245,212,0.25);
  border-radius: 999px;
  padding: 6px 16px;
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--teal);
  letter-spacing: 1.5px;
  text-transform: uppercase;
  margin-bottom: 2rem;
  animation: fadeSlideUp 0.8s var(--ease) both;
}
.hero-badge .dot {
  width: 6px; height: 6px;
  background: var(--teal);
  border-radius: 50%;
  box-shadow: 0 0 6px var(--teal);
  animation: pulse 2s infinite;
}

.hero-title {
  font-family: 'Space Grotesk', sans-serif;
  font-size: clamp(3.5rem, 8vw, 7rem);
  font-weight: 800;
  line-height: 1;
  letter-spacing: -3px;
  background: linear-gradient(170deg, #ffffff 30%, rgba(255,255,255,0.5) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 1.5rem;
  animation: fadeSlideUp 1s var(--ease) 0.1s both;
}

.hero-subtitle {
  font-size: 1.1rem;
  color: var(--text-2);
  max-width: 600px;
  margin: 0 auto 3rem;
  line-height: 1.7;
  animation: fadeSlideUp 1s var(--ease) 0.2s both;
}

.hero-stats {
  display: flex;
  justify-content: center;
  gap: 2rem;
  flex-wrap: wrap;
  animation: fadeSlideUp 1s var(--ease) 0.3s both;
}
.hero-stat {
  text-align: center;
}
.hero-stat-value {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 2rem;
  font-weight: 700;
  color: var(--teal);
}
.hero-stat-label {
  font-size: 0.75rem;
  color: var(--text-3);
  text-transform: uppercase;
  letter-spacing: 1px;
}
.hero-divider {
  width: 1px;
  background: var(--border);
  height: 48px;
  align-self: center;
}

/* ─────────────────────────────────────────
   KPI CARDS — ZEPTO STYLE
───────────────────────────────────────── */
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1rem;
  margin-bottom: 2.5rem;
}
.kpi-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 24px;
  padding: 2rem 1.5rem;
  text-align: center;
  backdrop-filter: blur(20px);
  position: relative;
  overflow: hidden;
  transition: all 0.4s var(--ease);
  animation: fadeSlideUp 0.7s var(--ease) both;
}
.kpi-card::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--teal-glow), transparent);
  opacity: 0;
  transition: opacity 0.4s;
}
.kpi-card:hover {
  border-color: var(--border-h);
  transform: translateY(-6px);
  box-shadow: 0 20px 60px rgba(0,0,0,0.5), 0 0 0 1px rgba(0,245,212,0.1), 0 -1px 0 rgba(0,245,212,0.3);
  background: var(--bg-card-h);
}
.kpi-card:hover::before { opacity: 1; }

.kpi-label {
  font-size: 0.7rem;
  color: var(--text-3);
  text-transform: uppercase;
  letter-spacing: 2px;
  margin-bottom: 0.75rem;
}
.kpi-value {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 2.8rem;
  font-weight: 700;
  line-height: 1;
  margin-bottom: 0.5rem;
}
.kpi-delta {
  font-size: 0.75rem;
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 10px;
  border-radius: 999px;
}
.kpi-value.teal  { color: var(--teal); text-shadow: 0 0 30px var(--teal-glow); }
.kpi-value.purple { color: var(--purple); text-shadow: 0 0 30px rgba(155,114,255,0.4); }
.kpi-value.red   { color: var(--red); text-shadow: 0 0 30px rgba(255,71,87,0.4); }
.kpi-value.green { color: var(--green); text-shadow: 0 0 30px rgba(46,213,115,0.4); }
.kpi-delta.good  { background: rgba(46,213,115,0.1); color: var(--green); }
.kpi-delta.bad   { background: rgba(255,71,87,0.1); color: var(--red); }
.kpi-delta.neutral { background: rgba(155,114,255,0.1); color: var(--purple); }

/* ─────────────────────────────────────────
   GLASS CARD
───────────────────────────────────────── */
.glass {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 28px;
  padding: 2rem;
  backdrop-filter: blur(16px);
  position: relative;
  overflow: hidden;
  margin-bottom: 1.5rem;
}
.glass-title {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 1.1rem;
  font-weight: 600;
  color: var(--text-1);
  margin-bottom: 0.4rem;
}
.glass-sub {
  font-size: 0.8rem;
  color: var(--text-3);
  margin-bottom: 1.5rem;
}

/* ─────────────────────────────────────────
   SECTION LABELS
───────────────────────────────────────── */
.section-label {
  font-size: 0.7rem;
  font-weight: 600;
  color: var(--teal);
  letter-spacing: 3px;
  text-transform: uppercase;
  margin-bottom: 0.5rem;
}
.section-title {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 2rem;
  font-weight: 700;
  color: var(--text-1);
  margin-bottom: 0.5rem;
  line-height: 1.2;
}

/* ─────────────────────────────────────────
   LIVE OPS — INPUT PANEL
───────────────────────────────────────── */
.ops-panel {
  background: rgba(0,245,212,0.03);
  border: 1px solid rgba(0,245,212,0.1);
  border-radius: 28px;
  padding: 2rem;
}
.ops-panel-title {
  font-size: 0.7rem;
  font-weight: 600;
  color: var(--teal);
  letter-spacing: 3px;
  text-transform: uppercase;
  margin-bottom: 1.5rem;
  display: flex;
  align-items: center;
  gap: 8px;
}
.ops-panel-title .live-dot {
  width: 7px; height: 7px;
  background: var(--teal);
  border-radius: 50%;
  box-shadow: 0 0 8px var(--teal);
  animation: pulse 1.5s infinite;
}

/* ─────────────────────────────────────────
   RESULT CARDS
───────────────────────────────────────── */
.result-hero {
  text-align: center;
  padding: 2.5rem;
  border-radius: 24px;
  margin-bottom: 1.5rem;
  position: relative;
  overflow: hidden;
}
.result-hero.low-risk {
  background: linear-gradient(135deg, rgba(46,213,115,0.08), rgba(0,245,212,0.05));
  border: 1px solid rgba(46,213,115,0.2);
}
.result-hero.high-risk {
  background: linear-gradient(135deg, rgba(255,71,87,0.08), rgba(255,110,180,0.05));
  border: 1px solid rgba(255,71,87,0.2);
}
.result-eta {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 5rem;
  font-weight: 800;
  line-height: 1;
}
.result-eta.low-risk { color: var(--teal); }
.result-eta.high-risk { color: var(--red); }
.result-eta-label {
  font-size: 0.8rem;
  color: var(--text-2);
  text-transform: uppercase;
  letter-spacing: 2px;
  margin-top: 0.5rem;
}
.result-verdict {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  margin-top: 1rem;
  padding: 6px 16px;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
}
.result-verdict.good { background: rgba(46,213,115,0.15); color: var(--green); }
.result-verdict.bad  { background: rgba(255,71,87,0.15); color: var(--red); }

/* ─────────────────────────────────────────
   METRIC BARS (ANIMATED)
───────────────────────────────────────── */
.metric-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 1rem;
}
.metric-label {
  font-size: 0.8rem;
  color: var(--text-2);
  min-width: 130px;
}
.metric-track {
  flex: 1;
  height: 6px;
  background: rgba(255,255,255,0.06);
  border-radius: 99px;
  overflow: hidden;
}
.metric-fill {
  height: 100%;
  border-radius: 99px;
  animation: barGrow 1.2s var(--ease) both;
}
.metric-fill.teal-fill   { background: linear-gradient(90deg, var(--teal), #00c4a7); box-shadow: 0 0 8px var(--teal-glow); }
.metric-fill.red-fill    { background: linear-gradient(90deg, var(--red), #ff8c94); }
.metric-fill.purple-fill { background: linear-gradient(90deg, var(--purple), #c4a5ff); }
.metric-pct {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.8rem;
  color: var(--text-2);
  min-width: 38px;
  text-align: right;
}

/* ─────────────────────────────────────────
   INSIGHT CARDS (WHY ANALYSIS)
───────────────────────────────────────── */
.insight-card {
  background: rgba(255,255,255,0.02);
  border: 1px solid var(--border);
  border-left: 3px solid var(--teal);
  border-radius: 16px;
  padding: 1.25rem 1.5rem;
  margin-bottom: 0.75rem;
  animation: fadeSlideUp 0.5s var(--ease) both;
  transition: all 0.3s var(--ease);
}
.insight-card:hover { background: rgba(0,245,212,0.03); border-left-color: var(--purple); }
.insight-card.danger { border-left-color: var(--red); }
.insight-card.warning { border-left-color: #f59e0b; }
.insight-card-title {
  font-weight: 600;
  font-size: 0.9rem;
  color: var(--text-1);
  margin-bottom: 4px;
}
.insight-card-text {
  font-size: 0.8rem;
  color: var(--text-2);
  line-height: 1.5;
}
.insight-tag {
  display: inline-block;
  background: var(--teal-dim);
  color: var(--teal);
  font-size: 0.65rem;
  font-weight: 600;
  letter-spacing: 1px;
  text-transform: uppercase;
  padding: 2px 10px;
  border-radius: 999px;
  margin-bottom: 8px;
}
.insight-tag.danger { background: rgba(255,71,87,0.1); color: var(--red); }
.insight-tag.warning { background: rgba(245,158,11,0.1); color: #f59e0b; }

/* ─────────────────────────────────────────
   ACTION CHIPS
───────────────────────────────────────── */
.action-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 1.5rem;
}
.action-chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: rgba(255,255,255,0.04);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 8px 18px;
  font-size: 0.8rem;
  color: var(--text-1);
  transition: all 0.3s var(--ease);
  cursor: default;
}
.action-chip:hover { background: var(--teal-dim); border-color: rgba(0,245,212,0.3); }
.action-chip .chip-icon { color: var(--teal); font-size: 1rem; }

/* ─────────────────────────────────────────
   CONCLUSION CARDS
───────────────────────────────────────── */
.conclusion-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 28px;
  padding: 2.5rem;
  height: 100%;
  transition: all 0.4s var(--ease);
}
.conclusion-card:hover {
  border-color: var(--border-h);
  box-shadow: 0 20px 60px rgba(0,0,0,0.4);
}
.conclusion-icon {
  font-size: 2.5rem;
  margin-bottom: 1rem;
}
.conclusion-title {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 1.3rem;
  font-weight: 700;
  margin-bottom: 0.75rem;
  color: var(--text-1);
}
.conclusion-list {
  list-style: none;
  padding: 0;
}
.conclusion-list li {
  font-size: 0.85rem;
  color: var(--text-2);
  padding: 8px 0;
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: flex-start;
  gap: 10px;
  line-height: 1.5;
}
.conclusion-list li::before {
  content: '→';
  color: var(--teal);
  flex-shrink: 0;
  font-weight: 700;
}
.conclusion-list li:last-child { border-bottom: none; }
.conclusion-rec {
  margin-top: 1.5rem;
  padding: 1rem 1.25rem;
  background: var(--teal-dim);
  border: 1px solid rgba(0,245,212,0.2);
  border-radius: 16px;
  font-size: 0.82rem;
  color: var(--teal);
  line-height: 1.5;
}

/* ─────────────────────────────────────────
   FOOTER
───────────────────────────────────────── */
.app-footer {
  text-align: center;
  padding: 4rem 2rem;
  border-top: 1px solid var(--border);
  margin-top: 5rem;
  color: var(--text-3);
  font-size: 0.78rem;
  letter-spacing: 1px;
}
.app-footer span { color: var(--teal); }

/* ─────────────────────────────────────────
   ANIMATIONS
───────────────────────────────────────── */
@keyframes fadeSlideUp {
  from { opacity: 0; transform: translateY(28px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50%       { opacity: 0.5; transform: scale(0.85); }
}
@keyframes barGrow {
  from { width: 0 !important; }
}
@keyframes shimmer {
  0%   { background-position: -200% center; }
  100% { background-position: 200% center; }
}
@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>
"""
