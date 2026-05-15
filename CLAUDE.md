# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 起動・開発コマンド

```powershell
# 依存パッケージのインストール
pip install -r requirements.txt

# アプリの起動
streamlit run app.py
```

アプリは `http://localhost:8501` で起動する。ファイルを保存すると Streamlit が自動で変更を検知してリロードする。

## APIキーの設定

`.env.example` を `.env` にコピーして `GEMINI_API_KEY` を設定するか、サイドバーの入力欄に直接入力する。

```
GEMINI_API_KEY=your_api_key_here
```

## アーキテクチャ

シングルファイル構成（`app.py`）。データベース・バックエンドサーバーなし。

### 画面遷移の仕組み

`st.sidebar` の `st.radio` で選択されたツール名（`active_tool`）を `if / elif` で分岐し、各ツールの UI をメインエリアに描画する。状態はすべて `st.session_state` で管理（APIキー・モデル選択）。

### Gemini API 呼び出し

```
_get_api_key() → generate(prompt, temperature) → genai.GenerativeModel.generate_content()
```

`generate()` はすべてのツールから共通で呼ばれる。`temperature=0.3` は要約・校正など精度優先のツール、`temperature=0.7`（デフォルト）は生成系ツールで使い分けている。

### テーマ・スタイル

- `.streamlit/config.toml` — Streamlit 組み込みテーマ（primaryColor など）
- `app.py` 冒頭の `st.markdown(CSS)` — ボタングラデーション・タイトル色・メトリクスカードなど個別スタイル

## ツール一覧

| ツール名 | `active_tool` 値 | 主な入力 |
|----------|-----------------|---------|
| ブログ記事生成 | `"ブログ記事生成"` | テーマ・文体・文字数 |
| メール返信文 | `"メール返信文"` | 受信メール・返信要点・トーン |
| 文章要約 | `"文章要約"` | 文章・スタイル・分量 |
| 文章改善・校正 | `"文章改善・校正"` | 文章・改善種類・出力形式 |
| SNS投稿文 | `"SNS投稿文"` | テーマ・プラットフォーム・トーン |

## 新ツールの追加手順

1. `TOOLS` リストにタプル `("絵文字", "ツール名")` を追加する
2. `app.py` 末尾に `elif active_tool == "ツール名":` ブロックを追加する
3. `generate(prompt)` を呼び出して結果を `st.markdown()` で表示する
