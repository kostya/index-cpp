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
ruby versions.rb
```

### Run
```
docker run --rm -it -w /src/experiment2 -v `pwd`/..:/src index-cpp-experiment2
ruby run.rb
```