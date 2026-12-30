#!/usr/bin/env python3

import json
import os
import random
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

COMPILERS = {
    # 'gcc:7':                  ['2017-05-02'],
    'gcc:8':                  ['2018-05-02'],
    'gcc:9':                  ['2019-05-03'],
    'gcc:10':                 ['2020-05-07'],
    'gcc:11':                 ['2021-04-27'],
    'gcc:12':                 ['2022-05-06'],
    'gcc:13':                 ['2023-04-26'],
    'gcc:14':                 ['2024-05-07'],
    'gcc:15':                 ['2025-04-25'],
    'gcc:16':                 ['2026-04-30'],

    'teeks99/clang-ubuntu:7':   ['2018-09-19'],
    'teeks99/clang-ubuntu:8':   ['2019-03-20'],
    'teeks99/clang-ubuntu:9':   ['2019-09-19'],
    'teeks99/clang-ubuntu:10':  ['2020-03-24'],
    'teeks99/clang-ubuntu:11':  ['2020-10-12'],
    'teeks99/clang-ubuntu:12':  ['2021-04-14'],
    'teeks99/clang-ubuntu:13':  ['2021-10-04'],
    'teeks99/clang-ubuntu:14':  ['2022-03-25'],
    'teeks99/clang-ubuntu:15':  ['2022-09-06'],
    'teeks99/clang-ubuntu:16':  ['2023-03-17'],
    'teeks99/clang-ubuntu:17':  ['2023-09-19'],
    'teeks99/clang-ubuntu:18':  ['2024-03-06'],
    'teeks99/clang-ubuntu:19':  ['2024-09-17'],
    'teeks99/clang-ubuntu:20':  ['2025-03-04'],
    'teeks99/clang-ubuntu:21':  ['2025-08-26'],
    'teeks99/clang-ubuntu:22':  ['2026-02-24'],
    'teeks99/clang-ubuntu:23':  ['2026-08-25'],
}

OPT_FLAGS = ["-O0", "-O1", "-O2", "-O3", "-Os", "-Oz", "-O3 -march=native"]
SRC = 'index.cpp'
NUMBER = 350


def clean_version(raw: str) -> str:
    if not raw:
        return ''

    lines = raw.strip().splitlines()
    s = lines[0].strip() if lines else ''

    m = re.search(r'g\+\+.*?\(\s*GCC\s*\).*?([\d.]+)', s, re.IGNORECASE)
    if m:
        return f"G++ {m.group(1)}"

    m = re.search(r'g\+\+\s+([\d.]+)', s, re.IGNORECASE)
    if m:
        return f"G++ {m.group(1)}"

    m = re.search(r'clang(?:\+\+)?\s+version\s+([\d.]+)', s, re.IGNORECASE)
    if m:
        return f"Clang++ {m.group(1)}"

    return s


