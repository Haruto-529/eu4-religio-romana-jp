# Religio Romana (EU4 Mod: 2986242001) 元MOD監査レポート

作成日: Phase 1（auditor）  
対象ワークスペース: `c:\Users\Harut\Documents\projects\eu4mods-japanise\Religio-Romana`  
監査対象: `2986242001/` 配下の全スクリプト・設定ファイル・ローカライゼーションファイル

---

## 1. MOD基本情報（`descriptor.mod` 監査）

| 項目 | 値 |
|---|---|
| MOD名 (`name`) | `Religio Romana` |
| Steam Workshop ID (`remote_file_id`) | `2986242001` |
| MODバージョン (`version`) | `1.35` |
| 対応EU4バージョン (`supported_version`) | `v1.37.*` |
| タグ (`tags`) | `Alternative History`, `Religion` |
| 依存MOD (`dependencies`) | `The Great Exhibition`（※イベント画像用） |

### スクリプト構成サマリ（全25ファイル）

| ディレクトリ | ファイル | 主な内容・ローカライズ関連 |
|---|---|---|
| `common/cb_types/` | `hellenic_cb_types.txt` | 開戦事由 `cb_hellenic_zeal` 定義 |
| `common/cultures/` | `RR_culture.txt` | `byzantine` 文化群の王朝名に `"Justinian"`, `"Augustus"` を追加（バニラ上書き） |
| `common/estates/` | `RR_pontiffs.txt` | `estate_pontiffs` 階級定義（特権11種、議題12種） |
| `common/estates_preload/` | `pontiffs_estate_modifiers.txt` | `pontiffs_loyalty_modifier`, `pontiffs_influence_modifier` 定義 |
| `common/estate_agendas/` | `00_pontiffs_agendas.txt` | 神祇官団の議題12種定義 |
| `common/estate_privileges/` | `RR_privileges.txt` | 神祇官団の特権11種定義 |
| `common/event_modifiers/` | `00_hellenic.txt` | 補正25種＋隠し補正5種定義 |
| `common/great_projects/` | `01_monuments.txt` | バニラ上書き（`royal_palace_caserta` に `NOT = { religion = hellenic_pagan }` を追加） |
| `common/great_projects/` | `RR_Italy.txt` | 大事業8種定義（`pantheon`, `circus_vaticanus`, `colosseum`, `mos_maiorum`, `domus_belisarii`, `armamentarium_florentiae`, `villa_imperatoris`, `roman_palace`） |
| `common/opinion_modifiers/` | `RR_opinion_modifiers.txt` | 関係補正 `sack_stpeters_cathedral`（-200）定義 |
| `common/personal_deities/` | `00_hellenic_deities.txt` | ローマ神6柱（非ビザンツ文化群）＋ギリシャ神6柱（ビザンツ文化群）定義 |
| `common/religions/` | `Hellenic.txt` | `pagan` グループ内に `hellenic_pagan` 定義（`personal_deity = yes`） |
| `common/scripted_effects/` | `0000_pontiffs_triggers.txt` | バニラ階級スクリプト効果の上書き（`estate_pontiffs` 対応追加） |
| `common/scripted_triggers/` | `0000_scripted_triggers_pontiffs.txt` | バニラ階級トリガーの上書き（`estate_pontiffs` 対応追加） |
| `common/static_modifiers/` | `00_static_modifiers_RR.txt` | 空の `pontiffs_power = {}`（教会力テンプレート残骸） |
| `common/triggered_modifiers/` | `hellenic_triggered_modifiers.txt` | 発動型補正 `sister_cities`（ローマ118＆コンスタンティノープル151所有） |
| `decisions/` | `hellenic_decisions.txt` | 国家ディシジョン15種定義 |
| `events/` | `EstatePrivilegesAndAgendasEvents.txt` | 議会招集イベント `.3` に `estate_privileges_and_agendas_events.3.p`（神祇官団案）を追加 |
| `events/` | `estate_pontiffs.txt` | `pontiffs_estate_events` 10イベント定義（※未接続・未翻訳、詳細は3.3節） |
| `events/` | `hellenic_events.txt` | メイン物語イベント23種＋神格祭典・啓示イベント13種（計36イベント） |
| `interface/` | `countryestatesview.gfx`, `hellenic_eventpictures.gfx`, `RR_great_project.gfx`, `zz_hellenic.gfx` | スプライト・アイコン・イベント画像定義（テキストキーなし） |
| `localisation/` | `hellenic_l_english.yml` | 唯一のローカライゼーションファイル（324行・298キー） |

