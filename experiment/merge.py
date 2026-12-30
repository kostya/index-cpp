#!/usr/bin/env python3

import json
import sys
from pathlib import Path


def load_index(path: str) -> dict:
    index = {}
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    for row in data:
        index[(row.get("image"), row.get("flags"))] = row
    return index


def mean(xs: list[float]) -> float | None:
    if not xs:
        return None
    return sum(xs) / float(len(xs))


def half_range(xs: list[float]) -> float | None:
    if len(xs) < 2:
        return None
    return (max(xs) - min(xs)) / 2.0


def pct_of(mean_val: float | None, hr: float | None) -> float | None:
    if mean_val is None or hr is None or mean_val == 0:
        return None
    return round((hr / mean_val) * 100.0, 2)


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 merge.py history1.js history2.js [...] > merged.js", file=sys.stderr)
        sys.exit(1)

    inputs = sys.argv[1:]
    files = [(p, load_index(p)) for p in inputs]

    unique_keys = set()
    for _, idx in files:
        unique_keys.update(idx.keys())

    all_keys = sorted(unique_keys, key=lambda k: (str(k[0] or ""), str(k[1] or "")))

    result = []

    for key in all_keys:
        present = [(name, idx[key]) for name, idx in files if key in idx and idx[key] is not None]
        if not present:
            continue

        rows = [row for _, row in present]

        compile_times = [float(r.get("compile_time") or 0.0) for r in rows]
        compile_mems = [float(r.get("compile_mem_mb") or 0.0) for r in rows]
        bench_times = [float(r.get("bench_time") or 0.0) for r in rows]
        sizes = [int(r.get("binary_size") or 0) for r in rows]
        sizes_strip = [int(r.get("binary_size_stripped") or 0) for r in rows]

        base = rows[0]

        ct_mean = mean(compile_times)
        cm_mean = mean(compile_mems)
        bt_mean = mean(bench_times)
        sz_mean = mean(sizes)
        sz_strip_mean = mean(sizes_strip)

        entry = {
            "version": base.get("version"),
            "image": base.get("image"),
            "release_date": base.get("release_date"),
            "flags": base.get("flags"),

            "compile_time": round(ct_mean, 4) if ct_mean is not None else None,
            "compile_time_avg": round(ct_mean, 4) if ct_mean is not None else None,
            "compile_time_diff_pct": pct_of(ct_mean, half_range(compile_times)),

            "compile_mem_mb": round(cm_mean, 2) if cm_mean is not None else None,
            "compile_mem_mb_diff_pct": pct_of(cm_mean, half_range(compile_mems)),

            "bench_time": round(bt_mean, 4) if bt_mean is not None else None,
            "bench_time_avg": round(bt_mean, 4) if bt_mean is not None else None,
            "bench_time_diff_pct": pct_of(bt_mean, half_range(bench_times)),

            "binary_size": round(sz_mean) if sz_mean is not None else None,
            "binary_size_stripped": round(sz_strip_mean) if sz_strip_mean is not None else None,

            "runs": len(rows),
        }

        version_str = str(entry["version"] or "")
        release_date_str = str(entry["release_date"] or "")
        if version_str.startswith("Clang") and entry["flags"] == "-O1" and release_date_str <= "2021-05-01":
            print(f"SKIP {entry}", file=sys.stderr)
            continue

        result.append(entry)

    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
