"""
SUNO歌詞ジェネレーター
シンガーソングライタースタイルの歌詞を毎回ユニークに生成します
"""

import streamlit as st
import anthropic
import random
import json
import re
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# .env からAPIキーを読み込む
load_dotenv(Path(__file__).parent / ".env")

# ─────────────────────────────────────────────
# 定数・バリエーションプール
# ─────────────────────────────────────────────

THEMES = [
    ("別れと再生", "喪失と再起、終わりの中にある希望"),
    ("夜明け前の静けさ", "眠れない夜、夜明けを待つ心情"),
    ("遠距離の繋がり", "物理的に離れていても感じる絆"),
    ("自分との和解", "完璧でない自分を受け入れる旅"),
    ("都市の孤独と温もり", "街の中の孤独、見知らぬ人との一瞬の繋がり"),
    ("成長の痛み", "変わることへの戸惑いと期待"),
    ("記憶の中の場所", "もう戻れない故郷・過去の風景"),
    ("今この瞬間に生きる", "過去でも未来でもなく「今」への賛歌"),
    ("逃げ出したい気持ちと留まる理由", "葛藤と決断"),
    ("誰かを想う静かな愛", "叫ばない、静かで深い愛情"),
    ("春の終わりと夏の始まり", "季節の変わり目にある感情の揺らぎ"),
    ("夢と現実のはざま", "理想と現実の間で揺れる心"),
    ("友情という名の永遠", "変わっても変わらない友との記憶"),
    ("光を追いかける", "諦めずに前進する、光への渇望"),
    ("海辺の午後", "日常の中にある小さな幸福"),
    ("雨の日のルーティン", "憂鬱な日々の中に見つける美しさ"),
    ("初めての失恋", "痛みと学びが交差する経験"),
    ("旅の途中", "目的地より過程そのものが人生"),
    ("言えなかった言葉", "後悔、タイミングを逃した告白"),
    ("深夜のラジオ", "眠れない夜に寄り添う声と音楽"),
]

MOODS = [
    ("温かく希望に満ちた", "warm, hopeful, uplifting"),
    ("切なくも前向きな", "bittersweet, tender, moving forward"),
    ("爽やかで解放的な", "refreshing, liberating, breezy"),
    ("静かで内省的な", "quiet, introspective, intimate"),
    ("エネルギッシュで疾走感のある", "energetic, driving, exhilarating"),
    ("懐かしくノスタルジックな", "nostalgic, warm, reminiscent"),
    ("明るくポップな", "bright, cheerful, pop"),
    ("幻想的で透明感のある", "dreamy, ethereal, crystalline"),
    ("力強く心に刺さる", "powerful, anthemic, catchy"),
    ("しっとりと感動的な", "soulful, moving, emotional"),
]

PERSPECTIVES = [
    "一人称（「私」視点・独白スタイル）",
    "二人称（「あなた」への語りかけ）",
    "三人称（ある人物を見守る視点）",
    "複数形（「私たち」の共鳴）",
    "時間軸をまたぐ（過去の自分と今の自分の対話）",
]

SETTINGS = [
    "都市・駅・街並み",
    "海辺・港",
    "山・森・自然",
    "部屋・アパート",
    "学校・放課後",
    "旅先・知らない街",
    "幼い頃の故郷",
    "夜の繁華街",
    "早朝の公園",
    "季節の変わり目の空",
]

STRUCTURES = [
    "Verse / Pre-Chorus / Chorus / Verse / Pre-Chorus / Chorus / Bridge / Final Chorus",
    "Verse / Chorus / Verse / Chorus / Bridge / Chorus",
    "Intro / Verse / Chorus / Verse / Chorus / Bridge / Outro",
    "Verse / Verse / Chorus / Verse / Chorus / Bridge / Final Chorus / Outro",
    "Verse / Pre-Chorus / Chorus / Post-Chorus / Verse / Pre-Chorus / Chorus / Bridge / Final Chorus",
]

STYLES = [
    ("藤井風スタイル", "方言やくだけた言葉と深いテーマが混在、予想外の言葉選び"),
    ("米津玄師スタイル", "文学的で独特の世界観、比喩が鮮烈"),
    ("あいみょんスタイル", "等身大の女性視点、口語的でリアル"),
    ("Official髭男dismスタイル", "感情の起伏が大きく、言葉数が多めで情報密度高め"),
    ("YOASOBIスタイル", "物語性が強く、映像が浮かぶ歌詞"),
    ("King Gnuスタイル", "詩的かつ哲学的、高低差のあるアレンジに映える"),
    ("Aimyonスタイル（あいみょん）", "素朴で心に刺さる直接的な言葉"),
    ("sumika スタイル", "明るくポップ、メロディと一体化した語感"),
    ("緑黄色社会スタイル", "キャッチーで共感性高く、前向きなメッセージ"),
    ("宇多田ヒカルスタイル", "英単語の混入、内省的で普遍的なテーマ"),
]