---

## 2. `hellenic_l_english.yml` 構造分析＆並列翻訳4分割設計

### ファイル仕様
- **文字コード**: UTF-8 with BOM (`EF BB BF`)
- **改行コード**: CRLF (`\r\n` が323個、最終行324行目の末尾改行なし)
- **総行数**: 324行（1行目はヘッダ `l_english:`）
- **総キー数**: **298キー**（重複キーなし）
- **バージョン番号 (`:0`)**: 全298キーで省略（`key: "value"` 形式）。日本語化ファイル（`hellenic_l_japanese.yml`）ではEU4標準の `key:0 "value"` または元ファイル踏襲の `key: "value"` のどちらかに統一すること（`l_japanese:` ヘッダ＋UTF-8 BOM必須）。
- **英語総文字数（値のみ合計）**: 50,021文字

### セクション別内訳

| # | セクション見出し（原文） | 行範囲 | キー数 | 英語文字数 |
|---|---|---:|---:|---:|
| 1 | `## Dieties ##` | L2–L15 | 12 | 552 |
| 2 | `## Great Projects ##` | L16–L27 | 10 | 189 |
| 3 | `## Pontiffs Estate ##` | L28–L35 | 6 | 349 |
| 4 | `## Pontiffs Privileges ##` | L36–L59 | 22 | 2,010 |
| 5 | `## Pontiffs Agendas ##` | L60–L85 | 24 | 1,518 |
| 6 | `## Religion ##` | L86–L104 | 17 | 817 |
| 7 | `## Decisions ##` | L105–L136 | 30 | 2,489 |
| 8 | `## Modifiers ##` | L137–L174 | 36 | 1,722 |
| 9 | `## Triggered Modifiers ##` | L175–L177 | 1 | 17 |
| 10 | `## Hellenic Events ##` | L178–L252 | 73 | 22,250 |
| 11 | `## Hellenic Events for Byzantium ##` | L253–L263 | 9 | 12,247 |
| 12 | `## Country Names ##` | L264–L267 | 2 | 24 |
| 13 | `### Diety Events ###` | L268–L324 | 56 | 5,837 |
| **合計** | — | **L2–L324** | **298** | **50,021** |

### 並列翻訳用 4パート分割（Part 1〜Part 4）

イベント単位での分断を避けつつ、内容のまとまりと翻訳負荷（キー数・文字数）のバランスを最適化した4分割は以下の通り。

| パート | 行範囲 | 担当セクション・イベントID | キー数 | 英語文字数 | 主な注意点 |
|---|---|---|---:|---:|---|
| **Part 1** | **L2–L177** | Dieties, Great Projects, Pontiffs Estate/Privileges/Agendas, Religion, Decisions, Modifiers, Triggered Modifiers | 158 | 9,663 | L76キー名タイポあり。UI・システム用語の統一基準点 |
| **Part 2** | **L178–L213** | Hellenic Events 前半（`hellenic_events.14`, `114`–`122`：最高神祇官選出・皇帝崇拝・宗教復興・聖地奪還・永遠の炎・パンテオン・サンピエトロ略奪・ハギアソフィア再奉献・ローマ問題2種） | 35 | 9,172 | 長文イベント多数（`115`, `121`, `122` 等）。`119.d`/`120.d` はPart 4の `.db` と共通文節あり |
| **Part 3** | **L214–L252** | Hellenic Events 後半（`hellenic_events.123`–`128`, `130`–`135`：古典研究〜ローマ奪還・バチカン地下墓地・自省録・神の啓示・イタリア大事業群・教皇宮殿襲撃） | 38 | 13,078 | L215に未エスケープ `"` あり。`128.d`/`131.d` 等はPart 4の `.db` と共通文節あり |
| **Part 4** | **L253–L324** | Hellenic Events for Byzantium（`.db` 9件）, Country Names（`BASIL_RHO` 2件）, Diety Events（`hellenic_events.0`–`13` 祭典＆啓示） | 67 | 18,108 | L255・L261に未エスケープ `"` あり。ビザンツ `.db` 9件は最長クラスの長文群 |
| **合計** | **L2–L324** | 全13セクション | **298** | **50,021** | 重複なし・欠落なし（L1はヘッダ行） |

---

## 3. 元MODのバグ・注意点

### 3.1 キー名タイポ（実害あり）

