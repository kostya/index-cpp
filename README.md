# C++ Stress Test

A set of 350 tasks/benchmarks assembled into a single C++ file for stress-testing C++ compilers and optimizers. 104 of the tasks are taken from [LangArena](https://github.com/kostya/LangArena), and the other 246 were written with AI assistance (mostly in Core prefix). Each task is a complex, real-world-inspired problem (JSON, Base64, CSV, neural networks, compression, maze A*, graph algorithms, sorting, hashing, interpreters, parallel matmul, and much more) that exercises C++ and the STL thoroughly (excluding I/O). It has no external dependencies beyond the standard library (requires C++17), making compilation and execution simple.

The file (index.cpp) serves three purposes at once:

- **Compiler stress test** - a single ~1.9 MB (66K LOC) translation unit exercises the
  front end, optimizer, and backend.
- **Runtime benchmark** - each task tuned to run for roughly a second, so the total
  runtime is little more than 350 seconds on my hardware. (All parameters have been tuned with `G++ 16.2 -O3`).
- **Correctness verifier** - every task checks its result against a checksum.
  If any fails, the program exits with code 1.

### Build and run:

    g++ -std=c++17 -w -O3 -ffp-contract=off index.cpp -lpthread -o ./index
    ./index

### Run only tests filtered by mask
  
    ./index Json2

### Fast profile, to test only checksums, for CI

    PROFILE=fast ./index

### Middle profile, around 5x faster than default slow

    PROFILE=middle ./index

### Source includes:

* https://github.com/DaveGamble/cJSON
  MIT License (Copyright (c) 2009-2017 Dave Gamble and cJSON contributors)

* https://github.com/kokke/tiny-regex-c
  All material in this repository is in the public domain.

* https://github.com/wareya/Remimu/
  Creative Commons Legal Code

### MIT License

# Experiment: G++ and Clang++ performance over 10 years.

I measured runtime, compilation time, compilation RSS and binary size for `index.cpp` across G++ 7–16 and Clang++ 8–23, using the flags `-O0`, `-O1`, `-O2`, `-O3`, `-Os`, `-Oz`, and `-O3 -march=native`. Runtime was measured in `PROFILE=middle`, because in slow mode it would take so long.

Environment:

- **CPU:** Ryzen 3800X
- **RAM:** 78 GB DDR4-3200
- **OS:** Linux arch 7.2.7
- **Docker:** 29.8.1
- **Date:** 01.01.2026

The benchmarks were executed in Docker, with images pulled from Docker Hub. This can introduce uncertainty into the results, since each image may contain its own version of glibc and other unknown factors. GCC builds used the official GCC images; Clang builds used images from teeks99.

**G++:** 7.5.0, 8.5.0, 9.5.0, 10.5.0, 11.5.0, 12.5.0, 13.5.0, 14.4.0, 15.3.0, 16.2.0.

**Clang++:** 8.0.1, 9.0.0, 10.0.1, 11.1.0, 12.0.1, 13.0.1, 14.0.6, 15.0.7, 16.0.6, 17.0.6, 18.1.8, 19.1.7, 20.1.8, 21.1.8, 22.1.8, 23.1.4.

### Results for `-O1`, `-O2`, `-O3`

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/plot1_runtime.png)

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/plot1_compile.png)

Regarding the slowdown in G++ compile time (in `-O2`/`-O3` mode), it is clearly reproducible with two simple commands (using the official GCC images):

```
docker run --rm -v `pwd`:/src -w /src gcc:7 bash -c 'time g++ -std=c++17 -w -O3 -ffp-contract=off index.cpp -lpthread -o /tmp/index'
```
real  0m7.378s

```
docker run --rm -v `pwd`:/src -w /src gcc:16 bash -c 'time g++ -std=c++17 -w -O3 -ffp-contract=off index.cpp -lpthread -o /tmp/index'
```
real  0m10.184s

This is also correlated with the results for index-c: https://github.com/kostya/index-c#results-for--o1--o2--o3

### Evolution plot for `-O2`

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/plot6.png)

### No optimizations: `-O0`

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/plot2_runtime.png)

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/plot2_compile.png)

### Compile memory, Mb

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/plot7_compile_mem.png)

### Binary size, Kb

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/plot3_binary_size.png)

### Results for `-Os`, `-Oz` vs `-O2`

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/plot4_runtime.png)

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/plot4_compile.png)

