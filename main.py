import streamlit as st
import pandas as pd
import random
import urllib.parse
import webbrowser

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Tweet Randomizer",
    page_icon="🐦",
    layout="centered",
)

# ── Styling ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    body { background-color: #0f1117; }
    .tweet-card {
        background: linear-gradient(135deg, #1a1f2e, #16213e);
        border: 1px solid #2a3a5c;
        border-radius: 20px;
        padding: 32px 36px;
        margin: 24px 0;
        font-size: 1.15rem;
        line-height: 1.75;
        color: #e8eaf0;
        box-shadow: 0 8px 32px rgba(29, 161, 242, 0.12);
        min-height: 140px;
        position: relative;
    }
    .tweet-card::before {
        content: '"';
        font-size: 4rem;
        color: #1d9bf0;
        opacity: 0.25;
        position: absolute;
        top: 8px;
        left: 20px;
        line-height: 1;
    }
    .tweet-num {
        font-size: 0.75rem;
        color: #5c7099;
        margin-bottom: 8px;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }
    .char-count {
        font-size: 0.78rem;
        color: #5c7099;
        text-align: right;
        margin-top: 8px;
    }
    .char-count.over { color: #e0245e; }
    div[data-testid="stButton"] > button {
        border-radius: 50px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
    }
    .stAlert { border-radius: 12px !important; }
</style>
""", unsafe_allow_html=True)

# ── Load data ──────────────────────────────────────────────────────────────────
SHEET_ID = "1xI7tw2lEnBO2UyPygqfpYAxNOtPdVvLbtK08Y5BLayY"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv"

@st.cache_data(show_spinner="Loading tweets from your spreadsheet…")
def load_tweets():
    df = pd.read_csv(CSV_URL)
    # Find the Tweet column (case-insensitive)
    col_map = {c.strip().lower(): c for c in df.columns}
    tweet_col = col_map.get("tweet")
    if tweet_col is None:
        st.error(f"❌ No 'Tweet' column found. Columns detected: {list(df.columns)}")
        st.stop()
    tweets = df[tweet_col].dropna().astype(str).tolist()
    return tweets

tweets = load_tweets()

# ── Session state ──────────────────────────────────────────────────────────────
if "tweet_index" not in st.session_state:
    st.session_state.tweet_index = random.randint(0, len(tweets) - 1)
if "copied" not in st.session_state:
    st.session_state.copied = False

def pick_new():
    st.session_state.tweet_index = random.randint(0, len(tweets) - 1)
    st.session_state.copied = False

current_tweet = tweets[st.session_state.tweet_index]
char_count = len(current_tweet)
tweet_url = "https://twitter.com/intent/tweet?text=" + urllib.parse.quote(current_tweet)

# ── UI ─────────────────────────────────────────────────────────────────────────
st.markdown("## 🐦 Tweet Randomizer")
st.markdown(f"<p style='color:#5c7099;font-size:0.9rem;'>Loaded <b style='color:#1d9bf0'>{len(tweets)}</b> tweets from your spreadsheet</p>", unsafe_allow_html=True)

# Tweet card
over = char_count > 280
st.markdown(f"""
<div class='tweet-card'>
    <div class='tweet-num'>Tweet #{st.session_state.tweet_index + 1} of {len(tweets)}</div>
    {current_tweet}
    <div class='char-count {"over" if over else ""}'>{char_count}/280 characters{"  ⚠️ over limit" if over else ""}</div>
</div>
""", unsafe_allow_html=True)

# ── Action buttons ─────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns([1.2, 1.2, 1], gap="small")

with col1:
    # Copy — uses a JS trick via st.components
    if st.button("📋  Copy Tweet", use_container_width=True):
        st.session_state.copied = True

    if st.session_state.copied:
        # Inject JS to copy to clipboard
        import streamlit.components.v1 as components
        escaped = current_tweet.replace("`", r"\`").replace("\\", "\\\\")
        components.html(f"""
            <script>
                navigator.clipboard.writeText(`{escaped}`)
                    .catch(() => {{
                        const ta = document.createElement('textarea');
                        ta.value = `{escaped}`;
                        document.body.appendChild(ta);
                        ta.select();
                        document.execCommand('copy');
                        document.body.removeChild(ta);
                    }});
            </script>
        """, height=0)
        st.success("✅ Copied to clipboard!")

with col2:
    st.link_button(
        "🐦  Tweet This",
        url=tweet_url,
        use_container_width=True,
        type="primary",
    )

with col3:
    st.button("🔀  Next Tweet", on_click=pick_new, use_container_width=True)

# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption("Click **Next Tweet** to load a random tweet · **Tweet This** opens Twitter/X with the text pre-filled · **Copy Tweet** copies it to your clipboard.")