- **箇所**: `hellenic_l_english.yml` **L76**
  - 原文キー: `etate_pontiffs_reduce_war_exhaustion_desc`（`estate` の `s` が欠落）
  - 参照元スクリプト: `common/estate_agendas/00_pontiffs_agendas.txt` **L927** の `estate_pontiffs_reduce_war_exhaustion`
  - **影響**: ゲームエンジンは `estate_pontiffs_reduce_war_exhaustion_desc` を参照するため、英語版では当該議題の説明文が表示されず生キーが露出する。
  - **日本語化方針**: 日本語ファイル（`hellenic_l_japanese.yml`）では **正しいキー名 `estate_pontiffs_reduce_war_exhaustion_desc`** で定義することで、元MODを改変せずにバグを修正可能（元MOD整合性チェックツールとの比較用にコメントでL76由来である旨を注記するとよい）。

### 3.2 本文中の未エスケープ二重引用符 `"`（全3行・計8箇所）

値文字列の内部にエスケープされていない半角 `"` が直接含まれている行は以下の3行のみ。EU4のパーサ挙動やYAML検証ツールで破損・警告の原因となるため、日本語化時は **必ず全角 `「」` または `『』` に置換し、本文内に半角 `"` を一切残さないこと**。

| 行番号 | キー名 | 個数 | 該当箇所（原文抜粋） |
|---:|---|---:|---|
| **L215** | `hellenic_events.123.d` | 2 | `referred to this renwed interest as a "rebirth" or Renaissance.` |
| **L255** | `hellenic_events.123.db` | 4 | `referred to this renewed interest as a "rebirth" or Renaissance.` / `the phrase "Never Again" is emblazened` |
| **L261** | `hellenic_events.119.db` | 2 | `claimed to crown "Roman Emperors" who were Germans.` |

### 3.3 スクリプト参照キー vs `hellenic_l_english.yml` 照合結果（未定義キー一覧）

全スクリプトから抽出したローカライゼーション参照キーを `hellenic_l_english.yml` と照合した結果、以下の3分類に整理された。

#### A. EU4バニラ由来キー（バニラ側で定義済みのため追加翻訳不要）

| キー名 | 参照元ファイル | 用途 |
|---|---|---|
| `EST_VAL_STATE_RELIGIOUS_MINORITY` | `common/estates/RR_pontiffs.txt` L51 | 階級影響力補正 |
| `EST_VAL_OTHER_ESTATE_IN_POWER` | `common/estates/RR_pontiffs.txt` L58 | 階級影響力補正 |
| `EST_VAL_OTHER_ESTATE_IN_POWER_LOY` | `common/estates/RR_pontiffs.txt` L72 | 階級忠誠度補正 |
| `EST_VAL_AGENDA_DENIED` | `common/estate_agendas/00_pontiffs_agendas.txt`（12箇所） | 議題失敗時忠誠補正 |
| `has_manufactory_trigger_tooltip` | `common/estate_agendas/00_pontiffs_agendas.txt` L288 | 工場建設議題ツールチップ |
| `fire_adm_advisor_tooltip` | `common/estate_agendas/00_pontiffs_agendas.txt` L729 | 顧問解雇議題ツールチップ |
| `estate_nobles_strong_duchies_trigger_tooltip` | `common/estate_privileges/RR_privileges.txt` L174 | 特権条件ツールチップ |
| `has_any_estates_tt` | `common/scripted_triggers/0000_scripted_triggers_pontiffs.txt` L14 | 階級有無トリガー |
| `EST_VAL_TITHES_DEFENDED`, `EST_VAL_TITHES_UNDERMINED`, `EST_VAL_ACCEPTED_HOLY_LAW`, `EST_VAL_REJECTED_HOLY_LAW`, `EST_VAL_LAND_THEFT` | `events/estate_pontiffs.txt` | バニラ聖職者階級イベント由来の補正名 |
| `local_clergy_displeased`, `prospering_production`, `agenda_conversion_zeal`, `national_recovery`, `just_lost_to_rebels`, `religious_court_life` | `00_pontiffs_agendas.txt` / `estate_pontiffs.txt` | バニラ補正名 |

#### B. MOD独自の未定義キー（プレイ中に露出する可能性があるもの）

