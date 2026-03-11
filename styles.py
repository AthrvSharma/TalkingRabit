"""
Talking Rabbitt — Premium CSS Styles & Animations
"""

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ─── Global ─── */
* { font-family: 'Inter', sans-serif !important; }
.main .block-container { padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1200px; }

/* ─── Animated Background ─── */
.stApp {
    background: linear-gradient(135deg, #0a0a1a 0%, #0f0a2e 30%, #0a0a1a 60%, #1a0a2e 100%);
    background-size: 400% 400%;
    animation: gradientShift 15s ease infinite;
}
@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* ─── Floating Particles (pseudo) ─── */
.hero-container {
    position: relative; text-align: center;
    padding: 2rem 0 1rem 0;
}
.hero-container::before {
    content: ''; position: absolute; top: -20px; left: 50%; width: 300px; height: 300px;
    background: radial-gradient(circle, rgba(124,58,237,0.15) 0%, transparent 70%);
    transform: translateX(-50%); border-radius: 50%;
    animation: pulse 4s ease-in-out infinite;
    pointer-events: none; z-index: 0;
}
@keyframes pulse {
    0%, 100% { transform: translateX(-50%) scale(1); opacity: 0.5; }
    50% { transform: translateX(-50%) scale(1.3); opacity: 0.8; }
}

.hero-title {
    font-size: 3rem; font-weight: 900; line-height: 1.1; margin-bottom: 0.3rem;
    background: linear-gradient(135deg, #7C3AED 0%, #A78BFA 40%, #C4B5FD 70%, #7C3AED 100%);
    background-size: 200% auto;
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    animation: shimmer 3s linear infinite;
    position: relative; z-index: 1;
}
@keyframes shimmer {
    0% { background-position: 0% center; }
    100% { background-position: 200% center; }
}

.hero-sub {
    color: #94A3B8; font-size: 1.05rem; font-weight: 400;
    position: relative; z-index: 1;
}

/* ─── Glassmorphism Cards ─── */
.glass-card {
    background: rgba(30, 30, 60, 0.6);
    backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(124, 58, 237, 0.2);
    border-radius: 16px; padding: 1.3rem; text-align: center;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative; overflow: hidden;
}
.glass-card::before {
    content: ''; position: absolute; top: 0; left: -100%; width: 100%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(124,58,237,0.08), transparent);
    transition: left 0.5s;
}
.glass-card:hover { border-color: rgba(124, 58, 237, 0.5); transform: translateY(-4px); box-shadow: 0 8px 32px rgba(124, 58, 237, 0.15); }
.glass-card:hover::before { left: 100%; }

.card-icon { font-size: 1.6rem; margin-bottom: 0.3rem; }
.card-value { font-size: 1.9rem; font-weight: 800; color: #C4B5FD; letter-spacing: -0.02em; }
.card-label { font-size: 0.78rem; color: #64748B; text-transform: uppercase; letter-spacing: 0.08em; margin-top: 4px; font-weight: 600; }

/* ─── Chat Messages ─── */
.chat-user {
    background: linear-gradient(135deg, rgba(124,58,237,0.12), rgba(124,58,237,0.05));
    border-left: 3px solid #7C3AED; padding: 1rem 1.2rem;
    border-radius: 0 14px 14px 0; margin: 0.6rem 0;
    animation: slideInRight 0.3s ease-out;
}
.chat-bot {
    background: linear-gradient(135deg, rgba(16,185,129,0.08), rgba(16,185,129,0.03));
    border-left: 3px solid #10B981; padding: 1rem 1.2rem;
    border-radius: 0 14px 14px 0; margin: 0.6rem 0;
    animation: slideInLeft 0.4s ease-out;
}
@keyframes slideInRight { from { opacity: 0; transform: translateX(20px); } to { opacity: 1; transform: translateX(0); } }
@keyframes slideInLeft { from { opacity: 0; transform: translateX(-20px); } to { opacity: 1; transform: translateX(0); } }

.chat-user .chat-label { color: #A78BFA; font-weight: 700; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; }
.chat-bot .chat-label { color: #10B981; font-weight: 700; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; }
.chat-content { color: #E2E8F0; margin-top: 0.4rem; line-height: 1.6; }

/* ─── Suggestion Pills ─── */
.stButton > button {
    border: 1px solid rgba(124, 58, 237, 0.25) !important;
    border-radius: 24px !important; background: rgba(30, 30, 60, 0.5) !important;
    color: #C4B5FD !important; transition: all 0.3s !important;
    font-size: 0.82rem !important; padding: 0.5rem 1.1rem !important;
    backdrop-filter: blur(10px) !important;
}
.stButton > button:hover {
    border-color: #7C3AED !important; background: rgba(124,58,237,0.2) !important;
    color: #fff !important; transform: scale(1.02) !important;
    box-shadow: 0 4px 20px rgba(124, 58, 237, 0.25) !important;
}

/* ─── Sidebar ─── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0a0a1f 0%, #0d0d2a 100%) !important;
    border-right: 1px solid rgba(124,58,237,0.15);
}
section[data-testid="stSidebar"] .stMarkdown h2 { color: #C4B5FD; font-size: 1.1rem; }

/* ─── Quality Badges ─── */
.badge-excellent { display: inline-block; background: rgba(16,185,129,0.15); color: #10B981; padding: 3px 10px; border-radius: 12px; font-size: 0.75rem; font-weight: 600; }
.badge-good { display: inline-block; background: rgba(245,158,11,0.15); color: #F59E0B; padding: 3px 10px; border-radius: 12px; font-size: 0.75rem; font-weight: 600; }
.badge-poor { display: inline-block; background: rgba(239,68,68,0.15); color: #EF4444; padding: 3px 10px; border-radius: 12px; font-size: 0.75rem; font-weight: 600; }

/* ─── Onboarding Steps ─── */
.step-card {
    background: rgba(30, 30, 60, 0.4); border: 1px solid rgba(124,58,237,0.15);
    border-radius: 16px; padding: 2rem 1.5rem; text-align: center;
    transition: all 0.3s; cursor: default;
}
.step-card:hover { border-color: rgba(124,58,237,0.4); transform: translateY(-3px); }
.step-num { font-size: 2.5rem; font-weight: 900; color: #7C3AED; opacity: 0.3; }
.step-icon { font-size: 2rem; margin: 0.5rem 0; }
.step-text { color: #94A3B8; font-size: 0.9rem; }

/* ─── Tab Styling ─── */
.stTabs [data-baseweb="tab-list"] { gap: 8px; background: transparent; }
.stTabs [data-baseweb="tab"] {
    border-radius: 10px; padding: 8px 20px;
    background: rgba(30,30,60,0.4); border: 1px solid rgba(124,58,237,0.15);
    color: #94A3B8;
}
.stTabs [aria-selected="true"] {
    background: rgba(124,58,237,0.2) !important; border-color: #7C3AED !important;
    color: #C4B5FD !important;
}

/* ─── Expander ─── */
.streamlit-expanderHeader { background: rgba(30,30,60,0.3) !important; border-radius: 10px !important; }

/* ─── Divider ─── */
hr { border-color: rgba(124,58,237,0.12) !important; }

/* ─── Hide Streamlit chrome ─── */
#MainMenu, footer, header { visibility: hidden; }

/* ─── Loading animation ─── */
.loading-dots span {
    display: inline-block; width: 8px; height: 8px; border-radius: 50%;
    background: #7C3AED; margin: 0 3px;
    animation: bounce 1.4s infinite ease-in-out both;
}
.loading-dots span:nth-child(1) { animation-delay: -0.32s; }
.loading-dots span:nth-child(2) { animation-delay: -0.16s; }
@keyframes bounce {
    0%, 80%, 100% { transform: scale(0); }
    40% { transform: scale(1); }
}
</style>
"""