### Results for `-O3 -march=native` vs `-O3`

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/plot5_runtime.png)

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/plot5_compile.png)

The tested processor came out in 2019, but the effect of `-march=native` only started to matter in 2022.

* [reproduce script](https://github.com/kostya/index-cpp/blob/master/experiment/run.py)
* [raw data](https://github.com/kostya/index-cpp/blob/master/experiment/merged.js)

# Experiment2: Compare C++ compilers on index.cpp

Environment:

- **CPU:** Ryzen 3800X
- **RAM:** 78 GB DDR4-3200
- **OS:** Linux arch 7.2.7
- **Docker:** 29.8.1
- **Date:** 01.01.2026

* [clang++](https://clang.llvm.org): `clang version 23.1.7`
* [g++](https://gcc.gnu.org): `g++ (GCC) 16.2.1 20260810`
* [urc](https://github.com/urustc/urustc): `urc 0.18.8 (host configuration: /usr/bin/g++)`
* [circle](https://github.com/seanbaxter/circle): `Circle build 248`
* [ftlc](https://github.com/rysana-os/ftlc): `ftlc 0.6.0 (x64-linux)`
* [cwk](https://github.com/bonninr/clangwerk): `cwk 0.1.1 with Clang 23.1.8`

| Compiler | Backend | Flags | Compile (s) | Compile Mem (MB) | Binary Size (KB) | Run (s) | Geomean per test | Correctness |
|----------|---------|-------|-------------|------------------|------------------|---------|------------------|-------------|
| G++ | - | -O0 | 28.46 | 2372.1 | 12905.7 | 2811.6 | ×5.644 | OK |
| G++ | - | -O1 | 38.06 | 2521.9 | 2917.6 | 457.9 | ×1.185 | OK |
| G++ | - | -O2 | 59.49 | 2556.9 | 3048.5 | 390.0 | ×1.060 | OK |
| G++ | - | -O3 | 70.1 | 2545.0 | 3401.8 | 361.7 | ×1.000 | OK |
| CLANG++ | LLVM | -O0 | 11.83 | 1090.0 | 11943.0 | 3191.7 | ×6.192 | OK |
| CLANG++ | LLVM | -O1 | 23.55 | 1113.8 | 2887.5 | 439.7 | ×1.120 | OK |
| CLANG++ | LLVM | -O2 | 29.44 | 1112.5 | 3072.6 | 387.1 | ×1.027 | OK |
| CLANG++ | LLVM | -O3 | 30.86 | 1112.2 | 3240.2 | 382.5 | ×1.012 | OK |
| URC | GM | -O0 | 3.66 | 984.1 | 13368.4 | 2431.1 | ×4.799 | OK |
| URC | GM | -O1 | 5.22 | 962.5 | 3372.3 | 479.7 | ×1.200 | OK |
| URC | GM | -O2 | 5.99 | 960.4 | 3280.2 | 414.5 | ×1.092 | OK |
| URC | GM | -O3 | 7.13 | 960.8 | 3379.8 | 391.3 | ×1.043 | OK |
| CIRCLE | - | -O0 | 4.16 | 1594.9 | 9117.1 | 2809.4 | ×4.684 | OK |
| CIRCLE | - | -O3 | 17.97 | 1626.5 | 3053.7 | 396.2 | ×1.044 | OK |
| FTLC | - | -O0 | 0.5 | 381.1 | 2498.0 | 1465.7 | ×2.911 | OK |
| FTLC | - | -O3 | 0.75 | 460.6 | 2368.2 | 394.1 | ×0.965 | OK |
| CWK | - | -O0 | 12.84 | 22.8 | 11932.7 | 3171.1 | ×6.122 | OK |
| CWK | - | -O1 | 10.87 | 22.9 | 5512.8 | 459.2 | ×1.136 | OK |
| CWK | - | -O2 | 11.21 | 23.3 | 5739.7 | 403.3 | ×1.044 | OK |
| CWK | - | -O3 | 11.33 | 22.5 | 5929.5 | 395.7 | ×1.029 | OK |

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/experiment2_plot1.png)

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/experiment2_butterfly.png)


# Related

* [index-c](https://github.com/kostya/index-c) - A single-file, self-contained stress test for C compilers and optimizers.
* [LangArena](https://github.com/kostya/LangArena) - LangArena: Programming Language Evaluation Suite.
* [My experiments with the FTLC Compiler](https://medium.com/@kostya27/my-experiments-with-the-ftlc-compiler-dd5efeeac19b)
