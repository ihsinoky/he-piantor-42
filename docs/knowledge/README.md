# PCB規範エントリ（docs/knowledge）

設計前に注入する一般則と、生成後にレビューで使う検査手順を、1条1ファイルで置く場所。
findings台帳（`docs/findings.md`）が「実測で分かったこと」なのに対し、こちらは
「設計前に渡す規範＋検査方法」。

型は pyl312/pcb-knowledge-agent（MIT）の規範エントリ形式を借り、
`applies_when`（適用条件）と `exceptions`（例外）を追加した。
誤適用が一番の事故になるため、適用条件は必ず書く。

## 条目の形式

YAMLメタデータ（id / scene / tags / priority / source / applies_when / exceptions）と、
規則・正例・反例・検査方法・注入用断片の節構成。

## 使い方

- ワーカーへのブリーフ: 対象シーンの条目から注入用断片だけを抜いて不変条件に並べる
- レビュー: 検査方法を証拠として求める
- 条目の追加: 実際に注入する条目から1条ずつ、適用条件を確認して足す。
  元リポジトリ30条の一括翻訳はしない（PO判断 2026-12-13）

## 現在の条目

- `usb/usb-diff-length-001.md` — USB差分等長（翻訳・適応）
- `analog/analog-sensor-supply-001.md` — アナログセンサ電源（原則を構成向けに書き直し）
- `kicad/kicad-pcbnew-save-001.md` — pcbnew保存時のkicad_pro書き換え（自前実測）

## 出典・ライセンス

翻訳・適応した条目の出典は各ファイルの `source` に記載。
pyl312/pcb-knowledge-agent は MIT ライセンス。
