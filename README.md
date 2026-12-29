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

# Experiment: G++ and Clang++ performance over 10 years [results outdated].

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
- **Date:** 27.12.2026

* [clang++](https://clang.llvm.org): `clang version 23.1.7`
* [g++](https://gcc.gnu.org): `g++ (GCC) 16.2.1 20260810`
* [cppgm](https://github.com/vishvananda/cppgm): `cppgm 0.13.12 (host configuration: g++)`
* [circle](https://github.com/seanbaxter/circle): `Circle build 248`
* [ftlc](https://github.com/rysana-os/ftlc): `ftlc 0.4.28 (x64-linux)`

| Compiler | Backend | Flags | Compile (s) | Run (s) | Correctness |
|----------|---------|-------|-------------|---------|---------|
| g++ | - | -O0 | 25.5662 | 2450.4244 | OK |
| g++ | - | -O1 | 34.3081 | 403.6305 |  OK |
| g++ | - | -O2 | 52.4318 | 345.2335 |  OK |
| g++ | - | -O3 | 61.0737 | 320.5898 |  OK |
| clang++ | LLVM | -O0 | 9.8911 | 2796.5048 |  OK |
| clang++ | LLVM | -O1 | 19.7158 | 390.0867 |  OK |
| clang++ | LLVM | -O2 | 24.5563 | 348.1854 |  OK |
| clang++ | LLVM | -O3 | 25.6001 | 342.3653 |  OK |
| cppgm | GM | -O0 | 3.3817 | 2082.7399 |  OK |
| cppgm | GM | -O1 | 5.1604 | 424.3256 |  OK |
| cppgm | GM | -O2 | 6.1522 | 399.5513 |  OK |
| cppgm | GM | -O3 | 6.7499 | 367.8634 |  OK |
| circle | - | -O0 | 4.036 | 2386.488 | OK |
| circle | - | -O1 | 14.8405 | 369.1874 | OK |
| circle | - | -O2 | 14.6204 | 357.0794 | OK |
| circle | - | -O3 | 15.6562 | 355.5139 | OK |
| ftlc | - | -O0 | 0.3992 | 1233.3822 |  ERR[1/303] |
| ftlc | - | -O1 | 0.6334 | 356.7952 |  ERR[1/303] |
| ftlc | - | -O2 | 0.628 | 357.7395 |   ERR[1/303] |
| ftlc | - | -O3 | 0.6313 | 357.4239 |   ERR[1/303] |

![plot](https://raw.githubusercontent.com/kostya/stuff/master/index-cpp/experiment2_plot1.png)


# Related

* [index-c](https://github.com/kostya/index-c) - A single-file, self-contained stress test for C compilers and optimizers.
* [LangArena](https://github.com/kostya/LangArena) - LangArena: Programming Language Evaluation Suite.

