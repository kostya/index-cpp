#!/usr/bin/env python3

import json
import os
import re
import subprocess
from pathlib import Path


def main():
    data = json.loads(Path("test.js").read_text(encoding="utf-8"))
    names = [h["name"] for h in data]

    results = []
    total = len(names)

    for index, name in enumerate(names):
        env = os.environ.copy()
        env["CONFIG"] = "run.js"

        proc = subprocess.run(
            ["/usr/bin/time", "-v", "./bin_index", name],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            env=env,
        )
        output = proc.stdout

        ok = ": OK in " in output

        m_time = re.search(r"Summary:\s*([\d.]+)s", output)
        inner_time = float(m_time.group(1)) if m_time else None

        m_rss = re.search(r"Maximum resident set size.*?:\s*(\d+)", output)
        max_rss_mb = (int(m_rss.group(1)) / 1024.0) if m_rss else 0.0

        r = {
            "name": name,
            "ok": ok,
            "time": inner_time,
            "mem_mb": round(max_rss_mb, 2),
        }

        status = "OK" if r["ok"] else "FAIL"
        time_str = f"{r['time']}s" if r["time"] is not None else "N/As"
        print(f"[{index + 1}/{total}] {status}  {r['name']}: time={time_str}, mem={r['mem_mb']} MB", flush=True)

        results.append(r)

    print()
    print("Problems:")
    print("=" * 10)
    for r in results:
        t = r["time"]
        if t is not None:
            if t < 0.93:
                print(f"TOO LOW TIME: {r['name']} {t}")
            if t > 1.15 and "Brainfuck" not in r["name"]:
                print(f"TOO BIG TIME: {r['name']} {t}")
        if r["mem_mb"] > 300:
            print(f"TOO BIG MEM: {r['name']} {r['mem_mb']}")
        if not r["ok"]:
            print(f"ERROR {r['name']}")

    valid_times = [r["time"] for r in results if r["time"] is not None]
    total_time = round(sum(valid_times), 3)
    avg_mem = round(sum(r["mem_mb"] for r in results) / len(results), 3) if results else 0.0

    print()
    print(f"Summary: {total_time}s")
    print(f"Avg memory: {avg_mem} Mb")


if __name__ == "__main__":
    main()