| キー名 | 参照元 | 状況・推奨対応 |
|---|---|---|
| `estate_pontiffs_reduce_war_exhaustion_desc` | `common/estate_agendas/00_pontiffs_agendas.txt` L927 | **L76タイポ由来**。日本語化時に正しいキー名で補完すべき（最優先） |
| `zeus`, `zeus_desc`, `hera`, `hera_desc`, `ares`, `ares_desc`, `athena`, `athena_desc`, `hermes`, `hermes_desc`, `aphrodite`, `aphrodite_desc`（計12キー） | `common/personal_deities/00_hellenic_deities.txt` L70–134 | `culture_group = byzantine` のヘレニズム国家向けギリシャ神格6柱。`hellenic_l_english.yml` に一切未定義（EU4バニラにも未定義）。ビザンツがローマ文化転換前に改宗した場合やギリシャ文化維持時に生キーが露出する。Phase 2/3での補完要否をプロジェクト方針として判断推奨 |
| `desc_sister_cities` | `common/triggered_modifiers/hellenic_triggered_modifiers.txt` L2 | 発動型補正 `sister_cities` の説明文キー（任意）。L176は名前 `sister_cities` のみ定義 |

#### C. MOD独自の未定義キー（未接続・死蔵スクリプト由来）

1. **`events/estate_pontiffs.txt`（計39キー未定義・実ゲームでは未発火）**:
   - イベントキー31種: `pontiffs_estate_events.102.t/d`, `.1.a/b`（※IDは`.102`なのに選択肢が`.1.a/b`）, `.2.t/d/a`, `.3.t/d/a`, `.4.t/d/d.2/a/b`, `.5.t/d/a`, `.6.t/d/a/b`, `.7.t/d/a`, `.8.t/d/a/b/c`, `.10.t/d/a/b`, `.11.t/d/a`
   - 影響力補正名8種: `EST_VAL_DEMANDED_PONTIFFS_MONEY`, `EST_VAL_DIDNT_DEMAND_PONTIFFS_MONEY`, `EST_VAL_PONTIFFS_ADVANCE`, `EST_VAL_PONTIFFS_ADVANCE_20`, `EST_VAL_PONTIFFS_DECLINE`, `EST_VAL_PONTIFFS_PROPERTIES_DEFENDED`, `EST_VAL_INDEPENDENT_PONTIFFS`, `EST_VAL_MEDDLING_IN_PONTIFFS_MATTERS`
   - **原因**: バニラの `church_estate_events` を置換コピーした未完成ファイル。全イベントが `is_triggered_only = yes` だが、MOD内に `common/on_actions/` も他ファイルからの呼び出しも存在しないため通常プレイでは一切発火しない。翻訳対象外として問題ない。
2. **`common/scripted_triggers/0000_scripted_triggers_pontiffs.txt` L80–83**:
   - `estate_pontiffs_restore_devotion`, `estate_pontiffs_root_out_heresy`, `estate_pontiffs_propagate_religion` を参照しているが、`00_pontiffs_agendas.txt` に未実装（バニラ `church` からのコピー残骸）。

#### 補足: `hellenic_l_english.yml` 側の特殊・未使用キー

- **L22 `province_is_or_accepts_hellenic_pagan_tt`**: `RR_Italy.txt`（L583, 718, 850, 976）の `province_is_or_accepts_religion_group = { religion_group = hellenic_pagan }` がバニラのスクリプトトリガー経由で動的参照するキー。翻訳必須。
- **L88 `hellenic`**: `Hellenic.txt` の宗教IDは `hellenic_pagan`（`pagan` グループ所属）のため実質未使用の予備キー。`hellenic_pagan`（L87）と同一訳で保持。
- **L145 `restored_eternal_flame_tooltip`**: `hellenic_events.117`（L522）の `add_province_modifier` 内で `desc = restored_eternal_flame_tooltip` として明示指定されているため、`desc_restored_eternal_flame` の代わりに正常に使用される。

### 3.4 スクリプト側のその他バグ・ローカライズ外事項（参考情報）

元MODは改変禁止のため修正しないが、ゲームプレイ検証時の混乱を防ぐため記録する。

- **ハードコードされた州名・王朝名（`.yml` からは翻訳不可）**:
  - `events/hellenic_events.txt`: 州118→`"Roma"`, 州104→`"Mediolanum"`, 州116→`"Florentia"`, 州121→`"Neapolis"`, 州202→`"Aouenion"`、王朝→`"Justinian"`, `"Augustus"`。