def run_one(image: str, flags: str):
    cc = 'g++' if 'gcc' in image else 'clang++'
    cmd = f"""
cd /app
rm -f /tmp/index
echo versionstart
{cc} --version | head -1
echo versionend
echo compilestart
{{ time bash /app/mem.sh {cc} -std=c++17 -ffp-contract=off {flags} {SRC} -lm -lpthread -o /tmp/index ; }} 2>&1
echo compileend
echo rawsize_start
stat -c %s /tmp/index
echo rawsize_end
PROFILE=middle /tmp/index
strip /tmp/index 2>/dev/null || true
echo stripsize_start
stat -c %s /tmp/index
echo stripsize_end
""".strip()

    mount_dir = str(Path.cwd().parent)
    proc = subprocess.run(
        [
            'docker', 'run', '--rm',
            '-v', f"{mount_dir}:/app", '-w', '/app',
            image, 'bash', '-c', cmd
        ],
        capture_output=True,
        text=True,
        errors='replace',
    )

    stdout = proc.stdout
    stderr = proc.stderr

    def safe(s: str) -> str:
        return re.sub(r'[^a-zA-Z0-9._-]', '_', str(s))[:80]

    error_path = f"/tmp/save_{safe(image)}_{safe(flags)}.log"

    def save(msg: str) -> str:
        with open(error_path, "w", encoding="utf-8") as f:
            f.write(f"{msg}\n")
            f.write("=" * 100 + "\n")
            f.write(f"returncode: {proc.returncode}\n")
            f.write("=" * 100 + "\n")
            f.write(f"{stdout}\n")
            f.write("=" * 100 + "\n")
            f.write(f"{stderr}\n")
        return f"{msg} (saved to {error_path})"

    if proc.returncode != 0:
        return save("fail")

    m_ver = re.search(r'versionstart\n(.*?)\nversionend', stdout, re.DOTALL)
    version = m_ver.group(1).strip() if m_ver else ''

    m_block = re.search(r'compilestart\n(.*?)\ncompileend', stdout, re.DOTALL)
    if not m_block:
        return save("compilestart")
    block = m_block.group(1)

    m_time = re.search(r'real\s+(\d+)m([\d.]+)s', block)
    if m_time:
        compile_sec = float(m_time.group(1)) * 60 + float(m_time.group(2))
    else:
        compile_sec = 0.0

    m_mem = re.search(r'mem_usage:\s*([\d.]+)Mb', block)
    mem_mb = float(m_mem.group(1)) if m_mem else None

    m_raw = re.search(r'rawsize_start\n(\d+)\nrawsize_end', stdout, re.DOTALL)
    raw_size = int(m_raw.group(1)) if m_raw else None

    m_strip = re.search(r'stripsize_start\n(\d+)\nstripsize_end', stdout, re.DOTALL)
    strip_size = int(m_strip.group(1)) if m_strip else None

    summary_lines = [line for line in stdout.splitlines() if line.startswith('Summary:')]
    if not summary_lines:
        return save("sumary line")
    summary_line = summary_lines[-1]

    m_sum = re.search(r'Summary:\s*([\d.]+)s,\s*(\d+),\s*(\d+),\s*(\d+)', summary_line)
    if not m_sum:
        return save("parse summary")

    if f"{NUMBER}, {NUMBER}, 0" not in summary_line:
        return save(f"errors {summary_line}")

    return {
        "version": clean_version(version),
        "compile_time": compile_sec,
        "compile_mem_mb": mem_mb,
        "bench_time": float(m_sum.group(1)),
        "binary_size": raw_size,
        "binary_size_stripped": strip_size,
    }


def main():
    array = []
    envs = []

    for image, dates in COMPILERS.items():
        date = dates[0]
        for flags in OPT_FLAGS:
            envs.append((image, date, flags))

    if len(sys.argv) > 1 and sys.argv[1] == "1":
        random.shuffle(envs)

    total = len(envs)
    for index, (image, date, flags) in enumerate(envs):
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S %z").strip()
        print(f"{now_str} [{index + 1} from {total}] {image}: {flags} ... ", end="", flush=True)

        res = run_one(image, flags)
        if isinstance(res, str):
            print(f"[ERROR] ({res})")
            continue

        mem_str = f"{res['compile_mem_mb']:.1f}Mb" if res['compile_mem_mb'] is not None else "None"
        print(
            f"[OK] (version={res['version']}, compile={res['compile_time']:.2f}s, "
            f"compile_mem={mem_str}, "
            f"runtime={res['bench_time']:.2f}s, "
            f"size={res['binary_size']} -> {res['binary_size_stripped']} bytes)"
        )

        res["image"] = image
        res["release_date"] = date
        res["flags"] = flags

        array.append(res)
        with open("./history.js", "w", encoding="utf-8") as f:
            json.dump(array, f, indent=2)
            f.write("\n")

    with open("./history.js", "w", encoding="utf-8") as f:
        json.dump(array, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
