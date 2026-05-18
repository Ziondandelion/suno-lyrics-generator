# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

**Install dependencies:**
```bash
pip install -r requirements.txt
```

**Run the app:**
```bash
python -m streamlit run app.py --server.port 8515
```

The app is then accessible at `http://localhost:8515`.

**Environment:** Set `ANTHROPIC_API_KEY` in a `.env` file in the project root, or enter it via the sidebar UI at runtime (it will be saved to `.env` automatically).

## Architecture

The entire application is a single-file Streamlit app (`app.py`) with no tests and no build step.

**Two-stage Claude API flow:**
1. `generate_lyrics(params, user_keywords, keyword_strength)` — calls `claude-sonnet-4-6` with a structured Japanese singer-songwriter prompt to produce the full lyric text (up to 1500 tokens).
2. `build_title_and_suno(params, lyrics)` — calls `claude-haiku-4-5-20251001` to extract a 2–6 character Japanese title from the first 300 characters of the generated lyrics.

**Randomization pool (`pick_random_params`):** Each generation draws from five constant lists (`THEMES`, `MOODS`, `PERSPECTIVES`, `SETTINGS`, `STRUCTURES`) and two constant lists with parallel English/Japanese values (`STYLES`, `SUNO_STYLE_MAP`). The sidebar lets users pin any of theme/mood/style while leaving the rest random; pinned values overwrite the random selection before the API call.

**SUNO style prompt construction:** `SUNO_STYLE_MAP` maps each Japanese mood name to an English music-production descriptor string. The final `suno_style` field appends BPM (randomly chosen from a fixed list) and `"singer-songwriter"`.

**Keyword injection:** Optional user keywords are split on commas/Japanese commas/whitespace, then passed separately from the random pool keywords. The `keyword_strength` radio determines whether the Claude prompt asks for literal word inclusion or thematic reflection.

**Output:** `save_lyrics()` writes a structured `.txt` file to the user's Desktop (`~/Desktop/歌詞_<title>_<timestamp>.txt`). The UI also offers an editable text area for in-browser copy/edit and a second save button for the edited version.

**Session state keys used:** `params`, `lyrics`, `title`, `suno_style`, `user_keywords`.
