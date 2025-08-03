# CLAUDE: SVGファイルをPDFにバッチ変換するCLIバッチアプリ

## ?? 概要（Purpose）

このアプリケーションは、特定の命名規則に従ったSVGファイル群を、
"プリント名＋カテゴリ（問題・回答）"ごとにグループ化し、
番号順にPDF化するPythonバッチプログラムです。

## ?? ディレクトリ構成

```
.
├── batch/
│   └── svg_to_pdf.py        # メインスクリプト
├── CLAUDE.md                # このドキュメント
├── claude.yaml              # CLIコマンド定義
├── requirements.txt         # 依存ライブラリ
└── output/                  # 出力PDFディレクトリ
```

## ?? 対象ファイル命名規則

SVGファイル名は以下の形式で命名されていることを前提とします：

```
[プリント名]-[3桁番号]-[問題|回答].svg
例: 2桁と1桁のかけ算-001-問題.svg
```

* `プリント名`: テーマや教材名（例：2桁と1桁のかけ算）
* `番号`: ページ番号（ゼロ埋め推奨）
* `カテゴリ`: 「問題」または「回答」

## ?? 使用方法（How to Use）

### 1. 必要なライブラリのインストール

```bash
pip install -r requirements.txt
```

### 2. 実行

```bash
python batch/svg_to_pdf.py
```

## ?? 設定

スクリプト内で以下の定数を設定可能です：

```python
INPUT_DIR = Path("F:/work/svg")       # SVG入力ディレクトリ
OUTPUT_DIR = Path("F:/work/pdf")      # 出力PDFディレクトリ
```

## ?? PDF出力仕様

* 同一プリント名＆カテゴリ（問題・回答）ごとに1つのPDFを出力
* ページ順は番号（昇順）で並べる
* 出力ファイル名は `[プリント名]-[カテゴリ].pdf`

  * 例: `2桁と1桁のかけ算-問題.pdf`

## ?? CLI定義（claude.yaml）

```yaml
commands:
  - name: svg2pdf
    description: SVGファイルをバッチでPDFに変換する
    entry: batch.svg_to_pdf:main
```

## ?? 開発方針

* `svglib`, `reportlab` を用いてPDF変換を行う
* 拡張性を意識し、他のバッチジョブと同居可能な構成
* ファイル名のパターン解析に正規表現を使用

## ? 環境

* Python 3.10+
* Windows 10+
* `svglib==1.5.1`
* `reportlab==4.0.4`

---

以上の仕様に従って、教育用素材等のSVG資産を効率的にPDF化できます。拡張や運用のご相談があれば、お気軽にお申し付けください。
