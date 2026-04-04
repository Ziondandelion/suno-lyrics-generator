# 🎵 SUNO 歌詞ジェネレーター

シンガーソングライタースタイルの日本語歌詞を、Claude AI で毎回ユニークに生成するアプリです。

---

## 必要なもの

- Python 3.10 以上
- Anthropic API キー（[console.anthropic.com](https://console.anthropic.com) で取得）

---

## インストール

```bash
pip install -r requirements.txt
```

macOS の場合：

```bash
pip3 install -r requirements.txt
```

---

## 起動方法

### Windows

`起動.bat` をダブルクリック

または：

```bat
python -m streamlit run app.py --server.port 8515
```

### macOS

ターミナルで以下を実行：

```bash
chmod +x 起動.sh
./起動.sh
```

または：

```bash
python3 -m streamlit run app.py --server.port 8515
```

ブラウザで `http://localhost:8515` を開いてください。

---

## 初回のみ：API キーの設定

アプリを起動後、左サイドバーの「Anthropic API キー」欄に  
`sk-ant-...` で始まるキーを入力してください。  
一度入力すると次回から自動で読み込まれます。

---

## 主な機能

- テーマ・ムード・スタイルをランダムまたは手動で選択
- キーワード指定（自然に溶け込ませる / 直接使う の2モード）
- SUNO 向けスタイルプロンプトを自動生成
- 歌詞をデスクトップにテキスト保存

---

## 対応OS

| OS | 起動ファイル |
|---|---|
| Windows 10/11 | 起動.bat |
| macOS 12 以降 | 起動.sh |

---

## ⚡ Claude Code でワンクリックセットアップ

Claude Code を使うと、インストールから起動まですべて自動で行えます。  
以下の指示文をそのまま Claude Code のチャットに貼り付けてください。

### Windows の場合

```
以下の手順でSUNO歌詞ジェネレーターをセットアップして起動してください。

1. デスクトップに「suno-lyrics-generator」フォルダがなければ作成
2. 以下のGitHubリポジトリをクローン（またはすでにあればそのまま使用）
   https://github.com/moonlightmilewk1984-star/suno-lyrics-generator.git
   クローン先：デスクトップ
3. 必要なライブラリをインストール
   pip install -r requirements.txt
4. アプリを起動
   streamlit run app.py --server.port 8515
5. ブラウザで http://localhost:8515 が開けば完了
```

### macOS の場合

```
以下の手順でSUNO歌詞ジェネレーターをセットアップして起動してください。
（macOS環境です。python3とpip3コマンドを使用してください）

1. デスクトップに「suno-lyrics-generator」フォルダがなければ作成
2. 以下のGitHubリポジトリをクローン（またはすでにあればそのまま使用）
   https://github.com/moonlightmilewk1984-star/suno-lyrics-generator.git
   クローン先：デスクトップ
3. 必要なライブラリをインストール
   pip3 install -r requirements.txt
4. 起動スクリプトに実行権限を付与
   chmod +x 起動.sh
5. アプリを起動
   python3 -m streamlit run app.py --server.port 8515
6. ブラウザで http://localhost:8515 が開けば完了
```

> **Claude Code の入手先：** [claude.ai/download](https://claude.ai/download)