KEYWORDS_POOL = {
    "自然": ["桜", "夕焼け", "朝露", "木漏れ日", "波", "風", "雨上がり", "積乱雲", "月明かり", "霧"],
    "感情": ["ときめき", "揺らぎ", "焦がれる", "纏う", "溶ける", "震える", "宿る", "滲む"],
    "日常": ["コーヒー", "イヤホン", "スクロール", "通知", "画面", "改札", "ホーム", "時刻表"],
    "抽象": ["軌跡", "余白", "境界線", "温度", "輪郭", "残像", "余韻", "断片"],
    "行為": ["送信", "つながる", "手放す", "ふと立ち止まる", "歌う", "走り出す", "探す"],
}

SUNO_STYLE_MAP = {
    "温かく希望に満ちた": "warm J-pop, acoustic guitar, uplifting, bright synth",
    "切なくも前向きな": "bittersweet J-pop, piano, strings, emotional",
    "爽やかで解放的な": "bright pop, upbeat, refreshing, summer breeze",
    "静かで内省的な": "indie folk, intimate, soft guitar, minimal",
    "エネルギッシュで疾走感のある": "energetic J-rock, driving drums, powerful chorus",
    "懐かしくノスタルジックな": "nostalgic J-pop, warm, retro synth, mellow",
    "明るくポップな": "cheerful J-pop, catchy, kawaii, danceable",
    "幻想的で透明感のある": "dreamy J-pop, ethereal, sparkling synth, cinematic",
    "力強く心に刺さる": "anthemic pop, powerful, stadium-ready, emotional build",
    "しっとりと感動的な": "ballad, soulful, piano-led, moving, cinematic",
}


def pick_random_params():
    theme_name, theme_desc = random.choice(THEMES)
    mood_name, mood_en = random.choice(MOODS)
    perspective = random.choice(PERSPECTIVES)
    setting = random.choice(SETTINGS)
    structure = random.choice(STRUCTURES)
    style_name, style_desc = random.choice(STYLES)

    # キーワードをカテゴリから3〜4個ランダムに選ぶ
    keywords = []
    categories = random.sample(list(KEYWORDS_POOL.keys()), k=random.randint(2, 3))
    for cat in categories:
        keywords.append(random.choice(KEYWORDS_POOL[cat]))

    bpm = random.choice([110, 118, 122, 125, 128, 132, 135, 140])
    suno_base = SUNO_STYLE_MAP.get(mood_name, "J-pop, emotional")

    return {
        "theme_name": theme_name,
        "theme_desc": theme_desc,
        "mood_name": mood_name,
        "mood_en": mood_en,
        "perspective": perspective,
        "setting": setting,
        "structure": structure,
        "style_name": style_name,
        "style_desc": style_desc,
        "keywords": keywords,
        "bpm": bpm,
        "suno_style": f"{suno_base}, {bpm} BPM, singer-songwriter",
    }


def generate_lyrics(params: dict, user_keywords: list[str] = None, keyword_strength: str = "自然に溶け込ませる") -> str:
    client = anthropic.Anthropic()

    system_prompt = """あなたは日本のトップシンガーソングライターです。
歌詞を書く際のルール：
- 説明的・直訳的な表現を避け、映像が浮かぶ具体的なシーンで感情を描く
- 「楽しい」「悲しい」などの感情語を直接使わず、行動・情景・感覚で表現する
- 各セクションで異なる角度から同じテーマに迫り、単調な繰り返しを避ける
- 日本語の語感・リズム・母音を意識したライン構成にする
- Bridgeは必ずコーラスと異なる構造・テーマの深化を持たせる
- 出力は歌詞本文のみ（説明文・コメント不要）"""

    # ユーザー指定キーワードの指示文を組み立て
    user_kw_instruction = ""
    if user_keywords:
        kw_str = " / ".join(user_keywords)
        if keyword_strength == "必ず直接使う":
            user_kw_instruction = f"\n【必須キーワード（言葉そのものを歌詞中に直接使うこと）】{kw_str}"
        else:
            user_kw_instruction = f"\n【必須キーワード（イメージ・情景として必ず歌詞に反映すること）】{kw_str}"

    user_prompt = f"""以下のパラメータで、シンガーソングライタースタイルの日本語歌詞を書いてください。

【テーマ】{params["theme_name"]}：{params["theme_desc"]}
【ムード】{params["mood_name"]}
【視点】{params["perspective"]}
【舞台・情景】{params["setting"]}
【作曲スタイル参考】{params["style_name"]}（{params["style_desc"]}）
【参考キーワード（自然に使う）】{" / ".join(params["keywords"])}{user_kw_instruction}
【構成】{params["structure"]}

各セクションに [Verse 1] [Chorus] などのラベルを付けて出力してください。
歌詞は4〜6行/セクションを目安に、ChorusはVerse より印象的なラインで締めてください。"""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        messages=[{"role": "user", "content": user_prompt}],
        system=system_prompt,
    )

    return message.content[0].text


