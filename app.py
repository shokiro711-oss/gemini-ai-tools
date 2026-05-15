import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="AI ライティングツール",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        min-width: 220px; max-width: 220px;
        border-right: 3px solid #c7d2fe;
    }
    section[data-testid="stSidebar"] h2 { color: #6366f1 !important; }
    section[data-testid="stSidebar"] h4 { color: #8b5cf6 !important; }

    /* ── Main layout ── */
    .block-container { padding-top: 1.5rem; }

    /* ── Page titles ── */
    h1 { color: #4f46e5 !important; border-bottom: 3px solid #ddd6fe; padding-bottom: 0.3rem; }
    h2 { color: #4338ca !important; }
    h3 { color: #6366f1 !important; }

    /* ── Primary button (generate) ── */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
        border: none !important;
        color: white !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
        letter-spacing: 0.3px;
        transition: all 0.2s ease !important;
    }
    div.stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
        box-shadow: 0 4px 15px rgba(99,102,241,0.4) !important;
        transform: translateY(-1px);
    }

    /* ── Download button (green) ── */
    div.stDownloadButton > button {
        background-color: #059669 !important;
        color: white !important;
        border: none !important;
        border-radius: 6px !important;
        font-weight: 500 !important;
    }
    div.stDownloadButton > button:hover {
        background-color: #047857 !important;
        box-shadow: 0 3px 10px rgba(5,150,105,0.3) !important;
    }

    /* ── Metric cards ── */
    div[data-testid="metric-container"] {
        background: linear-gradient(135deg, #eff6ff 0%, #f5f3ff 100%) !important;
        border: 1px solid #c7d2fe !important;
        border-radius: 10px !important;
        padding: 1rem 1.2rem !important;
    }
    div[data-testid="stMetricValue"] {
        color: #4f46e5 !important;
        font-size: 1.4rem;
        font-weight: 700 !important;
    }
    div[data-testid="stMetricLabel"] { color: #64748b !important; }

    /* ── Divider ── */
    hr { border-top: 1px solid #ddd6fe !important; }
</style>
""", unsafe_allow_html=True)

TOOLS = [
    ("📝", "ブログ記事生成"),
    ("📧", "メール返信文"),
    ("📋", "文章要約"),
    ("✨", "文章改善・校正"),
    ("📱", "SNS投稿文"),
]

# ---------- API helpers ----------

def _get_api_key() -> str:
    return st.session_state.get("api_key") or os.getenv("GEMINI_API_KEY", "")


def generate(prompt: str, temperature: float = 0.7) -> str:
    api_key = _get_api_key()
    if not api_key:
        st.error("サイドバーで Gemini API キーを設定してください。")
        return ""
    genai.configure(api_key=api_key)
    model_name = st.session_state.get("model", "gemini-2.5-flash")
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(temperature=temperature),
        )
        return response.text
    except Exception as e:
        st.error(f"エラーが発生しました: {e}")
        return ""


# ---------- Sidebar ----------

with st.sidebar:
    st.markdown("## ✍️ AI ライティング")
    st.divider()

    tool_labels = [f"{icon} {name}" for icon, name in TOOLS]
    selected = st.radio("ツールを選択", tool_labels, label_visibility="collapsed")
    active_tool = next(name for icon, name in TOOLS if f"{icon} {name}" == selected)

    st.divider()
    st.markdown("#### ⚙️ 設定")

    saved_key = st.session_state.get("api_key", "")
    api_input = st.text_input(
        "Gemini API Key",
        type="password",
        value=saved_key,
        placeholder="AIza...",
    )
    if api_input != saved_key:
        st.session_state.api_key = api_input

    model_choice = st.selectbox(
        "モデル",
        ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"],
        index=0,
    )
    st.session_state.model = model_choice

    if _get_api_key():
        st.success("API キー設定済み ✓")
    else:
        st.warning("API キーを入力してください")


# ---------- Tool: ブログ記事生成 ----------

if active_tool == "ブログ記事生成":
    st.title("📝 ブログ記事生成")
    st.caption("テーマや条件を入力して、構成付きのブログ記事を自動生成します。")

    col_l, col_r = st.columns([2, 1])
    with col_l:
        topic = st.text_area("記事のテーマ", placeholder="例: 在宅ワークの生産性を上げる5つの方法", height=80)
        keywords = st.text_input("キーワード（カンマ区切り、任意）", placeholder="例: 生産性, 在宅, タイムマネジメント")
    with col_r:
        audience = st.selectbox("ターゲット読者", ["一般読者", "ビジネスパーソン", "学生", "主婦・主夫", "シニア層"])
        style = st.selectbox("文体", ["です・ます調", "だ・である調", "カジュアル"])
        length = st.selectbox("文字数", ["短め（500字）", "普通（1000字）", "長め（2000字）"])

    if st.button("記事を生成", type="primary", disabled=not topic):
        length_map = {"短め（500字）": "500字", "普通（1000字）": "1000字", "長め（2000字）": "2000字"}
        prompt = f"""以下の条件でブログ記事を書いてください。

テーマ: {topic}
ターゲット読者: {audience}
文体: {style}
文字数: {length_map[length]}程度
{f"キーワード: {keywords}" if keywords else ""}

タイトル・リード文・見出し付き本文・まとめの構成で書いてください。"""
        with st.spinner("生成中..."):
            result = generate(prompt)
        if result:
            st.divider()
            st.subheader("生成結果")
            st.markdown(result)
            st.download_button("📥 ダウンロード", result, file_name="blog_article.txt", mime="text/plain")


# ---------- Tool: メール返信文 ----------

elif active_tool == "メール返信文":
    st.title("📧 メール返信文")
    st.caption("受信メールと返信の要点を入力して、返信文を自動作成します。")

    received = st.text_area("受信したメール本文", placeholder="返信したいメールの内容をペーストしてください...", height=200)

    col_l, col_r = st.columns(2)
    with col_l:
        points = st.text_area("返信の要点・伝えたいこと", placeholder="例:\n・打ち合わせは来週水曜でOK\n・資料は金曜までに送る", height=120)
    with col_r:
        tone = st.selectbox("トーン", ["ビジネス丁寧", "ビジネスカジュアル", "フレンドリー", "フォーマル"])
        greeting = st.checkbox("冒頭の挨拶を含める", value=True)
        closing = st.checkbox("締めの挨拶を含める", value=True)

    if st.button("返信文を生成", type="primary", disabled=not received):
        tone_desc = {
            "ビジネス丁寧": "丁寧なビジネスメール",
            "ビジネスカジュアル": "ビジネスカジュアルで親しみやすいメール",
            "フレンドリー": "フレンドリーで親しみやすいメール",
            "フォーマル": "フォーマルで格式あるメール",
        }
        prompt = f"""以下の受信メールへの返信文を作成してください。

【受信メール】
{received}

【返信の要点】
{points if points else "一般的な返信"}

【条件】
- トーン: {tone_desc[tone]}
- 冒頭の挨拶: {"含める" if greeting else "省略"}
- 締めの挨拶: {"含める" if closing else "省略"}
- 自然で読みやすい日本語で書いてください"""
        with st.spinner("生成中..."):
            result = generate(prompt)
        if result:
            st.divider()
            st.subheader("生成された返信文")
            st.text_area("", result, height=300, label_visibility="collapsed")
            st.download_button("📥 ダウンロード", result, file_name="email_reply.txt", mime="text/plain")


# ---------- Tool: 文章要約 ----------

elif active_tool == "文章要約":
    st.title("📋 文章要約")
    st.caption("長い文章を入力して、わかりやすく要約します。")

    text = st.text_area("要約したい文章", placeholder="要約したい文章をここに貼り付けてください...", height=300)

    col1, col2, col3 = st.columns(3)
    with col1:
        summary_style = st.selectbox("要約スタイル", ["箇条書き", "段落形式", "一文要約"])
    with col2:
        summary_length = st.selectbox("要約の分量", ["短め（3〜5点）", "普通（5〜8点）", "詳細（8〜10点）"])
    with col3:
        focus = st.selectbox("重点ポイント", ["均等", "結論・要点を優先", "数字・データを優先"])

    if st.button("要約する", type="primary", disabled=not text):
        style_map = {"箇条書き": "箇条書き（・）で", "段落形式": "段落形式で", "一文要約": "一文（100字以内）で"}
        length_map = {"短め（3〜5点）": "3〜5つのポイントに絞り", "普通（5〜8点）": "5〜8つのポイントで", "詳細（8〜10点）": "8〜10つの詳細なポイントで"}
        prompt = f"""以下の文章を要約してください。

【文章】
{text}

【条件】
- {style_map[summary_style]}まとめてください
- {length_map[summary_length]}まとめてください
- 重点: {focus}
- 重要な情報を漏らさず、わかりやすく整理してください"""
        with st.spinner("要約中..."):
            result = generate(prompt, temperature=0.3)
        if result:
            st.divider()
            st.subheader("要約結果")
            st.markdown(result)
            m1, m2, m3 = st.columns(3)
            orig = len(text)
            summ = len(result)
            ratio = round((1 - summ / orig) * 100) if orig else 0
            m1.metric("元の文字数", f"{orig:,} 字")
            m2.metric("要約後", f"{summ:,} 字")
            m3.metric("圧縮率", f"{ratio} %")
            st.download_button("📥 ダウンロード", result, file_name="summary.txt", mime="text/plain")


# ---------- Tool: 文章改善・校正 ----------

elif active_tool == "文章改善・校正":
    st.title("✨ 文章改善・校正")
    st.caption("文章を入力して、改善点の指摘・修正をします。")

    text = st.text_area("改善したい文章", placeholder="改善・校正したい文章を入力してください...", height=250)

    col_l, col_r = st.columns(2)
    with col_l:
        improvements = st.multiselect(
            "改善の種類",
            ["文法・誤字脱字の修正", "表現・語彙の改善", "読みやすさの向上", "論理構成の整理", "文体の統一"],
            default=["文法・誤字脱字の修正", "読みやすさの向上"],
        )
    with col_r:
        output_format = st.radio("出力形式", ["修正済み文章のみ", "修正点の説明付き"])

    if st.button("文章を改善する", type="primary", disabled=not text):
        items = "、".join(improvements) if improvements else "全般的な改善"
        if output_format == "修正点の説明付き":
            prompt = f"""以下の文章を改善してください。

【文章】
{text}

【改善内容】: {items}

次の形式で出力してください:
【改善点の説明】
修正した箇所とその理由を箇条書きで

【改善後の文章】
修正済みの完全な文章"""
        else:
            prompt = f"""以下の文章を改善してください。

【文章】
{text}

【改善内容】: {items}

改善後の文章のみを出力してください。"""
        with st.spinner("改善中..."):
            result = generate(prompt, temperature=0.3)
        if result:
            st.divider()
            st.subheader("改善結果")
            st.markdown(result)
            st.download_button("📥 ダウンロード", result, file_name="improved_text.txt", mime="text/plain")


# ---------- Tool: SNS投稿文 ----------

elif active_tool == "SNS投稿文":
    st.title("📱 SNS投稿文")
    st.caption("テーマを入力して、各SNSに最適化した投稿文を3パターン生成します。")

    col_l, col_r = st.columns([2, 1])
    with col_l:
        topic = st.text_area("投稿のテーマ・内容", placeholder="例: 新しいカフェをオープンした、商品をリリースした、日常のできごとなど", height=100)
        key_msg = st.text_input("強調したいメッセージ（任意）", placeholder="例: 手作りにこだわっています、限定10個です")
    with col_r:
        platform = st.selectbox("プラットフォーム", ["Twitter / X", "Instagram", "LinkedIn", "Facebook", "note"])
        tone = st.selectbox("トーン", ["フレンドリー", "プロフェッショナル", "ユーモラス", "感情的・共感型", "情報提供型"])
        add_hashtags = st.checkbox("ハッシュタグを含める", value=True)

    if st.button("投稿文を生成", type="primary", disabled=not topic):
        guide = {
            "Twitter / X": "140字以内、インパクトのある短文",
            "Instagram": "絵文字多め、改行を活かした読みやすい文体、1000字以内",
            "LinkedIn": "プロフェッショナルな長めの投稿、800字以内",
            "Facebook": "読者とのつながりを意識した親しみやすい文体",
            "note": "ブログ的な読み応えのある文体",
        }
        prompt = f"""以下の条件でSNS投稿文を3パターン作成してください。

テーマ: {topic}
{f"強調メッセージ: {key_msg}" if key_msg else ""}
プラットフォーム: {platform}（{guide[platform]}）
トーン: {tone}
{"ハッシュタグ: 関連するハッシュタグを3〜5個含める" if add_hashtags else "ハッシュタグなし"}

各パターンに「パターン1」「パターン2」「パターン3」と番号を付けて出力してください。"""
        with st.spinner("生成中..."):
            result = generate(prompt)
        if result:
            st.divider()
            st.subheader("生成された投稿文")
            st.markdown(result)
            st.download_button("📥 ダウンロード", result, file_name="sns_post.txt", mime="text/plain")
