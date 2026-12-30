# Test different C++ compilers on index.cpp
---

### Build image

```
cd experiment2
docker build -t index-cpp-experiment2 .
```

### Show versions

```
docker run --rm -it -w /src/experiment2 -v `pwd`/..:/src index-cpp-experiment2
python3 versions.py
```

### Run
```
docker run --rm -it -w /src/experiment2 -v `pwd`/..:/src index-cpp-experiment2
python3 run.py
```