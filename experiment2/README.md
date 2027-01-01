# Test different C++ compilers on index.cpp
---

The GM tests use the `urc` C++ driver from [urustc](https://github.com/urustc/urustc).
The image pins version 0.18.8 for Linux x86-64. To test another release,
pass `--build-arg urustc_version=X.Y.Z` to `docker build`.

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

For a quick checksum check across the same compiler matrix, run
`PROFILE=fast python3 run.py` inside the container.