- **その他元MODスクリプトの不具合**:
  - `decisions/hellenic_decisions.txt` L185–186（`restore_imperial_cult`）: `add_adm_power = 200`, `add_dip_power = 100` がマイナスではなくプラスになっている。
  - `events/EstatePrivilegesAndAgendasEvents.txt` L228–245: `after` ブロックに `clr_country_flag = estate_pontiffs_present_agenda` が抜けており、L956 が `goto = estate_eunuchs`（コピペミス）になっている。
  - `events/hellenic_events.txt` L2119, 2134, 2149, 2164, 2179, 2194（`hellenic_events.13`）: `add_ruler_modifier {` に `=` が欠落。
  - `common/great_projects/RR_Italy.txt`: `colosseum` tier_2 で国補正が `province_modifiers` に誤配置；`circus_vaticanus` tier_3 の `cavalry_power`（0.15）が tier_2（0.2）より低下；`domus_belisarii` 等で `religion_group = hellenic_pagan` 指定。
  - `events/hellenic_events.txt` L1501–2200: 神格祭典イベント群はローマ神6柱（`jupiter` 等）のみ判定し、ビザンツ文化群向けギリシャ神6柱（`zeus` 等）には未対応。

### 3.5 原文英語の主な誤記・タイポ（翻訳者の誤読防止用）

原文には多数の英語スペルミスが存在するため、意図を正確に汲んで自然な日本語に翻訳すること。

| 行 | 原文 | 正しい意図 |
|---:|---|---|
| L8 | `Borned` | Born |
| L10 | `gurdian` | guardian |
| L38, 46, 48, 70, 72 | `signicantly`, `effeciently`, `beliving`, `efficency`, `hinderance` | significantly, efficiently, believing, efficiency, hindrance |
| L58 | `their Eastern counterparts because a naval power` | **became** a naval power（東方の同胞は海軍強国となった） |
| L76 | `counryside` | countryside |
| L107, 141 | `Hellensim` | Hellenism |
| L117, 195, 211 | `extinquished` / `extinquish` | extinguished / extinguish |
| L126, 237 | `Duomo di Mialno` | Duomo di Milano |
| L132 | `Contruct` | Construct |
| L169 | `Soicism` | Stoicism |
| L192, 198 | `decalre`, `conrete`, `Chruch` | declare, concrete, Church |
| L201, 261 | `Vaticum` | Vaticanum（ウァティカヌス競技場の略称） |
| L204, 254 | `mosiacs`, `Conept`, `way of the ancestors'` | mosaics, Concept, 'way of the ancestors' |
| L207 | `Papcy`, `presistent` | Papacy, persistent |
| L211 | `reuinited`, `Secualr Republic`, `the erected` | reunited, Secular Republic, **they** erected |
| L219, 256 | `Philospher`, `Ceasar`, `Brillaint`, `Chrisianity`, `condemed`, `man\`y` | Philosopher, Caesar, Brilliant, Christianity, condemned, many |
| L228 | `Lomards`, `migranats`, `magnifecnt` | Lombards, migrants, magnificent |
| L231, 260 | `Marucs`, `stuggles`, `philosphy`, `revivial` | Marcus, struggles, philosophy, revival |
| L234 | `infrastrcture`, `Gaullic`, `that that` | infrastructure, Gallic, that |
| L238, 262 | `cicus`, `ampitheater`, `dispicable`, `Justinan`, `belives`, `rennovations`, `poltical` | circus, amphitheater, despicable, Justinian, believes, renovations, political |
| L241 | `veterns`, `contruction`, `contructtion` | veterans, construction |
| L244, 247, 251 | `prosperours`, `ancetral`, `approaced`, `to and end` | prosperous, ancestral, approached, to **an** end |
| L255 | `destoryed`, `tragdey`, `initally`, `brusied`, `emblazened` | destroyed, tragedy, initially, bruised, emblazoned |
| L257 | `miminerettes`, `casued` | **minarets**（ミナレット／尖塔）, caused |
| L258 | `steppped`, `flagrent opulance`, `purusing`, `Crusade fo 1204` | stepped, flagrant opulence, perusing, Crusade **of** 1204 |
| L259, 261 | `resurgance`, `adminstrators`, `ouor`, `bascilica`, `hils` | resurgence, administrators, our, basilica, hills |

### 3.6 通常版（`.d`）とビザンツ版（`.db`）の共通文節（パート間整合必須）

以下の4組は、Part 2/3（通常版 `.d`）と Part 4（ビザンツ版 `.db`）でほぼ同一の英文段落を共有している。訳文の雰囲気や用語が乖離しないよう、`glossary.md` に準拠して統一すること。

