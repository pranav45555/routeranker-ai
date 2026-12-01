"""
Exact visual design system matching the 5 reference dashboards:
1. TransitLens (Network Operations)
2. Transit Data In Motion (GTFS Map Viewer)
3. Dark Blue Multi-Widget Analytics
4. Surpluss (Intelligent Insights & Activity Score)
5. FlowParse (Validation Overview)
"""


def get_custom_css() -> str:
    return """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .stApp {
        background-color: #060A13;
        color: #F1F5F9;
    }

    .block-container {
        padding-top: 1.25rem;
        padding-bottom: 2.5rem;
        max-width: 1480px;
    }

    h1, h2, h3, h4, h5, h6 {
        font-family: 'Inter', sans-serif;
        color: #F8FAFC;
        letter-spacing: -0.02em;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #090F1C;
        border-right: 1px solid #162033;
    }

    section[data-testid="stSidebar"] .stButton > button {
        justify-content: flex-start;
        text-align: left;
        background-color: transparent;
        border: 1px solid transparent;
        color: #94A3B8;
        font-size: 0.88rem;
        font-weight: 500;
        padding: 0.55rem 0.85rem;
        border-radius: 10px;
        transition: all 0.18s ease;
    }

    section[data-testid="stSidebar"] .stButton > button:hover {
        background-color: #111B2E;
        color: #F8FAFC;
        border-color: #1E2D4A;
    }

    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, rgba(37, 99, 235, 0.25) 0%, rgba(14, 165, 233, 0.14) 100%);
        border: 1px solid rgba(56, 189, 248, 0.35);
        color: #FFFFFF;
        font-weight: 600;
    }

    /* Top Bar (TransitLens / FlowParse style) */
    .ref-topbar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: #0B1221;
        border: 1px solid #17233B;
        border-radius: 12px;
        padding: 12px 20px;
        margin-bottom: 18px;
        gap: 12px;
        flex-wrap: wrap;
    }

    .ref-page-head {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 16px;
        gap: 12px;
        flex-wrap: wrap;
    }

    .ref-page-title {
        font-size: 1.65rem;
        font-weight: 700;
        color: #F8FAFC;
        margin: 0;
        line-height: 1.2;
    }

    .ref-page-sub {
        font-size: 0.84rem;
        color: #64748B;
        margin: 4px 0 0 0;
    }

    /* Reference Cards */
    .ref-card {
        background: linear-gradient(180deg, #0D1526 0%, #0A101E 100%);
        border: 1px solid #18253E;
        border-radius: 14px;
        padding: 16px 18px;
        position: relative;
        overflow: hidden;
        transition: border-color 0.2s ease, transform 0.2s ease;
    }

    .ref-card:hover {
        border-color: #283D66;
    }

    .ref-card-blue {
        background: radial-gradient(circle at top right, rgba(37, 99, 235, 0.16), transparent 65%), #0C1424;
    }

    .ref-card-teal {
        background: radial-gradient(circle at top right, rgba(20, 184, 166, 0.16), transparent 65%), #0C1424;
    }

    .ref-card-amber {
        background: radial-gradient(circle at top right, rgba(245, 158, 11, 0.14), transparent 65%), #0C1424;
    }

    .ref-card-purple {
        background: radial-gradient(circle at top right, rgba(139, 92, 246, 0.16), transparent 65%), #0C1424;
    }

    .ref-kpi-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 8px;
    }

    .ref-kpi-label {
        font-size: 0.72rem;
        font-weight: 600;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    .ref-icon-badge {
        width: 30px;
        height: 30px;
        border-radius: 8px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-size: 0.9rem;
    }

    .ref-kpi-val {
        font-size: 1.65rem;
        font-weight: 700;
        color: #F8FAFC;
        line-height: 1.15;
        font-variant-numeric: tabular-nums;
    }

    .ref-kpi-sub {
        font-size: 0.76rem;
        color: #64748B;
        margin-top: 4px;
    }

    .ref-kpi-delta {
        display: inline-block;
        margin-top: 8px;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 999px;
    }

    /* Status Pills */
    .ref-pill {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 600;
        white-space: nowrap;
    }

    .ref-pill-blue { background: rgba(56, 189, 248, 0.14); color: #38BDF8; border: 1px solid rgba(56, 189, 248, 0.3); }
    .ref-pill-green { background: rgba(16, 185, 129, 0.14); color: #34D399; border: 1px solid rgba(16, 185, 129, 0.3); }
    .ref-pill-amber { background: rgba(245, 158, 11, 0.14); color: #FBBF24; border: 1px solid rgba(245, 158, 11, 0.3); }
    .ref-pill-red { background: rgba(239, 68, 68, 0.14); color: #F87171; border: 1px solid rgba(239, 68, 68, 0.3); }
    .ref-pill-purple { background: rgba(139, 92, 246, 0.14); color: #A78BFA; border: 1px solid rgba(139, 92, 246, 0.3); }

    /* Briefing Card (Image 1 & 4) */
    .ref-briefing {
        background: radial-gradient(circle at top right, rgba(56, 189, 248, 0.12), transparent 60%), #0C1424;
        border: 1px solid #1D2D4C;
        border-radius: 14px;
        padding: 18px 20px;
        height: 100%;
    }

    .ref-mini-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 10px;
        margin-top: 14px;
    }

    .ref-mini-box {
        background: #080E1A;
        border: 1px solid #18243C;
        border-radius: 10px;
        padding: 10px 12px;
    }

    /* Alert / Route List Rows (Image 1 & 2) */
    .ref-list-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: #0A111F;
        border: 1px solid #17233B;
        border-radius: 10px;
        padding: 10px 12px;
        margin-bottom: 8px;
    }

    .ref-route-dot {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        min-width: 34px;
        height: 24px;
        padding: 0 7px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
        color: #060A13;
        margin-right: 10px;
    }

    /* Progress Bar (Image 5 FlowParse) */
    .ref-prog-row {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 12px;
        font-size: 0.8rem;
    }

    .ref-prog-track {
        flex: 1;
        height: 7px;
        background: #131E33;
        border-radius: 999px;
        overflow: hidden;
    }

    .ref-prog-fill {
        height: 100%;
        border-radius: 999px;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background-color: #0B1221;
        padding: 5px;
        border-radius: 10px;
        border: 1px solid #17233B;
    }

    .stTabs [data-baseweb="tab"] {
        height: 36px;
        border-radius: 7px;
        color: #94A3B8;
        font-size: 0.84rem;
        font-weight: 500;
        padding: 0 14px;
    }

    .stTabs [aria-selected="true"] {
        background-color: #162440 !important;
        color: #F8FAFC !important;
        border: 1px solid rgba(56, 189, 248, 0.35) !important;
    }

    /* Primary & Secondary Buttons */
    .stButton > button, .stDownloadButton > button {
        background-color: #111B2E;
        color: #F1F5F9;
        border: 1px solid #1E2E4A;
        border-radius: 8px;
        font-size: 0.84rem;
        font-weight: 500;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
        border: 1px solid #3B82F6;
        color: #FFFFFF;
        font-weight: 600;
    }

    /* Inputs */
    .stTextInput input, .stSelectbox div[data-baseweb="select"] > div {
        background-color: #0B1221 !important;
        border-color: #1A2844 !important;
        color: #F1F5F9 !important;
        border-radius: 8px !important;
    }

    /* Responsive */
    @media (max-width: 768px) {
        .block-container { padding: 0.75rem; }
        .ref-mini-grid { grid-template-columns: 1fr; }
    }
    </style>
    """
