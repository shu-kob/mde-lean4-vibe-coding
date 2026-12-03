# MDE × Lean 4 Closed-Loop Verification Rules

Strictly follow these rules whenever modifying or verifying models and code in this repository:

1. **Single Source of Truth (Model-Driven)**
   - Never manually edit generated files (`lean/Generated*.lean` or `python/generated_*.py`).
   - Always make specification changes in `model/*.json` and regenerate artifacts with `mde/codegen.py`.
2. **Formal Verification Integrity (No Shortcuts)**
   - Never introduce `sorry` or `axiom` into any Lean 4 file.
3. **Closed Verification Loop (Definition of Done)**
   - After any model or codegen change, run all three steps and confirm they succeed:
     1. Regenerate Lean 4, Python, and Mermaid artifacts using `python3 mde/codegen.py`.
     2. Verify `lean lean/GeneratedCrossingV2.lean` and `lean lean/GeneratedInventoryV2.lean` exit with code `0` (zero errors/warnings).
     3. Verify `pytest` passes all tests.
