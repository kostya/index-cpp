#!/usr/bin/env python3

import shutil
import subprocess

TOOLS = {
    "clang++": {"command": ["clang++", "--version"], "url": "https://clang.llvm.org"},
    "g++":     {"command": ["g++", "--version"],     "url": "https://gcc.gnu.org"},
    "urc":   {"command": ["urc", "--version"],   "url": "https://github.com/urustc/urustc"},
    "circle":  {"command": ["circle", "--version"],  "url": "https://github.com/seanbaxter/circle"},
    "ftlc":    {"command": ["ftlc", "--version"],    "url": "https://github.com/rysana-os/ftlc"},
    "cwk":    {"command": ["cwk", "--version"],    "url": "https://github.com/bonninr/clangwerk"},
}


def main():
    for name, info in TOOLS.items():
        command = info["command"]
        url = info["url"]

        if shutil.which(command[0]) is None:
            print(f"* [{name}]({url}): `not found`")
            continue

        try:
            proc = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                errors="replace",
            )
            lines = proc.stdout.splitlines()
            version = lines[0].strip() if lines else ""
            if not version:
                version = "unknown version"

            print(f"* [{name}]({url}): `{version}`")
        except Exception as e:
            print(f"* [{name}]({url}): `error: {e}`")


if __name__ == "__main__":
    main()
