CXX ?= g++
CXXFLAGS ?= -O3 -march=native -ffast-math
COMMON := -std=c++20 -fopenmp -fno-math-errno -fno-trapping-math
EMBREE_INC ?= $(shell test -f /usr/include/embree4/rtcore.h && echo /usr/include || echo build/deps/usr/include)
EMBREE_LIB ?= -l:libembree4.so.4
SHOTS = fen hollow breaker deep
.PHONY: all help previews audio
all: $(addprefix build/,$(SHOTS)) build/print

build:
	mkdir -p build
build/fen: src/shared/house.inc $(wildcard src/fen/*) | build
	$(CXX) $(COMMON) $(CXXFLAGS) src/fen/main.cpp -o $@
build/hollow: $(wildcard src/hollow/*) | build
	$(CXX) $(COMMON) $(CXXFLAGS) -I$(EMBREE_INC) src/hollow/main.cpp -o $@ $(EMBREE_LIB)
build/breaker: $(wildcard src/breaker/*) | build
	$(CXX) $(COMMON) $(CXXFLAGS) -I$(EMBREE_INC) src/breaker/main.cpp -o $@ $(EMBREE_LIB)
build/deep: src/shared/house.inc $(wildcard src/deep/*) | build
	$(CXX) $(COMMON) $(CXXFLAGS) -I$(EMBREE_INC) src/deep/main.cpp -o $@ $(EMBREE_LIB)
build/print: $(wildcard edit/*.cpp) | build
	$(CXX) $(COMMON) $(CXXFLAGS) edit/print.cpp -o $@
audio:
	OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 python3 edit/mix.py
previews: all
	python3 edit/shoot.py --previews
help:
	@echo "For production see README.md and ./film --help."

