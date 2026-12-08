# Religio Romana 日本語化サブMOD (EU4)

Europa Universalis IV（EU4）の人気MOD **「Religio Romana」**（Steam Workshop ID: `2986242001` / 対応バージョン `v1.37.*`）の日本語化サブMODおよびビルドツール群です。

`matanki-saito/EU4dll`（マルチバイト文字パッチ）＋ ベース日本語化MOD（`JPMOD Main 1: Fonts and UI` 等）環境を前提としています。

## 特徴

- **全キー網羅**: 元MOD `hellenic_l_english.yml` の全298キーを日本語化
- **元MOD側の不具合補完（+14キー / 計312キー）**:
  - 神祇官団アジェンダのキー名タイポ補完（`estate_pontiffs_reduce_war_exhaustion_desc`）
  - ビザンツ文化群向けギリシャ神格12キー（`zeus`〜`aphrodite` および各 `_desc`）の補完
  - 発動型補正 `sister_cities` の説明文（`desc_sister_cities`）の補完
  - 本文内未エスケープ半角 `"`（3箇所）の修正および長文イベントの `\n\n` 段落分け
- **`EU4dll` 特殊エスケープ対応**: `tools/eu4_escape.py`（`0x10`–`0x13` 仕様準拠）による自動変換・往復一致検証済み

## 導入手順

### 前提環境
- Europa Universalis IV (`v1.37.*`)
- `matanki-saito/EU4dll`（対応バージョンを `eu4.exe` と同じフォルダへ導入済み）
- ベース日本語化MOD（`JPMOD Main 1: Fonts and UI` などのフォントMOD）
- 元MOD **「Religio Romana」**（Steam Workshop ID: `2986242001`）

### インストール
1. 本リポジトリの `dist/` フォルダから以下の2つを `Documents\Paradox Interactive\Europa Universalis IV\mod\` へコピーします。
   - `dist/religio_romana_jp.mod`
   - `dist/religio_romana_jp/`（フォルダごと）
2. Paradox Launcher を起動し、プレイセットで以下を有効化します。
   1. `Religio Romana`
   2. ベース日本語化MOD（`JPMOD Main 1: Fonts and UI` 等）
   3. `Religio Romana 日本語化`（ロード順で `Religio Romana` より下）

> **補足**: お使いの `EU4dll` が `AUTO_UTF8_CONVERSION` 対応版で生UTF-8ファイルを直接読み込みたい場合は、下記ビルド手順で `--mode utf8` を指定して再ビルドしてください。

## ディレクトリ構成

```text
.
├── docs/
│   ├── glossary.md                        # 統一用語集（神名・称号・歴史人物・祭典・EU4用語）
│   └── audit_report.md                    # 元MOD監査レポート
├── src/
│   └── localisation/
│       ├── parts/                         # パート別翻訳ファイル（4分割）
│       └── hellenic_l_english.yml         # 統合・校正済みの編集用UTF-8ソース
├── tools/
│   ├── eu4_escape.py                      # EU4dll 特殊エスケープ変換・デコードツール
│   ├── validate_loc.py                    # キー網羅・構文・引用符・動的トークン検証
│   ├── build_mod.py                       # src/ → dist/ サブMODビルドスクリプト
│   └── test_tools.py                      # ツール単体テスト
└── dist/
    ├── religio_romana_jp.mod              # Paradox Launcher 認識用 .mod
    └── religio_romana_jp/                 # 導入用サブMOD本体
        ├── descriptor.mod
        └── localisation/
            └── replace/
                └── hellenic_l_english.yml # EU4dll エスケープ済みファイル
```

## 訳文の編集・再ビルド方法（開発者向け）

Python 3（標準ライブラリのみ）で動作します。

```powershell
# 1. src/localisation/hellenic_l_english.yml を編集後、EU4dll 特殊エスケープ版をビルド
python tools/build_mod.py --mode escape

# 生UTF-8版（AUTO_UTF8_CONVERSION 対応環境向け）をビルドする場合
python tools/build_mod.py --mode utf8

# 元MOD（2986242001/ を配置している場合）との突合検証付きでビルド
python tools/build_mod.py --mode escape --validate

# ツール単体テストの実行
python tools/eu4_escape.py test
python tools/test_tools.py
```

## クレジット・注意事項

- 元MOD「Religio Romana」（Workshop ID: `2986242001`）のオリジナルファイルは本リポジトリには含めていません。必ずSteam Workshop等から元MODを別途導入してください。
- EU4のマルチバイト文字表示は `matanki-saito/EU4dll` に依存しています。
