# Astra 評価治具 2種 · 2026-12-21

案cを実装。KiCad 9.0.9 で両基板の ERC・DRC・回路図照合は全件合格。実物の挿抜・接触、重ねハンダ、通電、発注先の CAM 審査は未実施。発注・push なし。既存の製造ホールドは変更していない。

## 配置と発注

既存の評価案件と並べて hardware/kicad/qualification/matrix-main-link/ に配置した。2案件をつなぐ治具のため、新規 Issue 番号は仮定せず、凍結済み基板のディレクトリと製造データから分離した。各サブディレクトリに回路図、PCB、プロジェクト、ローカルライブラリ、製造 ZIP を収録。各 ZIP は個別デザインとして発注する。

| 基板 | ZIP（上記ディレクトリ基準） | 外形 | 板厚 |
|---|---|---|---|
| Matrix | matrix-adapter/manufacturing/matrix-adapter-gerber.zip | 30 × 36 mm | 1.6 mm |
| Main | main-jint-breakout/manufacturing/main-jint-breakout-gerber.zip | 22 × 29 mm | 1.2 mm |

JLCPCB 裸基板、各5枚、FR-4、2層、外層1 oz、緑レジスト、白シルク、手付け。色は issue-133-wing-cost-check/price-evidence.json の既存指定に合わせた。対象2基板固有の色指定は見つからなかった。板厚は計画 §5.2 の治具別指定を採用した。Matrix 親基板自体は 1.2 mm。Main は重ね部の平坦性のため ENIG 推奨。端面メッキなし。露出ランドの切削端到達を維持するよう製造先に伝え、CAM で後退させないこと。価格は未見積。計画の概算は送料・税別約 $5.61。

## 実装と実寸

- 上面に DC3-14P 相当の垂直シュラウド付き IDC、2.54 mm、穴径1 mm。キーはシルクの切欠きに合わせる。両端 FC-14P、14芯 1.27 mm、15 cm ストレート、赤線1番。ケーブルは設計外。外形は約27 mm長のヘッダ、ジャンパ操作、警告表示の余白を確保するため概算より拡大。
- Matrix の JX は下面に1×7オス2列、列間15.24 mm。上面視左上が1番。XIAOを抜き、親基板座標で左上 (44.38,116.38) に置くと全14穴が一致。IDC 外形の北端は Y=141.73 で南辺 Y=140 より外側。センサ域外。TP_EN 群の上を覆うため必要なら事前に測定線を付ける。実ソケット高さ、端子断面、周辺部品との隙間は要確認。
- 選択ヘッダは上から B/A/C、各2×3。各バンクで同じ配線の上下2行のどちらか一方に横向きキャップを1個だけ装着。中央 EN と右 IN で MUX_EN0、中央と左 0 で GND。両方同時に挿すと GPIO を短絡する。RA/RB/RC は各100 kΩ 0603。JX.5/6/12/14 は NC。アナログ3線は F.Cu、両面 GND ゾーン、B.Cu の一部に制御線。アナログ並走区間の F.Cu ガードを x=5.15/6.6/8.2/9.65、y=12/17/19 mm で確認。
- Main は左辺 JINT_L の実データで1番が南側。§6.3 の「西辺」図示のままでは本体側に張り出すため、治具の東辺に F.Cu の OVERLAP14M を配置し、本体の西へ逃がした。Main B.Cu と対向し、1番同士・14番同士で4 mm重ねる。0.8 × 4.6 mm、ピッチ1.27 mm。パッド中心は各基板端から2.3 mm、重ね時の長手方向の差は0.6 mm。挿抜時は治具を支持する。
- 唯一の特殊ルールは Main 治具の JINT_L に限定した edge_clearance 最小 −0.001 mm。標準0.3 mmおよび0 mm設定で端到達14件を再現。KiCad の境界一致判定対策で、実銅箔は端まで、突出ゼロ。その他は端0.3 mm、線幅・間隔各0.20 mm以上。個別違反の除外なし。

## 証跡

.integ-runtime/ の adpack.log、各基板名の .erc / .drc / .xml / .png、adverify.log 参照。初期未配線時は Main 8件、Matrix 23件の未接続を検出した。最終は両方 ERC エラー・警告 0、DRC 違反・未接続・回路図不一致 0（--all-track-errors --schematic-parity）。XML 出力時に数字で終わらない参照名の annotation 警告あり。計画の識別子を保持し、全ノードを照合した。ERC/DRC の警告ではない。

verify.py は親基板 SHA と実パッド、§4.3 の独立期待値、再出力 XML、PCB、ZIP 内 F.Cu Gerber X2 の全パッド名・座標・ネット、Excellon 全穴座標を照合。Main 28パッド/14穴、Matrix 56パッド/50穴一致。各 ZIP は銅2面、マスク2面、表シルク、外形、ドリルの7ファイル。初回梱包時のドリル拡張子不一致を修正し再生成済み。

| IDC = JINT_L | Matrix |
|---|---|
| 1,3,5,7,11,13 | GND → JX.13 |
| 2,4,6 | MUX_OUT_C/B/A → JX.3/2/1 |
| 8 | MUX_EN0 → JP_ENA/B/C → JX.10/11/4 |
| 9,10,12 | MUX_A2/A1/A0 → JX.9/8/7 |
| 14 | HALL_3V3 → JP_PWR.1、開放、.2 → JOUT.1 (+)、JOUT.2 は GND |

負試験は両基板の XML 読込結果の 2↔6、1↔14 交換を全て拒否。別コピーで Matrix の MUX_OUT_A 5区間を除去すると JX.1–JIDC.6 未接続1件のみ検出（adnegative/open.drc）。親基板は作業前後で SHA-256 一致、両案件への変更なし。

- wmatrix 5baf83c84f938b4acd787bd2694bd3b6434984dcc2c31410396b3081a113d6e7
- wmain 121e8be60888eab2aba351f8e96e87a41bb48371d70efe8b2d68bef09879c53c

## 通電前

両基板無通電で導通、隣接短絡なし、極性を確認。通常は JP_PWR 開放、JOUT 未接続、Matrix 自前給電。Main TP3 と Matrix TP_RAIL_N 間の絶縁（計画値 >1 MΩ）を確認し、Main → Matrix 順に投入、停止は逆順。

モード2のみ、無通電で Matrix USB/NiMH を外し R_SHUNT を先に除去。LDO 隔離を確認して JOUT + から R_SHUNT.2 または TP_RAIL_N へ1本接続し JP_PWR を閉じる。JOUT + は親基板上 (69.92,136.88)。R_SHUNT.2 まで直線約52 mm、TP_RAIL_N まで約77 mm なので計画の4 cmでは届かない。高さ・取り回し分を加え現物合わせ。復帰時は先にキャップと給電線を外す。逆流、接触抵抗、実負荷時の電圧降下、ノイズは実測前。

復旧用 adapters-{input,placement,routed,packaged,final}.bundle は各々 3ecfc9f7d を前提とする差分。最終版は adapters-final.bundle の refs/heads/adapters-final。通常作業ブランチ、既存のランタイム差分は維持した。
