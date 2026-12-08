# Religio Romana 日本語化プロジェクト 統一用語集・翻訳スタイルガイド

対象MOD: `Religio Romana` (EU4 Mod, 2986242001)  
対象ファイル: `2986242001/localisation/hellenic_l_english.yml` → `hellenic_l_japanese.yml`  
目的: Part 1〜Part 4 の4名の翻訳者が並列作業を行っても、用語・人名・地名・文体・書式に一切の揺れが生じないよう基準を固定する。

---

## 1. 文体・書式ルール（全パート厳守）

1. **基本文体（イベント本文）**:
   - 格調高い歴史シミュレーションゲーム調の **常体（「〜である」「〜した」「〜なのだ」）** を用いる。
   - 過度な現代口語・くだけた表現は避ける。ただしユーモアが意図された選択肢（例: L236 `hellenic_events.130.b`「もう寝る前の白ワイン・スプリッツァーはやめておこう！」、L274 `hellenic_events.0.b`「ふん、愚かな平民どもめ。」）は原文の軽妙さを活かす。
2. **君主・臣下のセリフおよび選択肢**:
   - 状況に応じた威厳ある口調（例: 「〜せよ」「〜しよう」「〜である」「〜とならん」）。
   - 1人称が必要な場合は **「余」** または **「我」**（複数は **「我ら」**）を基本とする。独白や自問（例: `123.a`, `130.b`, `13.d`）では自然な範囲で「私」または主語省略も可。
3. **説明文（ツールチップ・特権・議題・ディシジョン・補正）**:
   - 簡潔で明快な **常体**。
   - タイトル（ディシジョン名・特権名・議題名・補正名）は体言止め、または命令形・簡潔な句で統一し、末尾に句点 `。` を付けない。
   - 説明文（`_desc` / `desc_` / `_tt`）の末尾には句点 `。`（または感嘆符 `！`）を付ける。
4. **引用符の厳格ルール**:
   - **本文中に半角の二重引用符 `"` を絶対に使用しないこと**（原文 L215, L255, L261 の未エスケープ `"` を含む）。
   - 会話・強調・引用には全角の **`「」`**、書名（『自省録』等）や二重引用には全角の **`『』`** を使用する。
   - 原文のシングルクォート `'...'`（例: `'Romans'`, `'Holy Wisdom'`, `'Praise Jupiter!'`）もすべて全角 `「」` に統一する。
