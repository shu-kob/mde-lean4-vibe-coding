# mde-lean4-vibe-coding

**Formal-Method-Guided Vibe Coding**（MDE × Lean 4 × AI エージェントによる閉ループ検証）を、複線対応の踏切制御システム（Railway Crossing Controller）で実証するリポジトリです。

単一の宣言的モデル（DSL：`model/*.json`）を Single Source of Truth とし、MDE 変換器（`mde/codegen.py`）から **Lean 4 形式検証コード・Python 実装コード・Mermaid 状態遷移図** の3つを自動生成（M2T 変換）します。

## ディレクトリ構成

```text
mde-lean4-vibe-coding/
├── .agents/rules/mde_verification.md  # エージェント向け閉ループ検証ルール
├── model/
│   ├── crossing_v1.json               # V1（Open-loop）：複線チェック漏れ（Red 検出用）
│   └── crossing_v2.json               # V2（Closed-loop）：複線ガード追加（Green 完全証明）
├── mde/
│   └── codegen.py                     # MDE 変換器（DSL → Lean 4 / Python / Mermaid）
├── lean/
│   ├── GeneratedCrossingV1.lean       # V1 自動生成 Lean 4 モデル（Red）
│   └── GeneratedCrossingV2.lean       # V2 自動生成 Lean 4 モデル（Green / sorry・axiom ゼロ）
├── python/
│   ├── generated_crossing.py          # 自動生成 Python 実装
│   └── test_crossing.py               # pytest 単体テスト
└── docs/
    ├── crossing_v1.mmd                # V1 自動生成 Mermaid 状態遷移図
    └── crossing_v2.mmd                # V2 自動生成 Mermaid 状態遷移図
```

## 再現手順

### 1. V1 モデル（Open-loop：テスト100%だが Lean 4 で Red）
```bash
python3 mde/codegen.py model/crossing_v1.json \
  --lean-out lean/GeneratedCrossingV1.lean \
  --py-out python/generated_crossing.py \
  --mermaid-out docs/crossing_v1.mmd

lean lean/GeneratedCrossingV1.lean   # -> 終了コード 1（複線の衝突反例を検出）
```

### 2. V2 モデル（Closed-loop：Lean 4 完全証明 & pytest 100% パス）
```bash
python3 mde/codegen.py model/crossing_v2.json \
  --lean-out lean/GeneratedCrossingV2.lean \
  --py-out python/generated_crossing.py \
  --mermaid-out docs/crossing_v2.mmd

lean lean/GeneratedCrossingV2.lean   # -> 終了コード 0（エラー・警告ゼロ、sorry/axiom ゼロ）
pytest --cov=python                  # -> 全件パス・カバレッジ 100%
```
