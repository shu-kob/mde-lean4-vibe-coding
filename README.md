# mde-lean4-vibe-coding

[English](#english) | [日本語](#日本語)

---

## English

A minimal, reproducible demonstration of **Formal-Method-Guided Vibe Coding** — combining **Model-Driven Engineering (MDE)**, **Lean 4 formal verification**, and **AI coding agents** in a closed verification loop.

From a single declarative state-machine model (`model/*.json`, Single Source of Truth), the MDE translator (`mde/codegen.py`) automatically generates:
1. **Lean 4 formal verification model & invariant proofs** (`lean/Generated*.lean`)
2. **Executable Python implementation** (`python/generated_*.py`)
3. **Mermaid statechart diagram** (`docs/*.mmd`)

This repository includes two end-to-end case studies:
- **Double-Track Railway Crossing Controller** (`crossing_v1.json` → `crossing_v2.json`)
- **Warehouse Inventory Allocation** (`inventory_v1.json` → `inventory_v2.json`)

### Repository Structure

```text
mde-lean4-vibe-coding/
├── .agents/rules/mde_verification.md  # Closed-loop verification rules for AI agents
├── model/
│   ├── crossing_v1.json               # Crossing V1 (Open-loop): missing multi-train guard (Red)
│   ├── crossing_v2.json               # Crossing V2 (Closed-loop): multi-train guard added (Green)
│   ├── inventory_v1.json              # Inventory V1 (Open-loop): missing cancel guard (Red)
│   └── inventory_v2.json              # Inventory V2 (Closed-loop): allocated >= qty guard (Green)
├── mde/
│   └── codegen.py                     # MDE Model-to-Text translator (DSL → Lean 4 / Python / Mermaid)
├── lean/
│   ├── GeneratedCrossingV1.lean       # Crossing V1 Lean 4 model (Red)
│   ├── GeneratedCrossingV2.lean       # Crossing V2 Lean 4 model (Green / zero sorry/axiom)
│   ├── GeneratedInventoryV1.lean      # Inventory V1 Lean 4 model (Red)
│   └── GeneratedInventoryV2.lean      # Inventory V2 Lean 4 model (Green / zero sorry/axiom)
├── python/
│   ├── generated_crossing.py          # Generated Python railway crossing controller
│   ├── test_crossing.py               # pytest unit & regression tests for crossing
│   ├── generated_inventory.py         # Generated Python inventory allocation controller
│   └── test_inventory.py              # pytest unit & regression tests for inventory
└── docs/
    ├── crossing_v1.mmd                # Crossing V1 Mermaid statechart
    ├── crossing_v2.mmd                # Crossing V2 Mermaid statechart
    ├── inventory_v1.mmd               # Inventory V1 Mermaid statechart
    └── inventory_v2.mmd               # Inventory V2 Mermaid statechart
```

### Quick Start & Reproduction

#### 1. Railway Crossing Controller

**V1 (Open-loop bug — passes unit tests, fails Lean 4 proof):**
```bash
python3 mde/codegen.py model/crossing_v1.json \
  --lean-out lean/GeneratedCrossingV1.lean \
  --py-out python/generated_crossing.py \
  --mermaid-out docs/crossing_v1.mmd

lean lean/GeneratedCrossingV1.lean   # Exit code 1 (detects double-track collision counterexample)
```

**V2 (Closed-loop verified — Lean 4 proof & pytest pass):**
```bash
python3 mde/codegen.py model/crossing_v2.json \
  --lean-out lean/GeneratedCrossingV2.lean \
  --py-out python/generated_crossing.py \
  --mermaid-out docs/crossing_v2.mmd

lean lean/GeneratedCrossingV2.lean   # Exit code 0 (no errors/warnings, zero sorry/axiom)
```

#### 2. Warehouse Inventory Allocation

**V1 (Missing `allocated >= qty` guard on partial-shipment cancellation):**
```bash
python3 mde/codegen.py model/inventory_v1.json \
  --lean-out lean/GeneratedInventoryV1.lean \
  --py-out python/generated_inventory.py \
  --mermaid-out docs/inventory_v1.mmd

lean lean/GeneratedInventoryV1.lean  # Exit code 1 (unsolved goal: ↑qty ≤ s.allocated)
```

**V2 (Closed-loop verified with `allocated >= qty` guard):**
```bash
python3 mde/codegen.py model/inventory_v2.json \
  --lean-out lean/GeneratedInventoryV2.lean \
  --py-out python/generated_inventory.py \
  --mermaid-out docs/inventory_v2.mmd

lean lean/GeneratedInventoryV2.lean  # Exit code 0 (no errors/warnings, zero sorry/axiom)
```

#### 3. Run All Python Tests
```bash
pytest -v                            # All 10 tests pass
```

---

## 日本語

**Formal-Method-Guided Vibe Coding**（MDE × Lean 4 × AI エージェントによる閉ループ検証）を、**複線対応の踏切制御システム（Railway Crossing Controller）** と **物流の在庫引当システム（Inventory Allocation）** で実証するリポジトリです。

単一の宣言的モデル（DSL：`model/*.json`）を Single Source of Truth とし、MDE 変換器（`mde/codegen.py`）から **Lean 4 形式検証コード・Python 実装コード・Mermaid 状態遷移図** の3つを自動生成（M2T 変換）します。

### 再現手順

#### 1. 踏切制御システム（Railway Crossing）

- **V1（Open-loop：テストは通るが Lean 4 で Red）**:
```bash
python3 mde/codegen.py model/crossing_v1.json \
  --lean-out lean/GeneratedCrossingV1.lean \
  --py-out python/generated_crossing.py \
  --mermaid-out docs/crossing_v1.mmd

lean lean/GeneratedCrossingV1.lean   # -> 終了コード 1（複線の衝突反例を検出）
```

- **V2（Closed-loop：Lean 4 完全証明 & pytest パス）**:
```bash
python3 mde/codegen.py model/crossing_v2.json \
  --lean-out lean/GeneratedCrossingV2.lean \
  --py-out python/generated_crossing.py \
  --mermaid-out docs/crossing_v2.mmd

lean lean/GeneratedCrossingV2.lean   # -> 終了コード 0（エラー・警告ゼロ、sorry/axiom ゼロ）
```

#### 2. 物流の在庫引当システム（Inventory Allocation）

- **V1（一部出荷後キャンセルの残枠チェック漏れを Lean 4 で Red 検出）**:
```bash
python3 mde/codegen.py model/inventory_v1.json \
  --lean-out lean/GeneratedInventoryV1.lean \
  --py-out python/generated_inventory.py \
  --mermaid-out docs/inventory_v1.mmd

lean lean/GeneratedInventoryV1.lean  # -> 終了コード 1（`↑qty ≤ s.allocated` の欠落を検出）
```

- **V2（`allocated >= qty` ガード追加 → Lean 4 完全証明）**:
```bash
python3 mde/codegen.py model/inventory_v2.json \
  --lean-out lean/GeneratedInventoryV2.lean \
  --py-out python/generated_inventory.py \
  --mermaid-out docs/inventory_v2.mmd

lean lean/GeneratedInventoryV2.lean  # -> 終了コード 0（エラー・警告ゼロ、sorry/axiom ゼロ）
```

#### 3. 全テスト実行
```bash
pytest -v                            # -> 踏切・在庫引当ともに全件パス
```
