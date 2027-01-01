import math
import os
import re
import subprocess
import time
from datetime import datetime
from pathlib import Path

SOURCE = "../index.cpp"
LIBS = ["-lm", "-lpthread"]
RUN_DIR = Path("storage") / datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
RUN_DIR.mkdir(parents=True, exist_ok=True)


def default_build_cmd(cmd, flags, src, libs, out):
    return [*cmd, *flags, "-std=c++17", "-w", "-ffp-contract=off", src, *libs, "-o", out]


MATRIX = [
    {
        "name": "g++",
        "command": ["g++"],
        "flags": ["-O0", "-O1", "-O2", "-O3"],
    },
    {
        "name": "clang++",
        "command": ["clang++"],
        "flags": ["-O0", "-O1", "-O2", "-O3"],
        "backend": "LLVM",
    },
    {
        "name": "urc",
        "command": ["urc"],
        "flags": ["-O0", "-O1", "-O2", "-O3"],
        "backend": "GM",
    },
    {
        "name": "circle",
        "command": ["circle"],
        "flags": ["-O0", "-O3"],
    },
    {
        "name": "ftlc",
        "command": ["ftlc"],
        "flags": ["-O0", "-O3"],
    },
    {
        "name": "cwk",
        "command": ["cwk"],
        "flags": ["-O0", "-O1", "-O2", "-O3"],
        "build_cmd": lambda cmd, flags, src, libs, out: [
            *cmd, "-o", out, "--", "-std=c++17", "-w", "-ffp-contract=off", src, *libs, *flags
        ],
    },
]

TESTS_NUMBER = 350


def run_with_mem(cmd):
    start = time.monotonic()
    if os.path.isfile("/usr/bin/time") and os.access("/usr/bin/time", os.X_OK):
        wrapped = ["/usr/bin/time", "-f", "__MAX_RSS__:%M", *cmd]
        proc = subprocess.run(wrapped, capture_output=True, text=True)
        elapsed = time.monotonic() - start

        max_rss_kb = None
        cleaned_lines = []
        for line in proc.stderr.splitlines(keepends=True):
            m = re.match(r"^__MAX_RSS__:(\d+)", line)
            if m:
                max_rss_kb = int(m.group(1))
            else:
                cleaned_lines.append(line)

        return elapsed, proc.stdout, "".join(cleaned_lines), proc.returncode, max_rss_kb
    else:
        proc = subprocess.run(cmd, capture_output=True, text=True)
        elapsed = time.monotonic() - start
        return elapsed, proc.stdout, proc.stderr, proc.returncode, None


def parse_summary(output):
    m = re.search(r"Summary:\s*([\d.]+)s", output)
    return float(m.group(1)) if m else None


def parse_errors(output):
    m = re.search(r"Summary:.*?,\s*\d+,\s*\d+,\s*(\d+)", output)
    return int(m.group(1)) if m else None


def parse_tests(output):
    re_test = re.compile(
        r"^\[(\d+)/(\d+)/(\d+)\]\s+(.+?):\s+(OK|ERR(?:\[[^\]]*\])?)\s+in\s+([\d.]+)s\s*$"
    )
    ok_tests = {}
    failed_names = []

    for line in output.splitlines():
        m = re_test.match(line)
        if not m:
            continue
        test_name = m.group(4).strip()
        status_token = m.group(5)
        sec = float(m.group(6))

        if status_token == "OK":
            ok_tests[test_name] = sec
        else:
            failed_names.append(test_name)

    return ok_tests, failed_names


def geomean_ratio(times, best_times):
    ratios = [
        times[name] / best_times[name]
        for name in times
        if name in best_times and best_times[name] > 0 and times[name] > 0
    ]
    if not ratios:
        return None
    return math.exp(sum(math.log(r) for r in ratios) / len(ratios))


def run_and_check(binary):
    if not (os.path.isfile(binary) and os.access(binary, os.X_OK)):
        return None, False, "", {}, []

    tmp_log = f"{binary}.tmp.log"
    start = time.monotonic()
    with open(tmp_log, "w", encoding="utf-8") as f:
        proc = subprocess.run([binary], stdout=f, stderr=subprocess.STDOUT)
    elapsed = time.monotonic() - start

    output = Path(tmp_log).read_text(encoding="utf-8", errors="replace")
    Path(tmp_log).unlink(missing_ok=True)

    ok = proc.returncode == 0 and f"{TESTS_NUMBER}, {TESTS_NUMBER}, 0" in output
    runtime = parse_summary(output)
    ok_tests, failed_names = parse_tests(output)

    return (runtime if runtime is not None else elapsed), ok, output, ok_tests, failed_names


def save_output(name, flags, content):
    safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", name)
    safe_flags = (
        "default"
        if not flags
        else re.sub(r"[^a-zA-Z0-9_-]", "", "_".join(flags))
    )
    filename = f"{safe_name}_{safe_flags}.log"
    (RUN_DIR / filename).write_text(content, encoding="utf-8")