| イベントID | 通常版（担当） | ビザンツ版（担当） | 共通内容 |
|---|---|---|---|
| `hellenic_events.119` | L201（Part 2） | L261（Part 4） | ウァティカヌスの丘・カリグラ・ネロの競技場・フリュギアヌム（キュベレ神殿）・取り壊しと競技場再建の後半部 |
| `hellenic_events.120` | L204（Part 2） | L254（Part 4） | ハギア・ソフィアの改修・モザイク保存・モス・マイオルム（「祖先の道」）改名説明の後半部 |
| `hellenic_events.128` | L231（Part 3） | L260（Part 4） | マルクス・アウレリウスとストア哲学に関する中盤〜末尾のほぼ全文 |
| `hellenic_events.131` | L238（Part 3） | L262（Part 4） | メディオラヌムの歴史・538年ウライアスによるゴート族の破壊・ベリサリウスの功績に関する前半〜中盤 |

---

## 4. 動的トークン・書式制御文字一覧

`hellenic_l_english.yml` 全体のスキャン結果は以下の通り。

### 4.1 動的トークン（`[...]`）：全9種・計97出現

| トークン | 出現回数 | 日本語化での扱い | 出現行（キー名） |
|---|---:|---|---|
| `[Root.Monarch.GetName]` | 55 | **必須保持**（君主名） | L125, L139, L184, L189(×4), L207, L215, L219(×2), L222, L225(×3), L228, L231(×2), L234(×9), L238(×2), L241, L244, L247, L255(×7), L256(×4), L257(×3), L258(×6), L260, L262(×2) |
| `[Root.GetName]` | 12 | **必須保持**（自国名） | L54(`estate_pontiffs_pacify_desc`), L173(`desc_second_republic`), L185(`.114.t`), L188(`.115.t`), L189(`.115.d`), L204(`.120.d`), L207(`.121.d`), L211(`.122.d`), L222(`.125.d`), L228(`.127.d`), L234(`.130.d`), L259(`.127.db`) |
| `[Root.Monarch.GetHerHis]` | 10 | 自然化可（省略／「自らの」等） | L215(`.123.d`), L219(`.124.d`), L225(`.126.d`), L234(`.130.d` ×3), L247(`.134.d`), L256(`.124.db`), L300(`.8.a`), L315(`.12.a`) |
| `[agenda_province.GetName]` | 6 | **必須保持**（議題対象州名） | L61(`build_temple_in_y`), L63(`build_manufactory_in_y`), L65(`build_university_in_y`), L67(`develop_x`), L68(`develop_x_desc`), L74(`convert_province_x_desc`) |
| `[Root.Monarch.GetTitle]` | 5 | **必須保持**（君主称号） | L133(`construct_palace_desc`), L139(`desc_pontifex_maximus`), L184(`pontifex_maximus_tt`), L207(`.121.d`), L247(`.134.d`) |
| `[Root.Capital.GetCapitalName]` | 4 | **必須保持**（首都名） | L270(`.1.d`), L280(`.3.d`), L303(`.9.d`), L310(`.11.d`) |
| `[Root.Monarch.GetSheHe]` | 4 | 自然化可（省略／「君主は」等） | L219(`.124.d` ×2), L234(`.130.d` ×2) |
| `[Root.Monarch.GetHerselfHimself]` | 3 | 自然化可（省略／「自ら」等） | L215(`.123.d`), L234(`.130.d`), L255(`.123.db`) |
| `[Root.Monarch.GetHerHim]` | 2 | 自然化可（省略／「君主」等） | L231(`.128.d`), L234(`.130.d`) |

> [!NOTE]
> `L234`（`hellenic_events.130.d`）では `[Root.Monarch.GetName]` が9回、`L255`（`123.db`）では7回、`L258`（`126.db`）では6回と非常に高頻度に出現する。必須保持トークンは各イベント内で最低1〜2回以上明確に残しつつ、同一文内で過剰に繰り返されて不自然な場合は、前後文脈を損なわない範囲で1文内の重複のみ整理してよい（ただし君主名を初めて示す箇所および重要段落冒頭の `[Root.Monarch.GetName]` は必ず保持する）。

### 4.2 その他の制御記法

| 記法 | 出現回数 | 備考 |
|---|---:|---|
| `$...$`（変数置換） | **0件** | 未使用 |
| `§`（カラーコード） | **0件** | 未使用 |
| `£`（アイコン記法） | **0件** | 未使用 |
| `\n`（改行コード） | **0件** | **原文には改行が一切ないため、長文イベントでは日本語化時に `\n\n` を追加すること** |

---

## 5. 長文イベント上位一覧＆`\n\n` 改行推奨箇所

原文では1,000〜1,900文字超のイベント本文がすべて単一段落（改行ゼロ）で記述されている。EU4のイベント画面での視認性を確保するため、500文字以上の全25イベントについて文字数順位と推奨段落構成（`\n\n` 挿入ポイント）を以下に示す。

