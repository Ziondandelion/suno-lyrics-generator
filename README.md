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