def compile_and_run(name, backend, flags, command, binary, linker_cmd=None, obj_file=None):
    flag_label = "(default)" if not flags else " ".join(flags)
    print(f"{name.upper():<10} {backend:<6} {flag_label:<20} ... ", end="", flush=True)

    Path(binary).unlink(missing_ok=True)
    if obj_file:
        Path(obj_file).unlink(missing_ok=True)

    try:
        t1, stdout, stderr, rc, rss1 = run_with_mem(command)
        compile_time = t1
        compile_rss_kb = rss1

        if rc == 0 and linker_cmd and obj_file and os.path.exists(obj_file):
            t2, l_out, l_err, rc, rss2 = run_with_mem(linker_cmd)
            compile_time += t2
            stdout += l_out
            stderr += l_err
            rss_vals = [r for r in (rss1, rss2) if r is not None]
            compile_rss_kb = max(rss_vals) if rss_vals else None

        compile_mem_mb = round(compile_rss_kb / 1024.0, 1) if compile_rss_kb is not None else None

        if not (rc == 0 and os.path.isfile(binary) and os.access(binary, os.X_OK)):
            mem_info = f" (peak_mem={compile_mem_mb}MB)" if compile_mem_mb is not None else ""
            print(f"COMPILE ERR{mem_info}")

            error = (stderr + stdout).strip()
            if error:
                last_lines = "\n".join(error.splitlines()[-5:])
                print(f"  {last_lines}")
            save_output(name, flags, f"=== COMPILE ERROR ===\n{error}\n")

            return [name, backend, flag_label, compile_time, compile_rss_kb, None, None, "COMPILE ERR", {}, []]

        binary_size_bytes = os.path.getsize(binary)
        binary_size_kb = round(binary_size_bytes / 1024.0, 1)

        runtime, ok, output, ok_tests, failed_names = run_and_check(binary)
        save_output(name, flags, output)

        if ok:
            status_label = "OK"
        else:
            errors = parse_errors(output)
            if errors is None:
                errors = len(failed_names)
            status_label = f"ERR[{errors}/{TESTS_NUMBER}]" if errors > 0 else "ERR"

        mem_info = f" mem={compile_mem_mb}MB" if compile_mem_mb is not None else ""
        rt_str = f"{round(runtime, 4)}s" if runtime is not None else "N/As"
        print(
            f"{status_label} compile={round(compile_time, 4)}s{mem_info} "
            f"size={binary_size_kb}KB run={rt_str} (passed={len(ok_tests)})"
        )

        return [
            name,
            backend,
            flag_label,
            compile_time,
            compile_rss_kb,
            binary_size_bytes,
            runtime,
            status_label,
            ok_tests,
            failed_names,
        ]
    except Exception as e:
        print(f"ERROR: {e}")
        return [name, backend, flag_label, None, None, None, None, "ERROR", {}, []]
    finally:
        Path(binary).unlink(missing_ok=True)
        if obj_file:
            Path(obj_file).unlink(missing_ok=True)


def c_run(name, command_prefix, flags, backend="-", build_cmd=default_build_cmd):
    safe_suffix = f"{name}_{re.sub(r'[^a-zA-Z0-9]', '_', '_'.join(flags))}"
    binary = f"./bin_index_{safe_suffix}"

    command = build_cmd(command_prefix, flags, SOURCE, LIBS, binary)
    return compile_and_run(name, backend, flags, command, binary)


def main():
    print(f"Saving outputs to: {RUN_DIR}\n")
    results = []

    for compiler in MATRIX:
        name = compiler["name"]
        command = compiler["command"]
        flags_list = compiler["flags"]

        for flag in flags_list:
            flags = [] if not flag else [flag]
            results.append(
                c_run(
                    name,
                    command,
                    flags,
                    compiler.get("backend", "-"),
                    compiler.get("build_cmd", default_build_cmd),
                )
            )
        print()

    ok_runs = [r for r in results if r[7] == "OK" and r[6] is not None and r[8]]
    best = min(ok_runs, key=lambda r: r[6]) if ok_runs else None

    if not best:
        valid_runs = [r for r in results if r[6] is not None and r[8]]
        best = max(valid_runs, key=lambda r: (len(r[8]), -r[6])) if valid_runs else None

    best_times = best[8] if best else {}

    print("| Compiler | Backend | Flags | Compile (s) | Compile Mem (MB) | Binary Size (KB) | Run (s) | Geomean per test | Correctness |")
    print("|----------|---------|-------|-------------|------------------|------------------|---------|------------------|-------------|")

    for name, backend, flags, compile_time, compile_rss_kb, binary_size_bytes, runtime, status, ok_tests, _failed in results:
        ct = str(round(compile_time, 2)) if compile_time is not None else ""
        cm = f"{compile_rss_kb / 1024.0:.1f}" if compile_rss_kb is not None else ""
        bs = f"{binary_size_bytes / 1024.0:.1f}" if binary_size_bytes is not None else ""
        rt = str(round(runtime, 1)) if runtime is not None else ""

        has_valid_tests = bool(ok_tests) and bool(best_times)
        geo = geomean_ratio(ok_tests, best_times) if has_valid_tests else None
        geo_s = f"×{geo:.3f}" if geo is not None else ""

        print(f"| {name.upper()} | {backend} | {flags} | {ct} | {cm} | {bs} | {rt} | {geo_s} | {status} |")

    any_failures = any(bool(r[9]) for r in results)
    if any_failures:
        print("\n### Failed Tests Breakdown")
        for name, _backend, flags, _ct, _cm, _bs, _rt, status, _ok, failed_names in results:
            if failed_names:
                print(f"- **{name.upper()} {flags}** ({status}): {', '.join(failed_names)}")

    print()
    print(f"Total configurations: {len(results)}")
    print(f"Fully OK: {sum(1 for r in results if r[7] == 'OK')}")
    print(f"With ERR / Compile Fail: {sum(1 for r in results if r[7] != 'OK')}")

    if best:
        print()
        print(f"Baseline (×1.000): {best[0].upper()} {best[1]} {best[2]} (run={round(best[6], 4)}s, passed={len(best[8])}/{TESTS_NUMBER})")


if __name__ == "__main__":
    main()
