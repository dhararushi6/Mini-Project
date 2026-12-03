
import streamlit as st


def load_styles():
    st.markdown(
        """
        <style>
        /* ---------- GLOBAL THEME ---------- */

        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

        :root {
            --bg: #101114;
            --sidebar: #0A0B0D;
            --card: #191A1F;
            --card-hover: #202127;
            --gold: #C6A66B;
            --gold-light: #E0C58F;
            --text: #F5F3EE;
            --muted: #A1A1AA;
            --border: #2B2C32;
        }

        html, body, [class*="css"] {
            font-family: 'DM Sans', sans-serif;
        }

        .stApp {
            background: var(--bg);
            color: var(--text);
        }

        /* ---------- REMOVE STREAMLIT CHROME ---------- */

        #MainMenu, footer {
            visibility: hidden;
        }

        header[data-testid="stHeader"] {
            background: transparent;
        }

        .block-container {
            padding-top: 2.5rem;
            padding-bottom: 3rem;
            max-width: 1250px;
        }

        /* ---------- SIDEBAR ---------- */

        section[data-testid="stSidebar"] {
            background: var(--sidebar);
            border-right: 1px solid var(--border);
        }

        section[data-testid="stSidebar"] > div {
            padding-top: 2rem;
        }

        section[data-testid="stSidebar"] * {
            color: var(--text);
        }

        /* ---------- TYPOGRAPHY ---------- */

        h1, h2, h3 {
            color: var(--text) !important;
            font-family: 'Playfair Display', serif !important;
        }

        p, label, span {
            color: inherit;
        }

        .eyebrow {
            color: var(--gold) !important;
            text-transform: uppercase;
            letter-spacing: 3px;
            font-size: 0.72rem;
            font-weight: 700;
        }

        .hero-title {
            font-family: 'Playfair Display', serif;
            font-size: clamp(2.8rem, 5vw, 4.5rem);
            line-height: 1.08;
            color: var(--text);
            margin: 0.5rem 0 1rem 0;
        }

        .hero-title span {
            color: var(--gold);
        }

        .muted-text {
            color: var(--muted);
            font-size: 1rem;
            line-height: 1.7;
        }

        /* ---------- CARDS ---------- */

        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 16px;
        }

        .feature-card {
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 1.5rem;
            min-height: 180px;
            transition: 0.2s ease;
        }

        .feature-card:hover {
            border-color: var(--gold);
            background: var(--card-hover);
            transform: translateY(-3px);
        }

        .feature-icon {
            color: var(--gold);
            font-size: 1.6rem;
            margin-bottom: 1rem;
        }

        .feature-title {
            color: var(--text);
            font-weight: 700;
            font-size: 1.05rem;
            margin-bottom: 0.5rem;
        }

        .feature-description {
            color: var(--muted);
            font-size: 0.9rem;
            line-height: 1.6;
        }

        /* ---------- BUTTONS ---------- */

        .stButton > button {
            background: var(--gold);
            color: #111111;
            border: 1px solid var(--gold);
            border-radius: 9px;
            padding: 0.55rem 1.2rem;
            font-weight: 700;
            transition: 0.2s ease;
        }

        .stButton > button:hover {
            background: var(--gold-light);
            border-color: var(--gold-light);
            color: #111111;
        }

        /* ---------- INPUTS ---------- */

        .stTextInput input,
        .stTextArea textarea,
        .stSelectbox div[data-baseweb="select"] > div {
            background: #202127 !important;
            color: var(--text) !important;
            border-color: var(--border) !important;
            border-radius: 9px !important;
        }

        .stTextInput label,
        .stTextArea label,
        .stSelectbox label,
        .stFileUploader label {
            color: var(--muted) !important;
        }

        /* ---------- DIVIDERS ---------- */

        hr {
            border-color: var(--border);
        }

        /* ---------- FILE UPLOADER ---------- */

        section[data-testid="stFileUploader"] {
            background: var(--card);
            border: 1px dashed var(--gold);
            border-radius: 12px;
            padding: 1rem;
        }

        /* ---------- ALERTS ---------- */

        div[data-testid="stAlert"] {
            background: var(--card);
            border: 1px solid var(--border);
            color: var(--text);
        }

        </style>
        """,
        unsafe_allow_html=True
    )