| 順位 | 行 | キー名 | パート | 英語文字数 | 推奨段落数 | `\n\n` 段落分け推奨箇所（話題の切れ目） |
|---:|---:|---|---|---:|---:|---|
| 1 | L258 | `hellenic_events.126.db` | Part 4 | 1,931 | 4段落 | ①バチカン突入と蔵書発見 → ②ローマ・コンクリートの製法発見 → ③ギリシャの火の記録回復と軍事応用 → ④略奪品の発見とコンスタンティノープルへの返還命令 |
| 2 | L255 | `hellenic_events.123.db` | Part 4 | 1,897 | 4段落 | ①ルネサンスへの冷笑と1204年の悲劇への憤怒 → ②紀元前753年以来の正統なローマ継続とロマイオイの誇り → ③守勢を終わらせる布告と「二度と繰り返さない」の決意 → ④コンスタンティノープルの図書館への籠もり |
| 3 | L207 | `hellenic_events.121.d` | Part 2 | 1,878 | 4段落 | ①ヘレニズム復興の成果と「失われた価値」への問い → ②歴代支配者を経ても変わらぬローマ市民の誇りと伝統復興 → ③宮廷・市民の間で高まるローマ文化回帰の要求 → ④重臣からの直訴と静まり返る宮廷での決断 |
| 4 | L234 | `hellenic_events.130.d` | Part 3 | 1,855 | 4段落 | ①ローマ視察中の奇妙な重圧感と頭上のガチョウの群れ → ②紀元前390年ガリア人襲来とユノの聖鳥ガチョウの故事 → ③就寝後の夢に現れたユピテルの降臨と神託 → ④驚愕の目覚めと月を見つめての言葉 |
| 5 | L189 | `hellenic_events.115.d` | Part 2 | 1,602 | 3段落 | ①コンスタンティヌス大帝の改宗とニカイア公会議以降の分裂・没落 → ②君主によるローマ衰退研究と教皇への批判・古道回帰の提唱 → ③国民への熱烈な布告と異文化／同文化の反応予測 |
| 6 | L211 | `hellenic_events.122.d` | Part 2 | 1,505 | 3段落 | ①395年の東西分裂とユスティニアヌス大帝・ベリサリウスの再統一 → ②教皇の侮蔑（「ギリシャ人の帝国」）への反駁と紀元前753年からの正統継承 → ③ヘレニズム改宗とローマ奪還・大事業達成、剣と血による証明 |
| 7 | L225 | `hellenic_events.126.d` | Part 3 | 1,466 | 3段落 | ①ローマ占領後のバチカン地下探索と古文書の山 → ②ローマ・コンクリート製法の発見とカトリック教会への疑問 → ③貴重な文献群と教皇が溜め込んだ金銀財宝の発見 |
| 8 | L257 | `hellenic_events.125.db` | Part 4 | 1,443 | 3段落 | ①真のローマ人によるローマ奪還と荒廃した古都の視察 → ②オスマン進出の悲観論を覆した偉業とユスティニアヌス朝末裔の噂 → ③ユスティニアヌス後継者としての威光とローマ再建の決意 |
| 9 | L256 | `hellenic_events.124.db` | Part 4 | 1,419 | 3段落 | ①古典研究後の帰還とヨーロッパ・教皇・神への失望 → ②マルクス・アウレリウスら偉大な歴代皇帝と、特にユスティニアヌス大帝への傾倒 → ③衰退への慨嘆と故郷ローマ奪還の決意 |
| 10 | L231 | `hellenic_events.128.d` | Part 3 | 1,273 | 3段落 | ①ローマの気運の中で関心を持った哲人皇帝マルクス・アウレリウス → ②バチカン文書から知った『自省録』の自己省察とストア派の歩み → ③模範的皇帝の根源たるストア哲学への傾倒 |
| 11 | L259 | `hellenic_events.127.db` | Part 4 | 1,245 | 3段落 | ①帝国各地からの職人集結と蛮族の手から取り戻したローマの再生 → ②帰還する人々・ローマ人としての自覚と宮廷でのラテン語復興 → ③十字軍とオスマンを生き抜いた真のローマ帝国の復活宣言 |
| 12 | L260 | `hellenic_events.128.db` | Part 4 | 1,211 | 3段落 | ①古代史復興の中で注目された哲人皇帝マルクス・アウレリウス → ②『自省録』に記された日々の苦闘とストア派の漸進的実践 → ③模範的皇帝の基盤たるストア哲学の本格研究 |
| 13 | L238 | `hellenic_events.131.d` | Part 3 | 1,199 | 3段落 | ①古代都市メディオラヌムの繁栄と538年ゴート族ウライアスによる惨劇 → ②東ローマの政争に阻まれた忠臣ベリサリウスの無念と顕彰 → ③ミラノ大聖堂の皇帝宮殿への改装計画と市民への約束 |
| 14 | L262 | `hellenic_events.131.db` | Part 4 | 1,176 | 3段落 | ①古代メディオラヌムと538年ゴート族による破壊の悲劇 → ②ナルセスとの対立で援軍を得られなかったベリサリウスの顕彰 → ③帝国によるミラノ皇帝宮殿再建の決定と市民への説得 |
| 15 | L219 | `hellenic_events.124.d` | Part 3 | 1,163 | 3段落 | ①古典研究から得た歴代ローマの巨人たちへの感銘 → ②帝国崩壊の要因とコンスタンティヌス大帝のキリスト教採用という転換点 → ③原因はともあれ研究に生涯を捧げる君主の決意 |
| 16 | L247 | `hellenic_events.134.d` | Part 3 | 1,157 | 3段落 | ①ルネサンスから数十年、奇跡的なローマ帝国・ヘレニズム復興の振り返り → ②宮廷を訪れた一市民による前代未聞の大宮殿建設計画の提案 → ③浴場・水道橋・神殿・金と大理石の壮麗な計画と新帝国の威容 |
| 17 | L228 | `hellenic_events.127.d` | Part 3 | 1,088 | 3段落 | ①職人たちの集結と教皇・ランゴバルド人らが残した荒廃の修復 → ②欧州各地からの帰還者と自ら「ローマ人」を名乗りラテン語を話す市民 → ③市内に翻る古代ローマの軍旗と教会の無能への疑問 |
| 18 | L254 | `hellenic_events.120.db` | Part 4 | 1,057 | 3段落 | ①ユスティニアヌス大帝のハギア・ソフィアとヘレニズム再奉献の機運 → ②トラヤヌスのパンテオンを凌ぐ世界最大の神殿化とモザイク保存 → ③「モス・マイオルム（祖先の道）」への改名とその理念 |
| 19 | L204 | `hellenic_events.120.d` | Part 2 | 871 | 2段落 | ①ハギア・ソフィアの由来と改修・歴代皇帝モザイクの保存 → ②「モス・マイオルム（祖先の道）」への改名とその意義 |
| 20 | L261 | `hellenic_events.119.db` | Part 4 | 868 | 2段落 | ①パンテオン復興とドイツ人を皇帝に戴冠した教皇への怒り → ②ウァティカヌスの丘の歴史（カリグラ・ネロ・キュベレ神殿）と解体・競技場建設 |
| 21 | L241 | `hellenic_events.132.d` | Part 3 | 805 | 2段落 | ①アウグストゥス期の退役兵植民市フロレンティアの歴史 → ②偽りの神の大聖堂解体とカエサルも驚嘆する大兵器廠の建設 |
| 22 | L244 | `hellenic_events.133.d` | Part 3 | 782 | 2段落 | ①ギリシャ人建設とクラウディウス・ティベリウスら皇帝が愛したナポリの歴史 → ②ヘレニズム復興に伴う皇帝の別荘建設命令 |
| 23 | L222 | `hellenic_events.125.d` | Part 3 | 684 | 2段落 | ①戦火が収まったローマ視察と荒廃した古都の姿 → ②栄光を取り戻す再建の決意と先人からの学び |
| 24 | L201 | `hellenic_events.119.d` | Part 2 | 661 | 2段落 | ①パンテオン再奉献とウァティカヌスの丘の来歴（カリグラ・ネロ・キュベレ神殿） → ②大聖堂の解体・財宝売却と新たな競技場の建設 |
| 25 | L198 | `hellenic_events.118.d` | Part 2 | 504 | 2段落 | ①トラヤヌス建造のパンテオンとキリスト教会化の悲劇 → ②大ヘレニズム復興による再奉献と二度と異教徒に渡さぬ誓い |

※500文字未満のイベント（祭典イベント群 L270〜L317、114.d〜117.d、123.d、135.d 等）は1段落のままでも読みやすいが、350〜499文字のイベント（L192 `116.d` 412文字、L280 `3.d` 420文字、L295 `7.d` 456文字、L303 `9.d` 449文字、L310 `11.d` 442文字等）は任意で2段落にしてもよい。
