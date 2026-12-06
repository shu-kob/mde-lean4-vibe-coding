#!/usr/bin/env python3
"""Four-layer verification gate for Formal-Method-Guided Vibe Coding (MDE x Lean 4).

Layers:
  1. Schema Gate     : Validate model JSON structure before code generation.
  2. Integrity Gate  : Detect manual drift in generated files and forbidden Lean `sorry`/`axiom`.
  3. Formal Gate     : Run Lean 4 compiler on verified V2 models.
  4. Runtime Gate    : Run pytest suite on generated Python implementations.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from codegen import generate_lean, generate_mermaid, generate_python  # noqa: E402

FORBIDDEN_LEAN_PATTERN = re.compile(r"\b(sorry|axiom)\b")

TARGETS = [
    {
        "model": Path("model/crossing_v2.json"),
        "lean": Path("lean/GeneratedCrossingV2.lean"),
        "py": Path("python/generated_crossing.py"),
        "mermaid": Path("docs/crossing_v2.mmd"),
    },
    {
        "model": Path("model/inventory_v2.json"),
        "lean": Path("lean/GeneratedInventoryV2.lean"),
        "py": Path("python/generated_inventory.py"),
        "mermaid": Path("docs/inventory_v2.mmd"),
    },
]


def validate_model_schema(model_path: Path) -> list[str]:
    """Layer 1: Validate declarative JSON model before codegen."""
    errors: list[str] = []
    try:
        model = json.loads(model_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"{model_path}: invalid JSON ({exc})"]

    for key in ("name", "description", "state", "events", "invariants"):
        if key not in model:
            errors.append(f"{model_path}: missing required top-level key '{key}'")
    if errors:
        return errors

    state_names = {st["name"] for st in model["state"]}
    for ev in model["events"]:
        ev_name = ev.get("name", "<unnamed>")
        updates = ev.get("updates", {})
        missing = state_names - set(updates.keys())
        extra = set(updates.keys()) - state_names
        if missing:
            errors.append(f"{model_path}: event '{ev_name}' missing state updates for {sorted(missing)}")
        if extra:
            errors.append(f"{model_path}: event '{ev_name}' updates unknown state fields {sorted(extra)}")
    return errors


def check_integrity(target: dict[str, Path]) -> list[str]:
    """Layer 2: Detect manual edits (drift) in generated artifacts and forbidden Lean keywords."""
    errors: list[str] = []
    model = json.loads(target["model"].read_text(encoding="utf-8"))

    expected = {
        target["lean"]: generate_lean(model),
        target["py"]: generate_python(model),
        target["mermaid"]: generate_mermaid(model),
    }
    for path, exp_content in expected.items():
        if not path.exists():
            errors.append(f"Missing generated file: {path}")
            continue
        actual = path.read_text(encoding="utf-8")
        if actual != exp_content:
            errors.append(f"Drift detected (manual edit without codegen): {path}")

    if target["lean"].exists():
        lean_text = target["lean"].read_text(encoding="utf-8")
        for idx, line in enumerate(lean_text.splitlines(), start=1):
            stripped = line.lstrip()
            if stripped.startswith("--"):
                continue
            match = FORBIDDEN_LEAN_PATTERN.search(line)
            if match:
                errors.append(
                    f"Forbidden Lean keyword '{match.group(1)}' found in {target['lean']}:{idx}"
                )
    return errors


def check_formal_lean(lean_path: Path) -> list[str]:
    """Layer 3: Run Lean 4 compiler to prove all safety invariants."""
    proc = subprocess.run(["lean", str(lean_path)], capture_output=True, text=True)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        return [f"Lean 4 verification failed for {lean_path}:\n{detail}"]
    return []


def check_runtime_pytest() -> list[str]:
    """Layer 4: Run pytest against generated Python implementations."""
    proc = subprocess.run(["pytest", "-q"], capture_output=True, text=True)
    if proc.returncode != 0:
        detail = (proc.stdout + "\n" + proc.stderr).strip()
        return [f"pytest failed:\n{detail}"]
    return []


def main() -> int:
    parser = argparse.ArgumentParser(description="Run 4-layer verification gates.")
    parser.add_argument(
        "--check-model",
        type=Path,
        default=None,
        help="Optional single model JSON to validate with Layer 1 schema gate only.",
    )
    args = parser.parse_args()

    if args.check_model is not None:
        errs = validate_model_schema(args.check_model)
        if errs:
            print("[FAIL] Layer 1 (Schema Gate):")
            for err in errs:
                print(f"  - {err}")
            return 1
        print(f"[PASS] Layer 1 (Schema Gate): {args.check_model}")
        return 0

    all_errors: list[str] = []

    print("== Layer 1: Schema Gate (model/*.json) ==")
    for target in TARGETS:
        errs = validate_model_schema(target["model"])
        all_errors.extend(errs)
    if all_errors:
        for err in all_errors:
            print(f"  [FAIL] {err}")
        return 1
    print("  [PASS] All model schemas are valid.")

    print("== Layer 2: Integrity Gate (No Drift / No sorry|axiom) ==")
    for target in TARGETS:
        errs = check_integrity(target)
        all_errors.extend(errs)
    if all_errors:
        for err in all_errors:
            print(f"  [FAIL] {err}")
        return 1
    print("  [PASS] Zero drift and zero sorry/axiom detected.")

    print("== Layer 3: Formal Verification Gate (Lean 4) ==")
    for target in TARGETS:
        errs = check_formal_lean(target["lean"])
        all_errors.extend(errs)
    if all_errors:
        for err in all_errors:
            print(f"  [FAIL] {err}")
        return 1
    print("  [PASS] All Lean 4 proofs succeeded with exit code 0.")

    print("== Layer 4: Runtime & Regression Gate (pytest) ==")
    errs = check_runtime_pytest()
    if errs:
        for err in errs:
            print(f"  [FAIL] {err}")
        return 1
    print("  [PASS] All pytest tests passed.")

    print("\nALL 4 GATES PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
