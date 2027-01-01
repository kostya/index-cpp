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

# Experiment: G++ and Clang++ performance over 10 years [results outdated since number of tests increased x7 times, will update it later].

I measured runtime, compilation time, compilation RSS and binary size for `index.cpp` across G++ 7–16 and Clang++ 7–23, using the flags `-O0`, `-O1`, `-O2`, `-O3`, `-Os`, `-Oz`, and `-O3 -march=native`. Experiment date: 2026-10-30.

Environment:

- **CPU:** Ryzen 3800X
- **RAM:** 78 GB DDR4-3200
- **OS:** Linux arch 7.2.7
- **Docker:** 29.8.1

The benchmarks were executed in Docker, with images pulled from Docker Hub. This can introduce uncertainty into the results, since each image may contain its own version of glibc and other unknown factors. GCC builds used the official GCC images; Clang builds used images from teeks99.

**G++:** 7.5.0, 8.5.0, 9.5.0, 10.5.0, 11.5.0, 12.5.0, 13.5.0, 14.4.0, 15.3.0, 16.2.0.

**Clang++:** 7.1.0, 8.0.1, 9.0.0, 10.0.1, 11.1.0, 12.0.1, 13.0.1, 14.0.6, 15.0.7, 16.0.6, 17.0.6, 18.1.8, 19.1.7, 20.1.8, 21.1.8, 22.1.8, 23.1.4.

### Results for `-O1`, `-O2`, `-O3`

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/plot1_runtime.png)

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/plot1_compile.png)

Regarding the slowdown in G++ compile time (in `-O2`/`-O3` mode), it is clearly reproducible with two simple commands (using the official GCC images):

```
docker run --rm -v `pwd`:/src -w /src gcc:7 bash -c 'time g++ -std=c++17 -w -O3 index.cpp -lpthread -o /tmp/index'
```
real  0m7.378s

```
docker run --rm -v `pwd`:/src -w /src gcc:16 bash -c 'time g++ -std=c++17 -w -O3 index.cpp -lpthread -o /tmp/index'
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

* [reproduce script](https://github.com/kostya/index-cpp/blob/master/experiment/run.rb)
* [raw data](https://github.com/kostya/index-cpp/blob/master/experiment/merged.js)

# Experiment2: Compare C++ compilers on index.cpp

[Experiment 2](experiment2/README.md) now runs the GM tests with the `urc` C++ driver from [urustc 0.18.8](https://github.com/urustc/urustc/releases/tag/v0.18.8). The GM results below were measured with cppgm 0.13.12.

Environment:

- **CPU:** Ryzen 3800X
- **RAM:** 78 GB DDR4-3200
- **OS:** Linux arch 7.2.7
- **Docker:** 29.8.1
- **Date:** 30.12.2026

* [clang++](https://clang.llvm.org): `clang version 23.1.7`
* [g++](https://gcc.gnu.org): `g++ (GCC) 16.2.1 20260810`
* [cppgm](https://github.com/vishvananda/cppgm): `cppgm 0.13.12 (host configuration: g++)`
* [circle](https://github.com/seanbaxter/circle): `Circle build 248`
* [ftlc](https://github.com/rysana-os/ftlc): `ftlc 0.5.5 (x64-linux)`

| Compiler | Backend | Flags | Compile (s) | Compile Mem (MB) | Run (s) | Geomean per test | Mean per test | Correctness |
|----------|---------|-------|-------------|------------------|---------|------------------|---------------|-------------|
| g++ | - | -O0 | 28.51 | 2371.8 | 2828.2 | ×5.661 | ×7.819 | OK |
| g++ | - | -O1 | 38.00 | 2521.6 | 455.3 | ×1.183 | ×1.265 | OK |
| g++ | - | -O2 | 59.18 | 2556.5 | 388.5 | ×1.057 | ×1.077 | OK |
| g++ | - | -O3 | 69.96 | 2544.5 | 361.6 | ×1.000 | ×1.000 | OK |
| clang++ | LLVM | -O0 | 11.86 | 1084.2 | 3199.3 | ×6.226 | ×8.814 | OK |
| clang++ | LLVM | -O1 | 23.56 | 1107.5 | 437.1 | ×1.111 | ×1.209 | OK |
| clang++ | LLVM | -O2 | 29.39 | 1106.4 | 386.1 | ×1.024 | ×1.066 | OK |
| clang++ | LLVM | -O3 | 30.92 | 1106.8 | 379.8 | ×1.006 | ×1.049 | OK |
| cppgm | GM | -O0 | 3.67 | 942.7 | 2390.9 | ×4.766 | ×6.590 | OK |
| cppgm | GM | -O1 | 5.80 | 957.5 | 490.0 | ×1.215 | ×1.358 | OK |
| cppgm | GM | -O2 | 6.94 | 956.9 | 438.1 | ×1.123 | ×1.212 | OK |
| cppgm | GM | -O3 | 7.63 | 954.0 | 426.0 | ×1.086 | ×1.178 | OK |
| circle | - | -O0 | 4.28 | 1589.0 | 2368.2 | ×4.699 | ×6.521 | OK |
| circle | - | -O3 | 18.04 | 1627.3 | 396.1 | ×1.044 | ×1.099 | OK |
| ftlc | - | -O0 | 0.43 | 352.7 | 1466.3 | ×2.918 | ×4.090 | ERR[1/350] |
| ftlc | - | -O3 | 0.65 | 445.1 | 394.3 | ×0.965 | ×1.091 | ERR[1/350] |

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/experiment2_plot1.png)

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/experiment2_butterfly.png)


# Related

* [index-c](https://github.com/kostya/index-c) - A single-file, self-contained stress test for C compilers and optimizers.
* [LangArena](https://github.com/kostya/LangArena) - LangArena: Programming Language Evaluation Suite.