def build_title_and_suno(params: dict, lyrics: str) -> tuple[str, str]:
    """歌詞からタイトル候補を抽出"""
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=100,
        messages=[{
            "role": "user",
            "content": f"以下の歌詞に合う短いタイトル（2〜6文字の日本語）を1つだけ答えてください。説明不要。\n\n{lyrics[:300]}"
        }]
    )
    title = msg.content[0].text.strip().strip("「」『』")
    return title, params["suno_style"]


def save_lyrics(title: str, params: dict, lyrics: str, suno_style: str) -> Path:
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_title = re.sub(r'[\\/:*?"<>|]', '_', title)
    filename = f"歌詞_{safe_title}_{now}.txt"
    save_dir = Path.home() / "Desktop"
    filepath = save_dir / filename

    content = f"""━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
【楽曲情報】
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
タイトル：{title}
テーマ：{params["theme_name"]}
ムード：{params["mood_name"]}
参考スタイル：{params["style_name"]}
BPM：{params["bpm"]}

【SUNOスタイルプロンプト】
{suno_style}

【使用キーワード】
{" / ".join(params["keywords"])}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
【歌詞】
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{lyrics}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
作成日：{datetime.now().strftime("%Y年%m月%d日 %H:%M")}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
    filepath.write_text(content, encoding="utf-8")
    return filepath


# ─────────────────────────────────────────────
# Streamlit UI
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="SUNO歌詞ジェネレーター",
    page_icon="🎵",
    layout="centered",
)

st.title("🎵 SUNO 歌詞ジェネレーター")
st.caption("シンガーソングライタースタイル｜毎回ユニークな歌詞を生成")

# ── サイドバー：設定 ──────────────────────────
with st.sidebar:
    st.header("設定")

    # APIキー設定
    env_key = os.environ.get("ANTHROPIC_API_KEY", "")
    saved_key = ""
    env_file = Path(__file__).parent / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.startswith("ANTHROPIC_API_KEY="):
                saved_key = line.split("=", 1)[1].strip()

    default_key = env_key or saved_key or ""
    api_key_input = st.text_input(
        "Anthropic APIキー",
        value=default_key,
        type="password",
        placeholder="sk-ant-...",
        help="https://console.anthropic.com でAPIキーを取得できます",
    )
    if api_key_input and api_key_input != saved_key:
        if st.button("APIキーを保存", use_container_width=True):
            env_file.write_text(f"ANTHROPIC_API_KEY={api_key_input}\n", encoding="utf-8")
            os.environ["ANTHROPIC_API_KEY"] = api_key_input
            st.success("保存しました")
    if api_key_input:
        os.environ["ANTHROPIC_API_KEY"] = api_key_input

    st.divider()

    manual_theme = st.selectbox(
        "テーマ（空欄でランダム）",
        ["ランダム"] + [t[0] for t in THEMES],
    )
    manual_mood = st.selectbox(
        "ムード（空欄でランダム）",
        ["ランダム"] + [m[0] for m in MOODS],
    )
    manual_style = st.selectbox(
        "作曲スタイル（空欄でランダム）",
        ["ランダム"] + [s[0] for s in STYLES],
    )
    st.divider()
    st.markdown("**キーワード指定**")
    user_keywords_input = st.text_input(
        "使いたいキーワード",
        placeholder="例：夕焼け、手紙、走る",
        help="カンマ・読点・スペースで区切って複数入力できます。歌詞に必ず盛り込まれます。",
    )
    keyword_strength = st.radio(
        "キーワードの扱い",
        ["自然に溶け込ませる", "必ず直接使う"],
        horizontal=True,
        help="「自然に溶け込ませる」はイメージとして反映、「必ず直接使う」は言葉そのものを歌詞に入れます。",
    )
    st.divider()
    st.caption("選択しない項目はランダムで決定されます")

# ── メイン ────────────────────────────────────
col1, col2 = st.columns([3, 1])
with col1:
    generate_btn = st.button("✨ 歌詞を生成する", type="primary", use_container_width=True)
with col2:
    shuffle_btn = st.button("🎲 シャッフル", use_container_width=True)

if "params" not in st.session_state:
    st.session_state.params = None
if "lyrics" not in st.session_state:
    st.session_state.lyrics = None
if "title" not in st.session_state:
    st.session_state.title = None
if "suno_style" not in st.session_state:
    st.session_state.suno_style = None

if shuffle_btn:
    st.session_state.params = pick_random_params()
    st.rerun()

if generate_btn:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        st.error("サイドバーにAnthropicのAPIキーを入力してください。\nhttps://console.anthropic.com でAPIキーを取得できます。")
        st.stop()

    params = pick_random_params()

    # 手動設定を上書き
    if manual_theme != "ランダム":
        for t in THEMES:
            if t[0] == manual_theme:
                params["theme_name"], params["theme_desc"] = t
    if manual_mood != "ランダム":
        for m in MOODS:
            if m[0] == manual_mood:
                params["mood_name"], params["mood_en"] = m
                params["suno_style"] = f"{SUNO_STYLE_MAP.get(m[0], 'J-pop')}, {params['bpm']} BPM, singer-songwriter"
    if manual_style != "ランダム":
        for s in STYLES:
            if s[0] == manual_style:
                params["style_name"], params["style_desc"] = s

    st.session_state.params = params

    # ユーザーキーワードをパース（カンマ・読点・スペース区切り）
    user_kw_list = []
    if user_keywords_input.strip():
        import re as _re
        user_kw_list = [k.strip() for k in _re.split(r"[,、\s]+", user_keywords_input.strip()) if k.strip()]
    st.session_state.user_keywords = user_kw_list

    with st.spinner("歌詞を生成中..."):
        lyrics = generate_lyrics(params, user_keywords=user_kw_list, keyword_strength=keyword_strength)
        title, suno_style = build_title_and_suno(params, lyrics)
        st.session_state.lyrics = lyrics
        st.session_state.title = title
        st.session_state.suno_style = suno_style

# ── 結果表示 ──────────────────────────────────
if st.session_state.lyrics:
    params = st.session_state.params

    st.divider()

    # 楽曲情報
    info_col1, info_col2 = st.columns(2)
    with info_col1:
        st.markdown(f"### 🎶 {st.session_state.title}")
        st.markdown(f"**テーマ:** {params['theme_name']}")
        st.markdown(f"**ムード:** {params['mood_name']}")
        st.markdown(f"**スタイル:** {params['style_name']}")
    with info_col2:
        st.markdown(f"**BPM:** {params['bpm']}")
        st.markdown(f"**視点:** {params['perspective'][:15]}...")
        st.markdown(f"**舞台:** {params['setting']}")

    # SUNOプロンプト
    with st.expander("🎛️ SUNO スタイルプロンプト（コピーして使用）"):
        st.code(st.session_state.suno_style, language=None)

    # キーワード
    kw_tags = "  ".join([f"`{k}`" for k in params["keywords"]])
    st.markdown(f"**ランダムキーワード:** {kw_tags}")
    user_kw = st.session_state.get("user_keywords", [])
    if user_kw:
        user_kw_tags = "  ".join([f"**`{k}`**" for k in user_kw])
        st.markdown(f"**指定キーワード:** {user_kw_tags}")

    st.divider()

    # 歌詞表示
    st.markdown("### 歌詞")
    lyrics_display = st.session_state.lyrics
    for line in lyrics_display.split("\n"):
        if line.startswith("[") and line.endswith("]"):
            st.markdown(f"**{line}**")
        else:
            st.markdown(line if line else "&nbsp;", unsafe_allow_html=True)

    st.divider()

    # 保存ボタン
    if st.button("💾 デスクトップに保存", use_container_width=True):
        filepath = save_lyrics(
            st.session_state.title,
            params,
            st.session_state.lyrics,
            st.session_state.suno_style,
        )
        st.success(f"保存しました: {filepath.name}")

    # テキストエリア（編集・コピー用）
    with st.expander("📝 歌詞を編集・コピー"):
        edited = st.text_area(
            "編集可能",
            value=st.session_state.lyrics,
            height=400,
            key="edit_area",
        )
        if st.button("編集した内容で保存"):
            st.session_state.lyrics = edited
            filepath = save_lyrics(
                st.session_state.title,
                params,
                edited,
                st.session_state.suno_style,
            )
            st.success(f"保存しました: {filepath.name}")