5. **長文イベントの段落分け（`\n\n`）**:
   - 500文字以上の長文イベント（詳細は [audit_report.md](file:///c:/Users/Harut/Documents/projects/eu4mods-japanise/Religio-Romana/docs/audit_report.md) 第5節参照）は、読みやすさのため話題の切れ目に **`\n\n`** を入れて2〜4段落に分けること。
6. **動的トークン（`[...]`）の扱い**:
   - **必ず保持するトークン（削除・改変厳禁）**:
     - `[Root.GetName]`（自国名）
     - `[Root.Monarch.GetName]`（君主名）
     - `[Root.Monarch.GetTitle]`（君主称号）
     - `[Root.Capital.GetCapitalName]`（首都名）
     - `[agenda_province.GetName]`（議題対象プロヴィンス名）
     - ※`[Root.Monarch.GetTitle] [Root.Monarch.GetName]` の語順は日本語でも `[Root.Monarch.GetTitle][Root.Monarch.GetName]`（または `[Root.Monarch.GetTitle]・[Root.Monarch.GetName]`。EU4 JPMOD慣例に合わせスペースなし **`[Root.Monarch.GetTitle][Root.Monarch.GetName]`** で統一。例：「皇帝ユスティニアヌス」のように自然につながる）。
     - ※1つの長文イベント内で `[Root.Monarch.GetName]` が6〜9回連続出現する箇所（L234, L255, L258等）では、同一文内での過剰な反復に限り主語省略で自然化してよいが、初出および段落冒頭では必ず `[Root.Monarch.GetName]` を保持する。
   - **日本語化で自然化（省略・言い換え）してよい英語代名詞トークン**:
     - `[Root.Monarch.GetHerHis]` → 省略、または「自らの」「その」
     - `[Root.Monarch.GetSheHe]` → 省略、または「君主は」「[Root.Monarch.GetName]は」
     - `[Root.Monarch.GetHerselfHimself]` → 省略、または「自ら」
     - `[Root.Monarch.GetHerHim]` → 省略、または「[Root.Monarch.GetName]」「君主」
7. **YAMLファイル形式（結合時基準）**:
   - 文字コード: **UTF-8 with BOM**、1行目ヘッダ: `l_japanese:`。
   - L76の元MODタイポキー `etate_pontiffs_reduce_war_exhaustion_desc` は、正しいキー名 **`estate_pontiffs_reduce_war_exhaustion_desc`** に修正して出力する（Part 1担当）。

---

## 2. 神々（Deities）

ラテン語読みに基づく一貫した表記を採用する。

| 原語（英語／ラテン語） | 統一日本語訳 | 備考・属性 |
|---|---|---|
| Jupiter | **ユピテル** | 最高神、天空と雷の神 |
| Juno | **ユノ** | 天の女王、結婚と出産の女神 |
| Minerva | **ミネルヴァ** | 知恵・芸術・工芸の処女神 |
| Mars | **マルス** | 戦の神、兵士と農民の守護神 |
| Venus | **ウェヌス** | 愛・美・豊穣・繁栄の女神 |
| Venus Verticordia | **ウェヌス・ウェルティコルディア** | 「心を転じる者」の意（L310） |
| Mercury | **メルクリウス** | 商業・旅人・策略・盗賊の神 |
| Vesta | **ウェスタ** | 竈と聖火の女神 |
| Neptunus | **ネプトゥヌス** | 海の神 |
| Vulcan | **ウルカヌス** | 鍛冶と火の神 |
| Apollo | **アポロ** | 学芸・芸術・太陽の神 |
| Securitas | **セクリタス** | 国家の安全と安定の女神（※L80の `him` は代名詞を省き「セクリタス」と訳す） |
| Cybele | **キュベレ** | `Magna Mater goddess Cybele` → **大母神キュベレ** |
| （参考・未定義）Zeus / Hera / Ares / Athena / Hermes / Aphrodite | **ゼウス / ヘラ / アレス / アテナ / ヘルメス / アフロディテ** | `00_hellenic_deities.txt` にのみ存在するギリシャ神格 |

---

## 3. 宗教・宗派・信仰関連

EU4バニラJPMODの慣例を踏まえ、宗教名そのものは **「ヘレニズム」** に固定する。

| 原語 | 統一日本語訳 | 使い分け・備考 |
|---|---|---|
| Hellenic (`hellenic_pagan`, `hellenic`) | **ヘレニズム** | 宗教名・UI表示・形容詞の基本訳 |
| Hellenic Pagan / Hellenic Paganism | **ヘレニズム多神教** | `province_is_or_accepts_hellenic_pagan_tt`（L22）はUI整合性のため **「ヘレニズム」** とし、イベント本文で "Hellenic Paganism" と明記される箇所は **「ヘレニズム多神教」** を用いる |
| Hellenism | **ヘレニズム** | 宗教体系を指す語 |
| Hellenic faith / Hellenic religion | **ヘレニズム信仰** | 文脈上「信仰」と明示する場合 |
| Great Hellenic Revival | **大ヘレニズム復興** | L198 |
| the Gods | **神々** | 複数神格の総称 |
| the Old Gods | **古き神々** | 伝統的な多神教の神々 |
| the old Pagan Gods | **古き多神教の神々** | L219, L234 |
| pantheon (of Gods) | **パンテオン**（または **万神体系**） | 建物は「パンテオン」、神々の総体は文脈に応じ「パンテオン」または「神々の体系」 |
| Imperial Cult | **皇帝崇拝** | L114, L115, L142, L143, L185, L186 |
| cult / cults | **祭儀** / **信仰集団** | 古代ローマの神格祭祀集団。現代カルトと混同させない |
| Eternal Flame / sacred fire of Vesta | **永遠の炎** / **ウェスタの聖火** | ディシジョン・補正名は「ローマの永遠の炎」、説明文中の `sacred fire of Vesta` は「ウェスタの聖火」 |
| Christendom | **キリスト教世界** | |
| Christianity | **キリスト教** | |
| Catholic / Catholicism | **カトリック** | Catholic Church → **カトリック教会** |
| Papacy | **教皇庁** | 組織・勢力としての教皇庁 |
| Pope | **教皇** | 文脈により「ローマ教皇」も可 |
| Monotheistic | **一神教の** | Monotheistic Beliefs → **一神教信仰**、Monotheistic Ideals → **一神教思想** |
| Heretic / Heretics | **異端** / **異端者** | EU4 JPMOD準拠 |
| Heathen | **異教徒** | EU4 JPMOD準拠 |
| Patron deity / patron god | **守護神** | 個人神格（Personal Deity） |
| Impious | **不敬な** | `Impious Ruler` → **不敬な君主** |

---

## 4. 神官階級・称号・組織

| 原語 | 統一日本語訳 | 備考 |
|---|---|---|
| Collegium Pontificum / College of Pontiffs | **神祇官団** | 階級名 `estate_pontiffs` の統一訳。`estate_pontiffs_desc`（L30）では初出として「神祇官団（コレギウム・ポンティフィクム）」としてよい |
| Pontifex Maximus | **最高神祇官** | |
| Pontiff / Pontiffs / pontifices | **神祇官** | 複数時は「神祇官たち」または「神祇官団」 |
| Rex Sacrorum | **祭祀王** | L30（必要に応じ「祭祀王（レクス・サクロルム）」） |
| Fifteen Flamens | **十五人のフラメン** | L30（補足付きで「十五人の専任神官（フラメン）」推奨） |
| Vestal Virgins / Vestals | **ウェスタの巫女** | |
| Auspex | **鳥占官** | `take the auspices` → **鳥占を行う**、`read the signs` → **兆しを読み解く** |
| Administratum | **行政庁** | L70, L72, L81, L82 |
| Priest / Priests | **神官** | |
| Priestesses | **女神官** | ウェスタの巫女と区別する（L310 ウェヌス祭典） |
| Philosopher King | **哲人皇帝** | マルクス・アウレリウスの異名 |
| First Citizen | **第一市民** | アウグストゥスの称号（プリンケプス） |
| Conqueror | **征服者** | トラヤヌスの異名 |
| Brilliant Tactician | **稀代の戦術家** | ユリウス・カエサルの異名 |

---

## 5. 歴史人物・王朝・国名・民族・地名

### 5.1 歴史人物・王朝

| 原語 | 統一日本語訳 | 備考 |
|---|---|---|
| Constantine the Great | **コンスタンティヌス大帝** | |
| Justinian the Great / Emperor Justinian | **ユスティニアヌス大帝** / **ユスティニアヌス帝** | `Saint Justinian` → **聖ユスティニアヌス** |
| Dynasty of Justinian | **ユスティニアヌス朝** | |
| Emperor Maurice | **マウリキウス帝** | L257 |
| Belisarius | **ベリサリウス** | `General Belisarius` → **ベリサリウス将軍** |
| Narses | **ナルセス** | L262 |
| Marcus Aurelius | **マルクス・アウレリウス** | |
| Trajan | **トラヤヌス** | `Emperor Trajan` → **トラヤヌス帝** |
| Caligula | **カリグラ** | `Emperor Caligula` → **カリグラ帝** |
| Nero | **ネロ** | `Circus of Nero` → **ネロの競技場** |
| Julius Caesar / Caesar | **ユリウス・カエサル** / **カエサル** | |
| Augustus | **アウグストゥス** | `Augustan period` → **アウグストゥス治世期** |
| Claudius | **クラウディウス** | L244 |
| Tiberius | **ティベリウス** | L244 |
| Ovid | **オウィディウス** | L303 |
| Philip IV of France | **フランス王フィリップ4世** | L250 |
| Uraias | **ウライアス** | L238, L262（ゴート族の指揮官） |
| Christ | **キリスト** | |

### 5.2 国名・民族・集団

| 原語 | 統一日本語訳 | 備考 |
|---|---|---|
| Basileia Rhomaion (`BASIL_RHO`) | **バシレイア・ロマイオン** | ビザンツ専用の上書き国名。形成国家 `ROM`（ローマ帝国）と区別するためカタカナ定訳とする |
| Romaioi (`BASIL_RHO_ADJ`) | **ロマイオイ** | 形容詞キー。本文（L255）では「ロマイオイ（ローマ人）」と説明 |
| Roman Empire | **ローマ帝国** | `Eastern Roman Empire` → **東ローマ帝国**、`New Roman Empire` → **新ローマ帝国** |
| Roman Kingdom | **ローマ王国** | L207 |
| Second Roman Republic | **第二ローマ共和国** | L172（補正名・説明文） |
| Empire of the Greeks | **ギリシャ人の帝国** | L211（教皇による蔑称） |
| German Secular Republic | **ドイツの世俗共和国** | L211（神聖ローマ帝国への皮肉） |
| Romans | **ローマ人** | `Roman culture` → **ローマ文化**、`Roman roots` → **ローマのルーツ（系譜）** |
| Ottoman Turk | **オスマン・トルコ** | |
| Lombards | **ランゴバルド人** | |
| Ostrogoths / Goths | **東ゴート族** / **ゴート族** | |
| Gauls / Gallic | **ガリア人** / **ガリアの** | L234 |
| Barbarians | **蛮族** | `Barbaric Europeans` → **野蛮なヨーロッパ人** |
| Crusaders | **十字軍** | `Crusade of 1204` → **1204年の十字軍** |

### 5.3 地名・歴史用語

| 原語 | 統一日本語訳 | 備考 |
|---|---|---|
| Rome / Roma | **ローマ** | `Holy City of Roma` → **聖都ローマ** |
| Constantinople | **コンスタンティノープル** | `City of Cities` → **諸都市の女王**（または **都の中の都**）、`City of the World's Desire` → **世界の望みの都** |
| Mediolanum / Milan (Milano) | **メディオラヌム** / **ミラノ** | 古代都市はメディオラヌム、現在都市はミラノ |
| Florentia / Florence (Firenze) | **フロレンティア** / **フィレンツェ** | 古代都市はフロレンティア、現在都市はフィレンツェ |
| Naples | **ナポリ** | |
| Avignon | **アヴィニョン** | |
| Vaticanus Mons | **ウァティカヌスの丘** | `Vaticum` → **ウァティクム** |
| Vatican | **バチカン** | 教皇庁所在地を指す場合（EU4 JPMOD準拠） |
| Capitoline Hill | **カピトリヌスの丘** | L234 |
| Seven Hills of Rome | **ローマの七丘** | L261 |
| Via Cassia | **カッシア街道** | L241 |
| Provinciae | **属州** | `Pacify the Provinciae` → **属州の鎮撫** |
| First Council of Nicaea | **第1ニカイア公会議** | L189 |
| Renaissance | **ルネサンス** | `"rebirth"` → **「再生」** |
| Stoicism / Stoic | **ストア哲学** / **ストア派** | `Stoic Teachings` → **ストア派の教え** |
| Meditations | **『自省録』**（補正・イベント名は **自省録**） | マルクス・アウレリウスの著作定訳 |
| Greek Fire | **ギリシャの火** | |
| Roman Concrete | **ローマ・コンクリート** | |
| The Sister Cities | **姉妹都市** | L176（ローマとコンスタンティノープルの両都領有補正） |

---

## 6. 大事業・モニュメント・建築物

| キー／原語 | 統一日本語訳 | 備考 |
|---|---|---|
| `pantheon` / Pantheon | **パンテオン** | ローマ（118） |
| `circus_vaticanus` / Circus Vaticanus | **ウァティカヌス競技場** | ローマ（118） |
| `colosseum` / Colosseum | **コロッセオ** | ローマ（118） |
| `mos_maiorum` / Mos Maiorum | **モス・マイオルム** | コンスタンティノープル（151）。本文で「祖先の道」の意味を併記 |
| `domus_belisarii` / Domus Belisarii | **ベリサリウス宮殿** | ミラノ（104） |
| `armamentarium_florentiae` / Armamentarium Florentiae | **フィレンツェ兵器廠** | フィレンツェ（116） |
| `villa_imperatoris` / Villa Imperatoris | **皇帝の別荘** | ナポリ（121） |
| `roman_palace` / Invictus Aquila Palatium | **不敗の鷲宮殿** | ローマ（118） |
| St. Peter's Cathedral / Basilica | **サン・ピエトロ大聖堂** | `sack_stpeters_cathedral` → **サン・ピエトロ大聖堂の略奪** |
| Hagia Sophia | **ハギア・ソフィア** | `Holy Wisdom` → **「聖なる叡智」** |
| Duomo di Milano | **ミラノ大聖堂** | EU4 JPMOD準拠 |
| Palace of the Popes | **教皇宮殿** | アヴィニョン（202）。EU4 JPMOD準拠 |
| Temple of Vesta | **ウェスタ神殿** | |
| Phrygianum | **フリュギアヌム** | 大母神キュベレの神殿（L201, L261） |

---

## 7. 祭典名（Deity Festivals）

タイトルはカタカナ定訳に統一し、本文中で祭典の性質（何の祭か）が自然に伝わる表現を添える。

| 原語 | タイトル統一訳 | 本文での意味・表現方針 |
|---|---|---|
| Epulum Jovis | **エプルム・ヨウィス** | ユピテルに捧げる饗宴の祭典（エプルム・ヨウィス） |
| Matronalia | **マトロナリア** | ユノを祀る既婚婦人の祭典（マトロナリア） |
| Armilustrium | **アルミルストリウム** | 戦役期の終わりにマルスの前で武具を清める祭典（アルミルストリウム） |
| Quinquatria | **クィンクァトリア** | 知恵の処女神ミネルヴァに捧げる五日間の祭典（クィンクァトリア） |
| Mercuralia | **メルクラリア** | 商業の神メルクリウスに捧げる商人の祭典（メルクラリア） |
| Veneralia | **ウェネラリア** | 愛と美の女神ウェヌスに捧げる祭典（ウェネラリア） |

---

## 8. ラテン語フレーズの扱い

方針: **イベント選択肢では「日本語の格調ある意訳＋ラテン語原語併記」で統一し、補正名などスペースが限られるUI項目では日本語訳のみとする**。

| 原語フレーズ | 出現箇所 | 統一日本語訳 |
|---|---|---|
| `Invicta Roma!`（補正名） | L146 (`roman_zeal`) | **不敗のローマ！** |
| `Invicta Roma!`（選択肢） | L196 (`hellenic_events.117.a`) | **不敗のローマよ！（Invicta Roma!）** |
| `Now is the time, Invicta Roma!` | L208 (`121.a`), L212 (`122.a`) | **今こそその時だ、不敗のローマよ！（Invicta Roma!）** |
| `Invictus Iuppiter!` | L198 (`hellenic_events.118.a`) | **不敗のユピテルよ！（Invictus Iuppiter!）** |
| `Deus Sum` | L187 (`hellenic_events.114.a`) | **我こそ神なり（Deus Sum）** |
| `May the Gods be appeased, do ut des` | L205 (`hellenic_events.120.a`) | **神々の御心を鎮めん（do ut des）** ※注: 選択肢幅を抑えるため意訳を簡潔化。「我与う、汝が与えんがために」の意味を踏まえた表現 |

---

## 9. EU4ゲームシステム用語（JPMOD準拠）

| 原語 | 統一日本語訳 | 備考 |
|---|---|---|
| Administrative Advisor | **統治顧問** | |
| Manufactory | **工場** | 建物名 |
| University | **大学** | 建物名 |
| Temple | **寺院** | EU4建物名（議題名・条件）。神話的・歴史的文脈の一般神殿（Temple of Vesta等）は **神殿** と使い分ける |
| Cathedral | **大聖堂** | キリスト教の聖堂・建物名 |
| Stability | **安定度** | |
| War Exhaustion | **厭戦感情** | |
| Overextension | **過剰拡大** | |
| Development | **開発度** | `reach 50 development` → **開発度50到達** |
| Tax Income | **税収** | |
| Prestige | **威信** | |
| Influence（Estate） | **影響力** | `Collegium Pontificum Influence` → **神祇官団の影響力** |
| Equilibrium（Estate） | **忠誠均衡** | `Collegium Pontificum Equilibrium` → **神祇官団の忠誠均衡** |
| Land Ownership | **土地所有率** | `Pontiff Land Ownership` → **神祇官団の土地所有率** |
| Religious Zeal | **宗教的熱狂** | L140 |
| Province | **プロヴィンス** | UI・システム説明文。歴史的ローマ属州を指す場合は **属州** |
| Liege | **宗主国** | L54 |
| Vassal / Subject | **属国** / **従属国** | |
| Court | **宮廷** | |
| Ruler / Monarch | **君主** | |
| Heir / Successor | **後継者** | |
| Proposal（Diet） | **提案** | `The Proposal of the Pontiffs` → **神祇官団の提案** |
| Focus on Religion | **宗教への傾倒** | L148 |
| Divine Inspiration | **神の啓示** | L150, L233（補正名・イベント名統一） |
| Crisis of Faith | **信仰の危機** | L316 |

---

## 10. 並列翻訳者（Part 1〜Part 4）最終チェックリスト

- [ ] 担当行範囲の全キーが欠落・重複なく揃っているか（Part 1はL76を `estate_pontiffs_reduce_war_exhaustion_desc` に修正）。
- [ ] 値の中に半角 `"` が1文字も残っていないか（特に L215, L255, L261）。
- [ ] 必須保持トークン（`[Root.GetName]`, `[Root.Monarch.GetName]`, `[Root.Monarch.GetTitle]`, `[Root.Capital.GetCapitalName]`, `[agenda_province.GetName]`）の綴り・大文字小文字が完全一致しているか。
- [ ] 500文字以上の長文イベントに適切な `\n\n` が入っているか。
- [ ] 神名・人名・地名・大事業名・ラテン語フレーズ・EU4システム用語が本用語集と100%一致しているか。
- [ ] 通常版 `.d`（Part 2/3）とビザンツ版 `.db`（Part 4）の共通文節（`119`, `120`, `128`, `131`）で用語・表現が揃っているか。
