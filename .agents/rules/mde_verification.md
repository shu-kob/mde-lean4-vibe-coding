# MDE × Lean 4 Closed-Loop Verification Rules

このリポジトリでモデルおよびコードを変更・検証する際は、以下のルールを厳守すること。

1. **Single Source of Truth（モデル駆動）**
   - `lean/Generated*.lean` や `python/generated_*.py` を直接手編集しない。
   - 仕様変更は必ず `model/*.json` に対して行い、`mde/codegen.py` で再生成すること。
2. **ズル禁止（Formal Verification Integrity）**
   - Lean 4 ファイルに `sorry` や `axiom` を絶対に含めないこと。
3. **Closed Verification Loop（完了条件）**
   - モデル変更後は必ず以下の3ステップをすべて実行する：
     1. `python3 mde/codegen.py` で Lean 4・Python・Mermaid 図を再生成
     2. `lean lean/GeneratedCrossingV2.lean` および `lean lean/GeneratedInventoryV2.lean` が終了コード 0（エラー・警告なし）で通ること
     3. `pytest` が全件パスすること
