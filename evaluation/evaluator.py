from __future__ import annotations

import argparse
import json
import warnings
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

DEFAULT_GOLD_PATH = Path(__file__).resolve().parent / "gold.json"
DEFAULT_REPORT_PATH = Path(__file__).resolve().parent.parent / "report.json"


def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def evaluate(pred: str, gold: str) -> float:
    pred_clean = str(pred or "").strip().lower()
    gold_clean = str(gold or "").strip().lower()
    return similarity(pred_clean, gold_clean)


def load_gold(gold_path: str | Path | None = None) -> dict[str, str]:
    path = Path(gold_path) if gold_path else DEFAULT_GOLD_PATH
    if not path.exists():
        raise FileNotFoundError(f"File gold dataset tidak ditemukan: {path}")

    with path.open("r", encoding="utf-8") as f:
        golds = json.load(f)

    if not isinstance(golds, list):
        raise ValueError("Format gold.json harus berupa JSON array (list of objects).")

    gold_map: dict[str, str] = {}
    for idx, item in enumerate(golds):
        if "query" not in item or "answer" not in item:
            raise ValueError(f"Item ke-{idx} di gold.json tidak memiliki key 'query' atau 'answer'.")
        key = str(item["query"]).strip().lower()
        gold_map[key] = str(item["answer"])

    return gold_map


def save_report(
    results: list[dict[str, Any]],
    output_path: str | Path = DEFAULT_REPORT_PATH,
) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    return path


def evaluate_predictions(
    preds: list[dict[str, Any]],
    gold_path: str | Path | None = None,
    output_path: str | Path | None = DEFAULT_REPORT_PATH,
    round_digits: int = 4,
) -> list[dict[str, Any]]:
    gold_map = load_gold(gold_path)
    results: list[dict[str, Any]] = []

    for p in preds:
        raw_query = str(p.get("query", ""))
        lookup_key = raw_query.strip().lower()

        if lookup_key not in gold_map:
            warnings.warn(
                f"Query tidak ditemukan di gold.json dan dilewati: '{raw_query}'",
                UserWarning,
                stacklevel=2,
            )
            continue

        score = evaluate(p.get("response", ""), gold_map[lookup_key])
        prompt_label = p.get("prompt_type") or p.get("prompt") or "unknown"

        results.append(
            {
                "query": raw_query,
                "score": round(score, round_digits),
                "latency": float(p.get("latency", 0.0)),
                "prompt": str(prompt_label),
            }
        )

    if output_path is not None:
        save_report(results, output_path)

    return results


def _run_cli() -> None:
    parser = argparse.ArgumentParser(description="Evaluation Engine (Anggota 2)")
    parser.add_argument(
        "--preds",
        type=str,
        help="Path ke file JSON berisi prediksi model (opsional).",
    )
    parser.add_argument(
        "--gold",
        type=str,
        default=str(DEFAULT_GOLD_PATH),
        help="Path ke file gold.json.",
    )
    parser.add_argument(
        "--output",
        type=str,
        default=str(DEFAULT_REPORT_PATH),
        help="Path output report.json.",
    )
    args = parser.parse_args()

    if args.preds:
        preds_path = Path(args.preds)
        with preds_path.open("r", encoding="utf-8") as f:
            preds = json.load(f)
        results = evaluate_predictions(preds, gold_path=args.gold, output_path=args.output)
        print(f"[OK] Evaluasi selesai: {len(results)} item disimpan ke {args.output}")
    else:
        gold_map = load_gold(args.gold)
        print(f"[OK] evaluator.py siap! Berhasil memuat {len(gold_map)} gold Q&A dari {args.gold}.")
        print("Gunakan `from evaluation.evaluator import evaluate_predictions` di runner.py,")
        print("atau jalankan: python evaluation/evaluator.py --preds <file_prediksi.json>")


if __name__ == "__main__":
    _run_cli()