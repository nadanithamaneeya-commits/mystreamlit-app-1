"""
Master CSS stylesheet for MyEduAgentOS — Attendance Agent
Futuristic dark enterprise UI
"""


def get_css() -> str:
    return """
/* ============================================================
   GOOGLE FONTS IMPORT
   ============================================================ */
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800;900&family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@300;400;500;600&display=swap');

/* ============================================================
   CSS CUSTOM PROPERTIES (VARIABLES)
   ============================================================ */
:root {
    --bg-primary: #020810;
    --bg-card: rgba(5, 15, 35, 0.90);
    --bg-card-hover: rgba(8, 20, 50, 0.95);
    --bg-glass: rgba(0, 212, 255, 0.04);
    --bg-glass-hover: rgba(0, 212, 255, 0.08);
    --bg-sidebar: linear-gradient(180deg, #020810 0%, #03101f 50%, #020810 100%);

    --cyan: #00d4ff;
    --cyan-dim: rgba(0, 212, 255, 0.5);
    --cyan-glow: rgba(0, 212, 255, 0.2);
    --blue: #0066ff;
    --blue-dim: rgba(0, 102, 255, 0.5);
    --green: #00ff88;
    --green-dim: rgba(0, 255, 136, 0.5);
    --orange: #ffaa00;
    --orange-dim: rgba(255, 170, 0, 0.5);
    --red: #ff3366;
    --red-dim: rgba(255, 51, 102, 0.5);
    --purple: #7b2ff7;
    --purple-dim: rgba(123, 47, 247, 0.5);
    --yellow: #ffd700;

    --text-primary: #e0f2ff;
    --text-secondary: rgba(180, 210, 240, 0.75);
    --text-muted: rgba(130, 170, 210, 0.5);
    --text-accent: #00d4ff;

    --border-subtle: rgba(0, 212, 255, 0.12);
    --border-active: rgba(0, 212, 255, 0.6);
    --border-glow: 0 0 12px rgba(0, 212, 255, 0.3);

    --radius-sm: 6px;
    --radius-md: 12px;
    --radius-lg: 20px;
    --radius-xl: 28px;

    --transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
    --transition-slow: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);

    --font-main: 'Inter', -apple-system, sans-serif;
    --font-display: 'Orbitron', monospace;
    --font-mono: 'JetBrains Mono', monospace;

    --shadow-card: 0 8px 32px rgba(0, 0, 0, 0.6), 0 1px 0 rgba(0, 212, 255, 0.1) inset;
    --shadow-lift: 0 16px 48px rgba(0, 0, 0, 0.8), 0 0 24px rgba(0, 212, 255, 0.15);
}

/* ============================================================
   KEYFRAME ANIMATIONS
   ============================================================ */
@keyframes pulse-dot {
    0%, 100% { opacity: 1; transform: scale(1); box-shadow: 0 0 0 0 currentColor; }
    50% { opacity: 0.8; transform: scale(1.15); box-shadow: 0 0 0 6px transparent; }
}

@keyframes wave-anim {
    0%, 100% { transform: scaleY(0.3); }
    50% { transform: scaleY(1); }
}

@keyframes ring-expand {
    0% { transform: scale(1); opacity: 0.8; }
    100% { transform: scale(2.2); opacity: 0; }
}

@keyframes grid-shift {
    0% { background-position: 0 0; }
    100% { background-position: 60px 60px; }
}

@keyframes scanline {
    0% { transform: translateY(-100%); }
    100% { transform: translateY(100vh); }
}

@keyframes glow-pulse {
    0%, 100% { box-shadow: 0 0 12px rgba(0, 212, 255, 0.3), 0 0 24px rgba(0, 212, 255, 0.1); }
    50% { box-shadow: 0 0 20px rgba(0, 212, 255, 0.6), 0 0 40px rgba(0, 212, 255, 0.25); }
}

@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-6px); }
}

@keyframes fade-in-up {
    0% { opacity: 0; transform: translateY(20px); }
    100% { opacity: 1; transform: translateY(0); }
}

@keyframes shimmer {
    0% { background-position: -200% center; }
    100% { background-position: 200% center; }
}

@keyframes border-glow {
    0%, 100% { border-color: rgba(0, 212, 255, 0.3); }
    50% { border-color: rgba(0, 212, 255, 0.8); }
}

@keyframes spin-slow {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}

@keyframes dash {
    to { stroke-dashoffset: 0; }
}

/* ============================================================
   GLOBAL RESET & BASE
   ============================================================ */
*, *::before, *::after {
    box-sizing: border-box;
}

html, body {
    margin: 0;
    padding: 0;
    font-family: var(--font-main);
    color: var(--text-primary);
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
}

/* ============================================================
   MAIN APP BACKGROUND
   ============================================================ */
.stApp {
    background-color: var(--bg-primary) !important;
    background-image:
        radial-gradient(ellipse 80% 60% at 20% 20%, rgba(0, 102, 255, 0.08) 0%, transparent 60%),
        radial-gradient(ellipse 60% 50% at 80% 80%, rgba(0, 212, 255, 0.06) 0%, transparent 60%),
        radial-gradient(ellipse 50% 40% at 50% 50%, rgba(123, 47, 247, 0.04) 0%, transparent 70%),
        linear-gradient(
            rgba(0, 212, 255, 0.03) 1px,
            transparent 1px
        ),
        linear-gradient(
            90deg,
            rgba(0, 212, 255, 0.03) 1px,
            transparent 1px
        ) !important;
    background-size: 100% 100%, 100% 100%, 100% 100%, 60px 60px, 60px 60px !important;
    animation: grid-shift 20s linear infinite !important;
    min-height: 100vh;
}

.main .block-container {
    padding: 1rem 1.5rem 2rem !important;
    max-width: 100% !important;
}

/* ============================================================
   SIDEBAR
   ============================================================ */
[data-testid="stSidebar"] {
    background: var(--bg-sidebar) !important;
    border-right: 1px solid var(--border-active) !important;
    box-shadow: 2px 0 24px rgba(0, 212, 255, 0.12) !important;
    position: relative;
}

[data-testid="stSidebar"]::after {
    content: '';
    position: absolute;
    top: 0;
    right: 0;
    width: 1px;
    height: 100%;
    background: linear-gradient(
        180deg,
        transparent 0%,
        var(--cyan) 20%,
        var(--cyan-dim) 50%,
        var(--cyan) 80%,
        transparent 100%
    );
    animation: glow-pulse 3s ease-in-out infinite;
}

[data-testid="stSidebar"] .block-container {
    padding: 1rem !important;
}

/* ============================================================
   SIDEBAR NAVIGATION
   ============================================================ */
[data-testid="stSidebar"] .stRadio > div {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

[data-testid="stSidebar"] .stRadio label {
    display: flex;
    align-items: center;
    padding: 10px 14px;
    border-radius: var(--radius-md);
    cursor: pointer;
    transition: var(--transition);
    border: 1px solid transparent;
    color: var(--text-secondary);
    font-family: var(--font-main);
    font-size: 0.875rem;
    font-weight: 500;
    letter-spacing: 0.02em;
    background: transparent;
}

[data-testid="stSidebar"] .stRadio label:hover {
    background: var(--bg-glass-hover) !important;
    border-color: var(--border-subtle) !important;
    color: var(--cyan) !important;
    box-shadow: 0 0 12px rgba(0, 212, 255, 0.1);
}

[data-testid="stSidebar"] .stRadio [data-testid="stMarkdownContainer"] p {
    color: var(--text-secondary);
    font-size: 0.875rem;
}

/* Active radio state */
[data-testid="stSidebar"] .stRadio [aria-checked="true"] + div {
    background: linear-gradient(135deg, rgba(0, 212, 255, 0.15), rgba(0, 102, 255, 0.1)) !important;
    border: 1px solid var(--cyan-dim) !important;
    border-radius: var(--radius-md);
    box-shadow: 0 0 16px rgba(0, 212, 255, 0.15);
}

/* Hide default radio circles */
[data-testid="stSidebar"] .stRadio input[type="radio"] {
    display: none !important;
}

/* ============================================================
   BUTTONS
   ============================================================ */
.stButton > button {
    background: linear-gradient(135deg, rgba(0, 212, 255, 0.12), rgba(0, 102, 255, 0.08)) !important;
    color: var(--cyan) !important;
    border: 1px solid var(--cyan-dim) !important;
    border-radius: var(--radius-md) !important;
    padding: 10px 24px !important;
    font-family: var(--font-main) !important;
    font-weight: 600 !important;
    font-size: 0.875rem !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
    transition: var(--transition) !important;
    box-shadow: 0 0 0 rgba(0, 212, 255, 0) !important;
    position: relative;
    overflow: hidden;
}

.stButton > button::before {
    content: '';
    position: absolute;
    top: 0; left: -100%;
    width: 100%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(0, 212, 255, 0.1), transparent);
    transition: 0.5s;
}

.stButton > button:hover {
    background: linear-gradient(135deg, rgba(0, 212, 255, 0.2), rgba(0, 102, 255, 0.15)) !important;
    border-color: var(--cyan) !important;
    box-shadow: 0 4px 20px rgba(0, 212, 255, 0.25), 0 0 0 1px rgba(0, 212, 255, 0.4) !important;
    transform: translateY(-2px) !important;
    color: #fff !important;
}

.stButton > button:hover::before {
    left: 100%;
}

.stButton > button:active {
    transform: translateY(0px) !important;
}

/* Primary button variant */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, rgba(0, 212, 255, 0.25), rgba(0, 102, 255, 0.2)) !important;
    border-color: var(--cyan) !important;
}

/* Danger button */
.stButton > button.danger {
    color: var(--red) !important;
    border-color: var(--red-dim) !important;
    background: linear-gradient(135deg, rgba(255, 51, 102, 0.1), rgba(255, 51, 102, 0.05)) !important;
}

/* ============================================================
   INPUTS & FORM ELEMENTS
   ============================================================ */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stNumberInput > div > div > input {
    background: rgba(2, 8, 16, 0.8) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: var(--radius-md) !important;
    color: var(--text-primary) !important;
    font-family: var(--font-main) !important;
    font-size: 0.9rem !important;
    transition: var(--transition) !important;
}

.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus,
.stNumberInput > div > div > input:focus {
    border-color: var(--cyan) !important;
    box-shadow: 0 0 0 2px rgba(0, 212, 255, 0.15), 0 0 16px rgba(0, 212, 255, 0.12) !important;
    outline: none !important;
}

.stTextInput > div > div > input::placeholder,
.stTextArea > div > div > textarea::placeholder {
    color: var(--text-muted) !important;
}

/* Select box */
.stSelectbox > div > div {
    background: rgba(2, 8, 16, 0.8) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: var(--radius-md) !important;
    color: var(--text-primary) !important;
}

.stSelectbox > div > div:focus-within {
    border-color: var(--cyan) !important;
    box-shadow: 0 0 0 2px rgba(0, 212, 255, 0.15) !important;
}

/* Date input */
.stDateInput > div > div > input {
    background: rgba(2, 8, 16, 0.8) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: var(--radius-md) !important;
    color: var(--text-primary) !important;
}

/* Multiselect */
.stMultiSelect > div > div {
    background: rgba(2, 8, 16, 0.8) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: var(--radius-md) !important;
}

/* Labels */
.stTextInput label, .stSelectbox label, .stTextArea label,
.stDateInput label, .stNumberInput label, .stMultiSelect label,
.stRadio label span {
    color: var(--text-secondary) !important;
    font-family: var(--font-main) !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.05em !important;
    text-transform: uppercase !important;
}

/* ============================================================
   TABS
   ============================================================ */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(5, 15, 35, 0.6) !important;
    border-bottom: 1px solid var(--border-subtle) !important;
    border-radius: var(--radius-md) var(--radius-md) 0 0 !important;
    gap: 4px;
    padding: 6px 8px !important;
}

.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: var(--text-muted) !important;
    border: 1px solid transparent !important;
    border-radius: var(--radius-sm) !important;
    font-family: var(--font-main) !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.04em !important;
    transition: var(--transition) !important;
    padding: 8px 18px !important;
}

.stTabs [data-baseweb="tab"]:hover {
    color: var(--cyan) !important;
    background: var(--bg-glass) !important;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(0, 212, 255, 0.15), rgba(0, 102, 255, 0.1)) !important;
    color: var(--cyan) !important;
    border-color: var(--border-subtle) !important;
    box-shadow: 0 0 12px rgba(0, 212, 255, 0.12) !important;
}

.stTabs [data-baseweb="tab-highlight"] {
    background: var(--cyan) !important;
    height: 2px !important;
}

/* ============================================================
   METRIC CARDS
   ============================================================ */
.metric-card {
    background: var(--bg-card);
    border-radius: var(--radius-lg);
    padding: 22px 24px 20px;
    position: relative;
    overflow: hidden;
    border: 1px solid var(--border-subtle);
    box-shadow: var(--shadow-card);
    transition: var(--transition-slow);
    cursor: default;
    animation: fade-in-up 0.5s ease both;
}

.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    border-radius: var(--radius-lg) var(--radius-lg) 0 0;
}

.metric-card::after {
    content: '';
    position: absolute;
    top: -40px; right: -40px;
    width: 120px; height: 120px;
    border-radius: 50%;
    opacity: 0.06;
    filter: blur(20px);
}

.metric-card:hover {
    transform: translateY(-4px);
    box-shadow: var(--shadow-lift);
    border-color: rgba(0, 212, 255, 0.25);
}

.metric-card.cyan::before { background: linear-gradient(90deg, var(--cyan), var(--blue)); }
.metric-card.cyan::after { background: var(--cyan); }
.metric-card.green::before { background: linear-gradient(90deg, var(--green), #00cc70); }
.metric-card.green::after { background: var(--green); }
.metric-card.red::before { background: linear-gradient(90deg, var(--red), #cc2255); }
.metric-card.red::after { background: var(--red); }
.metric-card.orange::before { background: linear-gradient(90deg, var(--orange), #cc8800); }
.metric-card.orange::after { background: var(--orange); }
.metric-card.purple::before { background: linear-gradient(90deg, var(--purple), #5a1fc0); }
.metric-card.purple::after { background: var(--purple); }
.metric-card.blue::before { background: linear-gradient(90deg, var(--blue), var(--cyan)); }
.metric-card.blue::after { background: var(--blue); }

.metric-card .metric-icon {
    font-size: 1.6rem;
    margin-bottom: 10px;
    display: block;
    filter: drop-shadow(0 0 8px currentColor);
}

.metric-card .metric-title {
    font-family: var(--font-main);
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-bottom: 8px;
}

.metric-card .metric-value {
    font-family: var(--font-display);
    font-size: 2.2rem;
    font-weight: 700;
    line-height: 1;
    margin-bottom: 8px;
    background: linear-gradient(135deg, #fff 0%, var(--text-primary) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.metric-card.cyan .metric-value { background: linear-gradient(135deg, #fff, var(--cyan)); -webkit-background-clip: text; background-clip: text; }
.metric-card.green .metric-value { background: linear-gradient(135deg, #fff, var(--green)); -webkit-background-clip: text; background-clip: text; }
.metric-card.red .metric-value { background: linear-gradient(135deg, #fff, var(--red)); -webkit-background-clip: text; background-clip: text; }
.metric-card.orange .metric-value { background: linear-gradient(135deg, #fff, var(--orange)); -webkit-background-clip: text; background-clip: text; }
.metric-card.purple .metric-value { background: linear-gradient(135deg, #fff, var(--purple)); -webkit-background-clip: text; background-clip: text; }
.metric-card.blue .metric-value { background: linear-gradient(135deg, #fff, var(--blue)); -webkit-background-clip: text; background-clip: text; }

.metric-card .metric-delta {
    font-size: 0.78rem;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 4px;
}

.metric-card .metric-delta.up { color: var(--green); }
.metric-card .metric-delta.down { color: var(--red); }
.metric-card .metric-delta.neutral { color: var(--text-muted); }

/* ============================================================
   GLASS PANEL
   ============================================================ */
.glass-panel {
    background: var(--bg-card);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: 24px;
    box-shadow: var(--shadow-card);
    position: relative;
    overflow: hidden;
    animation: fade-in-up 0.5s ease both;
}

.glass-panel::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(0, 212, 255, 0.4), transparent);
}

.glass-panel-title {
    font-family: var(--font-display);
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--cyan);
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* ============================================================
   SECTION HEADER
   ============================================================ */
.section-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 20px;
    padding-bottom: 14px;
    border-bottom: 1px solid var(--border-subtle);
    position: relative;
}

.section-header::after {
    content: '';
    position: absolute;
    bottom: -1px; left: 0;
    width: 80px; height: 2px;
    background: linear-gradient(90deg, var(--cyan), transparent);
    border-radius: 2px;
}

.section-header .sh-icon {
    font-size: 1.4rem;
    filter: drop-shadow(0 0 8px rgba(0, 212, 255, 0.5));
}

.section-header .sh-text h2 {
    font-family: var(--font-display);
    font-size: 1.1rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: var(--text-primary);
    margin: 0;
    background: linear-gradient(135deg, #fff 0%, var(--cyan) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.section-header .sh-text p {
    font-size: 0.78rem;
    color: var(--text-muted);
    margin: 2px 0 0;
    letter-spacing: 0.05em;
}

/* ============================================================
   BADGES
   ============================================================ */
.badge {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    white-space: nowrap;
}

.badge-present {
    background: rgba(0, 255, 136, 0.12);
    color: var(--green);
    border: 1px solid rgba(0, 255, 136, 0.3);
}

.badge-absent {
    background: rgba(255, 51, 102, 0.12);
    color: var(--red);
    border: 1px solid rgba(255, 51, 102, 0.3);
}

.badge-late {
    background: rgba(255, 170, 0, 0.12);
    color: var(--orange);
    border: 1px solid rgba(255, 170, 0, 0.3);
}

.badge-risk-high {
    background: rgba(255, 51, 102, 0.15);
    color: var(--red);
    border: 1px solid rgba(255, 51, 102, 0.4);
    animation: glow-pulse 2s ease-in-out infinite;
}

.badge-risk-med, .badge-risk-medium {
    background: rgba(255, 170, 0, 0.12);
    color: var(--orange);
    border: 1px solid rgba(255, 170, 0, 0.3);
}

.badge-risk-low {
    background: rgba(0, 255, 136, 0.1);
    color: var(--green);
    border: 1px solid rgba(0, 255, 136, 0.25);
}

.badge-info {
    background: rgba(0, 212, 255, 0.1);
    color: var(--cyan);
    border: 1px solid rgba(0, 212, 255, 0.25);
}

/* ============================================================
   STATUS DOTS
   ============================================================ */
.status-dot {
    display: inline-block;
    width: 8px; height: 8px;
    border-radius: 50%;
    animation: pulse-dot 2s ease-in-out infinite;
}

.status-dot.online { background: var(--green); color: var(--green); box-shadow: 0 0 8px var(--green); }
.status-dot.offline { background: var(--red); color: var(--red); box-shadow: 0 0 8px var(--red); }
.status-dot.warning { background: var(--orange); color: var(--orange); box-shadow: 0 0 8px var(--orange); }
.status-dot.idle { background: var(--cyan); color: var(--cyan); box-shadow: 0 0 8px var(--cyan); }

/* ============================================================
   WAVEFORM ANIMATION
   ============================================================ */
.waveform {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 4px;
    height: 48px;
    padding: 8px 0;
}

.wave-bar {
    width: 4px;
    background: linear-gradient(180deg, var(--cyan), var(--blue));
    border-radius: 4px;
    transform-origin: bottom;
    animation: wave-anim 1s ease-in-out infinite;
    box-shadow: 0 0 6px rgba(0, 212, 255, 0.4);
}

.wave-bar:nth-child(1)  { animation-delay: 0.0s; height: 20px; }
.wave-bar:nth-child(2)  { animation-delay: 0.09s; height: 28px; }
.wave-bar:nth-child(3)  { animation-delay: 0.18s; height: 36px; }
.wave-bar:nth-child(4)  { animation-delay: 0.27s; height: 44px; }
.wave-bar:nth-child(5)  { animation-delay: 0.36s; height: 36px; }
.wave-bar:nth-child(6)  { animation-delay: 0.45s; height: 44px; }
.wave-bar:nth-child(7)  { animation-delay: 0.54s; height: 36px; }
.wave-bar:nth-child(8)  { animation-delay: 0.63s; height: 44px; }
.wave-bar:nth-child(9)  { animation-delay: 0.72s; height: 36px; }
.wave-bar:nth-child(10) { animation-delay: 0.81s; height: 28px; }
.wave-bar:nth-child(11) { animation-delay: 0.90s; height: 20px; }

/* ============================================================
   VOICE MIC RING
   ============================================================ */
.voice-mic-container {
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 40px 0;
    position: relative;
}

.voice-mic-ring {
    position: absolute;
    border-radius: 50%;
    border: 2px solid rgba(0, 212, 255, 0.4);
    animation: ring-expand 2s ease-out infinite;
}

.voice-mic-ring:nth-child(1) { width: 100px; height: 100px; animation-delay: 0s; }
.voice-mic-ring:nth-child(2) { width: 100px; height: 100px; animation-delay: 0.6s; }
.voice-mic-ring:nth-child(3) { width: 100px; height: 100px; animation-delay: 1.2s; }

.voice-mic-core {
    width: 80px; height: 80px;
    border-radius: 50%;
    background: linear-gradient(135deg, rgba(0, 212, 255, 0.2), rgba(0, 102, 255, 0.15));
    border: 2px solid var(--cyan-dim);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 2rem;
    box-shadow: 0 0 24px rgba(0, 212, 255, 0.3), inset 0 0 20px rgba(0, 212, 255, 0.05);
    z-index: 10;
    position: relative;
    animation: glow-pulse 2s ease-in-out infinite;
}

/* ============================================================
   HUD BAR
   ============================================================ */
.hud-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: rgba(5, 15, 35, 0.90);
    backdrop-filter: blur(20px);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: 12px 24px;
    margin-bottom: 20px;
    box-shadow: 0 4px 24px rgba(0, 0, 0, 0.4), 0 0 0 1px rgba(0, 212, 255, 0.05) inset;
    font-family: var(--font-mono);
    font-size: 0.8rem;
    letter-spacing: 0.08em;
}

.hud-item {
    display: flex;
    align-items: center;
    gap: 8px;
    color: var(--text-secondary);
}

.hud-item .hud-label {
    color: var(--text-muted);
    text-transform: uppercase;
    font-size: 0.7rem;
}

.hud-item .hud-value {
    color: var(--cyan);
    font-weight: 600;
}

.hud-status {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}

.hud-status.online {
    background: rgba(0, 255, 136, 0.1);
    color: var(--green);
    border: 1px solid rgba(0, 255, 136, 0.25);
}

.hud-status.active {
    background: rgba(0, 212, 255, 0.1);
    color: var(--cyan);
    border: 1px solid rgba(0, 212, 255, 0.25);
}

/* ============================================================
   ACTIVITY ITEMS
   ============================================================ */
.activity-feed {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.activity-item {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 10px 14px;
    background: rgba(0, 0, 0, 0.2);
    border-radius: var(--radius-md);
    border-left: 3px solid var(--border-subtle);
    transition: var(--transition);
}

.activity-item:hover {
    background: rgba(0, 212, 255, 0.04);
    border-left-color: var(--cyan-dim);
}

.activity-item .act-icon {
    font-size: 1rem;
    flex-shrink: 0;
    margin-top: 1px;
}

.activity-item .act-content {
    flex: 1;
    min-width: 0;
}

.activity-item .act-text {
    font-size: 0.82rem;
    color: var(--text-secondary);
    line-height: 1.4;
    margin: 0;
}

.activity-item .act-time {
    font-size: 0.7rem;
    color: var(--text-muted);
    font-family: var(--font-mono);
    margin-top: 2px;
}

/* ============================================================
   STUDENT CARD
   ============================================================ */
.student-cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 16px;
    margin-top: 16px;
}

.student-card {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: 20px 16px;
    text-align: center;
    transition: var(--transition-slow);
    position: relative;
    overflow: hidden;
    cursor: pointer;
}

.student-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, var(--cyan), var(--blue));
    transform: scaleX(0);
    transition: var(--transition);
    transform-origin: left;
}

.student-card:hover::before { transform: scaleX(1); }

.student-card:hover {
    transform: translateY(-4px);
    border-color: var(--border-subtle);
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.5), 0 0 20px rgba(0, 212, 255, 0.08);
}

.student-card .sc-avatar {
    width: 56px; height: 56px;
    border-radius: 50%;
    background: linear-gradient(135deg, rgba(0, 212, 255, 0.2), rgba(0, 102, 255, 0.15));
    border: 2px solid var(--border-subtle);
    display: flex; align-items: center; justify-content: center;
    font-size: 1.4rem;
    margin: 0 auto 12px;
}

.student-card .sc-name {
    font-family: var(--font-main);
    font-weight: 600;
    font-size: 0.9rem;
    color: var(--text-primary);
    margin: 0 0 4px;
}

.student-card .sc-roll {
    font-family: var(--font-mono);
    font-size: 0.75rem;
    color: var(--cyan);
    margin: 0 0 4px;
}

.student-card .sc-section {
    font-size: 0.72rem;
    color: var(--text-muted);
    margin: 0 0 10px;
}

.student-card .sc-pct {
    font-family: var(--font-display);
    font-size: 1.2rem;
    font-weight: 700;
}

/* ============================================================
   DATAFRAME STYLING
   ============================================================ */
.stDataFrame {
    border: 1px solid var(--border-subtle) !important;
    border-radius: var(--radius-md) !important;
    overflow: hidden;
}

.stDataFrame table {
    background: rgba(5, 15, 35, 0.8) !important;
    color: var(--text-primary) !important;
}

.stDataFrame thead th {
    background: rgba(0, 212, 255, 0.08) !important;
    color: var(--cyan) !important;
    font-family: var(--font-main) !important;
    font-size: 0.78rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
    border-bottom: 1px solid var(--border-subtle) !important;
    padding: 12px 16px !important;
}

.stDataFrame tbody tr {
    border-bottom: 1px solid rgba(0, 212, 255, 0.06) !important;
    transition: var(--transition) !important;
}

.stDataFrame tbody tr:hover {
    background: rgba(0, 212, 255, 0.04) !important;
}

.stDataFrame tbody td {
    color: var(--text-secondary) !important;
    font-size: 0.85rem !important;
    padding: 10px 16px !important;
}

/* ============================================================
   PROGRESS BAR
   ============================================================ */
.stProgress > div > div {
    background: rgba(0, 212, 255, 0.15) !important;
    border-radius: 20px !important;
}

.stProgress > div > div > div {
    background: linear-gradient(90deg, var(--cyan), var(--blue)) !important;
    border-radius: 20px !important;
    box-shadow: 0 0 8px rgba(0, 212, 255, 0.4) !important;
}

/* ============================================================
   FILE UPLOADER
   ============================================================ */
[data-testid="stFileUploader"] {
    background: rgba(2, 8, 16, 0.6) !important;
    border: 2px dashed var(--border-subtle) !important;
    border-radius: var(--radius-lg) !important;
    transition: var(--transition) !important;
}

[data-testid="stFileUploader"]:hover {
    border-color: var(--cyan-dim) !important;
    background: rgba(0, 212, 255, 0.03) !important;
}

[data-testid="stFileUploadDropzone"] {
    background: transparent !important;
}

/* ============================================================
   EXPANDER
   ============================================================ */
.streamlit-expanderHeader {
    background: rgba(5, 15, 35, 0.6) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: var(--radius-md) !important;
    color: var(--text-secondary) !important;
    font-weight: 600 !important;
    transition: var(--transition) !important;
}

.streamlit-expanderHeader:hover {
    border-color: var(--cyan-dim) !important;
    color: var(--cyan) !important;
}

.streamlit-expanderContent {
    background: rgba(2, 8, 16, 0.4) !important;
    border: 1px solid var(--border-subtle) !important;
    border-top: none !important;
    border-radius: 0 0 var(--radius-md) var(--radius-md) !important;
}

/* ============================================================
   TOAST / ALERTS
   ============================================================ */
.stSuccess {
    background: rgba(0, 255, 136, 0.1) !important;
    border: 1px solid rgba(0, 255, 136, 0.3) !important;
    border-radius: var(--radius-md) !important;
    color: var(--green) !important;
}

.stError {
    background: rgba(255, 51, 102, 0.1) !important;
    border: 1px solid rgba(255, 51, 102, 0.3) !important;
    border-radius: var(--radius-md) !important;
    color: var(--red) !important;
}

.stWarning {
    background: rgba(255, 170, 0, 0.1) !important;
    border: 1px solid rgba(255, 170, 0, 0.3) !important;
    border-radius: var(--radius-md) !important;
    color: var(--orange) !important;
}

.stInfo {
    background: rgba(0, 212, 255, 0.08) !important;
    border: 1px solid rgba(0, 212, 255, 0.25) !important;
    border-radius: var(--radius-md) !important;
    color: var(--cyan) !important;
}

/* ============================================================
   SPINNER
   ============================================================ */
.stSpinner > div {
    border-color: var(--cyan) transparent transparent transparent !important;
}

/* ============================================================
   SIDEBAR LOGO / BRAND
   ============================================================ */
.sidebar-logo {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 16px 8px 20px;
    border-bottom: 1px solid var(--border-subtle);
    margin-bottom: 16px;
}

.sidebar-logo .logo-icon {
    width: 40px; height: 40px;
    border-radius: 10px;
    background: linear-gradient(135deg, rgba(0, 212, 255, 0.3), rgba(0, 102, 255, 0.2));
    border: 1px solid var(--cyan-dim);
    display: flex; align-items: center; justify-content: center;
    font-size: 1.2rem;
    box-shadow: 0 0 16px rgba(0, 212, 255, 0.2);
    flex-shrink: 0;
}

.sidebar-logo .logo-text h1 {
    font-family: var(--font-display);
    font-size: 0.75rem;
    font-weight: 800;
    letter-spacing: 0.1em;
    color: var(--cyan);
    margin: 0;
    line-height: 1;
}

.sidebar-logo .logo-text p {
    font-size: 0.65rem;
    color: var(--text-muted);
    margin: 3px 0 0;
    letter-spacing: 0.08em;
}

/* ============================================================
   SIDEBAR BOTTOM STATUS
   ============================================================ */
.sidebar-status {
    position: absolute;
    bottom: 20px;
    left: 16px; right: 16px;
    background: rgba(0, 0, 0, 0.3);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: 12px;
}

.sys-stat {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 4px 0;
    font-size: 0.72rem;
    color: var(--text-muted);
}

.sys-stat span:last-child {
    display: flex;
    align-items: center;
    gap: 5px;
    color: var(--text-secondary);
    font-family: var(--font-mono);
}

/* ============================================================
   SCROLLBAR
   ============================================================ */
::-webkit-scrollbar {
    width: 6px;
    height: 6px;
}

::-webkit-scrollbar-track {
    background: rgba(2, 8, 16, 0.8);
    border-radius: 3px;
}

::-webkit-scrollbar-thumb {
    background: rgba(0, 212, 255, 0.3);
    border-radius: 3px;
    transition: background 0.2s;
}

::-webkit-scrollbar-thumb:hover {
    background: rgba(0, 212, 255, 0.6);
}

/* ============================================================
   PLOTLY CHART CONTAINER
   ============================================================ */
.js-plotly-plot {
    border-radius: var(--radius-md);
    overflow: hidden;
}

.plot-container {
    background: transparent !important;
}

/* ============================================================
   HIDE STREAMLIT BRANDING
   ============================================================ */
#MainMenu { visibility: hidden !important; }
footer { visibility: hidden !important; }
header { visibility: hidden !important; }
[data-testid="stToolbar"] { display: none !important; }
[data-testid="stDecoration"] { display: none !important; }
[data-testid="stStatusWidget"] { display: none !important; }

/* ============================================================
   CUSTOM RISK ANALYSIS ELEMENTS
   ============================================================ */
.risk-gauge-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 20px;
}

.risk-score-display {
    font-family: var(--font-display);
    font-size: 3rem;
    font-weight: 900;
    text-align: center;
    line-height: 1;
    margin: 10px 0;
}

.risk-score-display.high { color: var(--red); text-shadow: 0 0 20px rgba(255, 51, 102, 0.5); }
.risk-score-display.medium { color: var(--orange); text-shadow: 0 0 20px rgba(255, 170, 0, 0.5); }
.risk-score-display.low { color: var(--green); text-shadow: 0 0 20px rgba(0, 255, 136, 0.5); }

/* ============================================================
   VOICE STATUS
   ============================================================ */
.voice-status {
    text-align: center;
    padding: 12px;
    font-family: var(--font-display);
    font-size: 0.85rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
}

.voice-status.ready { color: var(--text-muted); }
.voice-status.listening { color: var(--cyan); animation: glow-pulse 1s ease-in-out infinite; }
.voice-status.processing { color: var(--orange); }
.voice-status.detected { color: var(--green); }

/* ============================================================
   WARNING LETTER PREVIEW
   ============================================================ */
.letter-preview {
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-md);
    padding: 24px;
    font-family: var(--font-main);
    font-size: 0.88rem;
    color: var(--text-secondary);
    line-height: 1.7;
    white-space: pre-wrap;
    max-height: 400px;
    overflow-y: auto;
}

/* ============================================================
   SETTINGS FORM
   ============================================================ */
.settings-section {
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-lg);
    padding: 24px;
    margin-bottom: 20px;
}

.settings-section h3 {
    font-family: var(--font-display);
    font-size: 0.85rem;
    letter-spacing: 0.1em;
    color: var(--cyan);
    margin: 0 0 16px;
    text-transform: uppercase;
}

/* ============================================================
   COLUMN LAYOUT HELPERS
   ============================================================ */
[data-testid="column"] {
    animation: fade-in-up 0.4s ease both;
}

/* ============================================================
   PAGE HEADER
   ============================================================ */
.page-header {
    margin-bottom: 24px;
    padding: 20px 24px;
    background: linear-gradient(135deg, rgba(5, 15, 35, 0.95), rgba(2, 8, 16, 0.9));
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-xl);
    display: flex;
    align-items: center;
    gap: 16px;
    position: relative;
    overflow: hidden;
}

.page-header::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, var(--purple), var(--cyan), var(--blue));
}

.page-header::after {
    content: '';
    position: absolute;
    top: -30px; right: -30px;
    width: 150px; height: 150px;
    background: radial-gradient(circle, rgba(0, 212, 255, 0.06) 0%, transparent 70%);
    border-radius: 50%;
}

.page-header .ph-icon {
    font-size: 2.2rem;
    filter: drop-shadow(0 0 12px rgba(0, 212, 255, 0.5));
    flex-shrink: 0;
}

.page-header .ph-content h1 {
    font-family: var(--font-display);
    font-size: 1.3rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    color: var(--text-primary);
    margin: 0 0 4px;
    background: linear-gradient(135deg, #fff 0%, var(--cyan) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.page-header .ph-content p {
    font-size: 0.82rem;
    color: var(--text-muted);
    margin: 0;
    letter-spacing: 0.04em;
}

/* ============================================================
   INFO PANEL
   ============================================================ */
.info-panel {
    background: rgba(0, 212, 255, 0.05);
    border: 1px solid rgba(0, 212, 255, 0.2);
    border-radius: var(--radius-md);
    padding: 14px 18px;
    font-size: 0.85rem;
    color: var(--text-secondary);
    line-height: 1.6;
}

.info-panel strong {
    color: var(--cyan);
}

/* ============================================================
   STAT PILL
   ============================================================ */
.stat-pills {
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
    margin: 16px 0;
}

.stat-pill {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    background: rgba(5, 15, 35, 0.8);
    border: 1px solid var(--border-subtle);
    border-radius: 30px;
    font-size: 0.82rem;
}

.stat-pill .pill-val {
    font-family: var(--font-display);
    font-weight: 700;
    font-size: 1rem;
}

.stat-pill .pill-label {
    color: var(--text-muted);
    font-size: 0.75rem;
}

/* ============================================================
   DIVIDER
   ============================================================ */
.neon-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--cyan-dim), transparent);
    margin: 20px 0;
    border: none;
}

/* ============================================================
   WHATSAPP SECTION
   ============================================================ */
.whatsapp-card {
    background: linear-gradient(135deg, rgba(37, 211, 102, 0.08), rgba(0, 0, 0, 0));
    border: 1px solid rgba(37, 211, 102, 0.25);
    border-radius: var(--radius-lg);
    padding: 24px;
}

/* ============================================================
   RESPONSIVE ADJUSTMENTS
   ============================================================ */
@media (max-width: 768px) {
    .metric-card .metric-value {
        font-size: 1.6rem;
    }

    .page-header .ph-content h1 {
        font-size: 1rem;
    }

    .hud-bar {
        flex-wrap: wrap;
        gap: 8px;
        font-size: 0.7rem;
    }

    .student-cards-grid {
        grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
    }
}

/* ============================================================
   CHECKBOX
   ============================================================ */
.stCheckbox label {
    color: var(--text-secondary) !important;
    font-size: 0.85rem !important;
}

.stCheckbox [data-baseweb="checkbox"] {
    border-color: var(--border-subtle) !important;
}

/* ============================================================
   SLIDER
   ============================================================ */
.stSlider [data-baseweb="slider"] {
    background: rgba(0, 212, 255, 0.15) !important;
}

.stSlider [data-baseweb="thumb"] {
    background: var(--cyan) !important;
    border-color: var(--cyan) !important;
    box-shadow: 0 0 8px rgba(0, 212, 255, 0.5) !important;
}

/* ============================================================
   RADIO BUTTON PILLS
   ============================================================ */
.stRadio [data-baseweb="radio"] {
    border-color: var(--border-subtle) !important;
}

.stRadio [data-baseweb="radio"][aria-checked="true"] {
    border-color: var(--cyan) !important;
    background: var(--cyan) !important;
}

/* ============================================================
   SIDEBAR NAV SECTION TITLES
   ============================================================ */
.nav-section-title {
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--text-muted);
    padding: 12px 14px 4px;
    margin-top: 8px;
}

/* ============================================================
   EMPTY STATE
   ============================================================ */
.empty-state {
    text-align: center;
    padding: 48px 24px;
    color: var(--text-muted);
}

.empty-state .empty-icon {
    font-size: 3rem;
    margin-bottom: 12px;
    filter: grayscale(0.5);
}

.empty-state p {
    font-size: 0.9rem;
    margin: 0;
}

/* ============================================================
   TABLE OVERRIDE
   ============================================================ */
table {
    border-collapse: collapse !important;
    width: 100%;
}

th {
    background: rgba(0, 212, 255, 0.06) !important;
    color: var(--cyan) !important;
    border-bottom: 1px solid var(--border-subtle) !important;
    padding: 10px 14px !important;
    font-size: 0.78rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
}

td {
    color: var(--text-secondary) !important;
    border-bottom: 1px solid rgba(0, 212, 255, 0.05) !important;
    padding: 9px 14px !important;
    font-size: 0.84rem !important;
}

tr:hover td {
    background: rgba(0, 212, 255, 0.03) !important;
}

/* ============================================================
   TOGGLE / SWITCH
   ============================================================ */
[data-baseweb="toggle"] [data-checked="true"] {
    background: var(--cyan) !important;
}

/* ============================================================
   MARKDOWN TEXT OVERRIDES
   ============================================================ */
.stMarkdown p {
    color: var(--text-secondary);
    line-height: 1.7;
}

.stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
    color: var(--text-primary);
    font-family: var(--font-display);
    letter-spacing: 0.06em;
}

.stMarkdown code {
    background: rgba(0, 212, 255, 0.1);
    color: var(--cyan);
    border: 1px solid rgba(0, 212, 255, 0.2);
    border-radius: 4px;
    padding: 2px 6px;
    font-family: var(--font-mono);
    font-size: 0.85em;
}

.stMarkdown ul, .stMarkdown ol {
    color: var(--text-secondary);
}

.stMarkdown blockquote {
    border-left: 3px solid var(--cyan-dim);
    background: rgba(0, 212, 255, 0.04);
    padding: 8px 16px;
    border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
    color: var(--text-secondary);
}
"""
