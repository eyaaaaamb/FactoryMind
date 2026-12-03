"""The web page (Streamlit). It draws the screen and calls rag.answer().

Run with: streamlit run src/app.py
Streamlit re-runs this whole file from top to bottom at every click.
"""
import html

import streamlit as st

import config
from rag import answer

# Every visible label, in both languages. To add a language, add one entry here.
TEXT = {
    "English": {
        "site": "Dobot official website",
        "cr": "CR Series",
        "title": "Ask the Dobot CR Series manual",
        "subtitle": "Answers from the official user guide, with a link to the exact page.",
        "label": "Your question",
        "placeholder": "Type your question here",
        "button": "Ask",
        "spinner": "Searching and thinking...",
        "answer": "Answer",
        "sources": "Sources",
        "page": "Page {p} (PDF page {pdf})",
    },
    "中文": {
        "site": "Dobot 官方网站",
        "cr": "CR 系列",
        "title": "向 Dobot CR 系列手册提问",
        "subtitle": "答案来自官方用户手册，并附有精确页面链接。",
        "label": "你的问题",
        "placeholder": "请输入你的问题",
        "button": "提问",
        "spinner": "正在检索并生成答案…",
        "answer": "答案",
        "sources": "来源",
        "page": "第 {p} 页（PDF 第 {pdf} 页）",
    },
}

# Blue and white style. "margin: 0 -9999px" with matching padding is a trick
# that stretches the blue bars to the full width of the browser window.
CSS = """
header[data-testid="stHeader"] {display: none;}
.stApp {overflow-x: hidden;}
.block-container {padding-top: 0 !important; max-width: 900px;}
.topbar {background: #0a2540; margin: 0 -9999px; padding: 18px 9999px;
         display: flex; justify-content: space-between; align-items: center;}
.topbar .brand {color: #fff; font-size: 26px; font-weight: 700; letter-spacing: 1px;}
.topbar a {color: #8cc2ff; text-decoration: none; margin-left: 24px; font-size: 15px;}
.topbar a:hover {color: #fff;}
.hero {background: #e8f1fd; margin: 0 -9999px 32px; padding: 40px 9999px;}
.hero h1 {color: #0a2540; font-size: 38px; margin: 0 0 8px;}
.hero p {color: #1565d8; margin: 0; font-size: 18px;}
.src-card {display: block; background: #e8f1fd; border-left: 6px solid #1565d8;
           border-radius: 8px; padding: 12px 16px; margin-bottom: 10px;
           text-decoration: none !important; color: #0a2540 !important;}
.src-card:hover {background: #d3e5fb;}
.src-card b {color: #1565d8;}
.src-card small {display: block; opacity: .75;}
div.stButton > button {background: #1565d8; color: #fff; border: 0;
                       border-radius: 24px; padding: 8px 32px;}
div.stButton > button:hover {background: #0a2540; color: #fff;}
"""


def render_source(c: dict, t: dict) -> None:
    """Show one source as a blue card; clicking it opens the PDF at that page."""
    pdf_page = c["printed_page"] + config.PAGE_OFFSET  # the PDF viewer counts from the cover
    link = f"{config.APP_URL}/app/static/{c['file']}#page={pdf_page}"
    label = t["page"].format(p=c["printed_page"], pdf=pdf_page)
    st.markdown(
        f'<a class="src-card" href="{link}" target="_blank">'
        f'<b>{label}</b>'
        f'<small>{html.escape(c["file"])}</small>'
        f'<small>{html.escape(c["section_path"])}</small></a>',
        unsafe_allow_html=True,
    )


st.set_page_config(page_title="FactoryMind", page_icon="🤖")

# The language switch stores its value in st.session_state["lang"].
lang = st.session_state.get("lang", "English")
t = TEXT[lang]

st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
st.markdown(f"""
<div class="topbar">
  <span class="brand">FactoryMind</span>
  <span>
    <a href="{config.DOBOT_SITE}" target="_blank">{t["site"]}</a>
    <a href="{config.DOBOT_CR}" target="_blank">{t["cr"]}</a>
  </span>
</div>
<div class="hero">
  <h1>{t["title"]}</h1>
  <p>{t["subtitle"]}</p>
</div>
""", unsafe_allow_html=True)

st.radio("Language / 语言", ["English", "中文"], key="lang", horizontal=True)
question = st.text_input(t["label"], placeholder=t["placeholder"])

if st.button(t["button"]) and question:
    with st.spinner(t["spinner"]):
        # Saved in the session, so the answer stays when the language is switched.
        st.session_state["result"] = answer(question)

result = st.session_state.get("result")
if result:
    st.subheader(t["answer"])
    st.markdown(result.text)
    if result.sources:  # greetings and refusals have no sources
        st.subheader(t["sources"])
        for source in result.sources:
            render_source(source, t)