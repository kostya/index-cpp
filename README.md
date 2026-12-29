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

Environment:

- **CPU:** Ryzen 3800X
- **RAM:** 78 GB DDR4-3200
- **OS:** Linux arch 7.2.7
- **Docker:** 29.8.1
- **Date:** 29.12.2026

* [clang++](https://clang.llvm.org): `clang version 23.1.7`
* [g++](https://gcc.gnu.org): `g++ (GCC) 16.2.1 20260810`
* [cppgm](https://github.com/vishvananda/cppgm): `cppgm 0.13.12 (host configuration: g++)`
* [circle](https://github.com/seanbaxter/circle): `Circle build 248`
* [ftlc](https://github.com/rysana-os/ftlc): `ftlc 0.5.3 (x64-linux)`

| Compiler | Backend | Flags | Compile (s) | Compile Mem (MB) | Run (s) | Geomean per test | Mean per test | Correctness | 
|----------|---------|-------|-------------|------------------|---------|------------------|---------------|-------------| 
| g++ | - | -O0 | 31.5835 | 2356.3 | 3349.6149 | ×5.548 | ×7.732 | OK | 
| g++ | - | -O1 | 41.8703 | 2508.4 | 466.358 | ×1.179 | ×1.259 | OK | 
| g++ | - | -O2 | 64.1774 | 2546.9 | 399.0755 | ×1.056 | ×1.076 | OK | 
| g++ | - | -O3 | 75.3284 | 2534.9 | 372.0447 | ×1.000 | ×1.000 | OK | 
| clang++ | LLVM | -O0 | 12.0168 | 1089.6 | 3191.0836 | ×6.074 | ×8.593 | OK | 
| clang++ | LLVM | -O1 | 23.9268 | 1110.3 | 449.0855 | ×1.114 | ×1.209 | OK | 
| clang++ | LLVM | -O2 | 29.7314 | 1111.9 | 397.4719 | ×1.025 | ×1.068 | OK | 
| clang++ | LLVM | -O3 | 31.1976 | 1111.3 | 390.3365 | ×1.007 | ×1.050 | OK | 
| cppgm | GM | -O0 | 3.9814 | 937.8 | 2405.6425 | ×4.663 | ×6.470 | OK | 
| cppgm | GM | -O1 | 6.0941 | 950.3 | 500.5449 | ×1.207 | ×1.350 | OK | 
| cppgm | GM | -O2 | 7.3045 | 949.8 | 448.2263 | ×1.120 | ×1.209 | OK | 
| cppgm | GM | -O3 | 7.9768 | 949.9 | 436.8439 | ×1.084 | ×1.177 | OK | 
| circle | - | -O0 | 4.9734 | 1533.9 | 2405.4806 | ×4.615 | ×6.468 | OK | 
| circle | - | -O3 | 19.0832 | 1584.6 | 405.0586 | ×1.039 | ×1.093 | OK | 
| ftlc | - | -O0 | 0.4972 | 326.7 | 1452.0769 | ×2.836 | ×3.957 | ERR[1/350] | 
| ftlc | - | -O3 | 0.737 | 403.7 | 408.7961 | ×0.972 | ×1.099 | ERR[1/350] | 

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/experiment2_plot1.png)


# Related

* [index-c](https://github.com/kostya/index-c) - A single-file, self-contained stress test for C compilers and optimizers.
* [LangArena](https://github.com/kostya/LangArena) - LangArena: Programming Language Evaluation Suite.

