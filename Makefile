CXX ?= c++
CXXFLAGS ?= -std=c++20 -O2 -Wall -Wextra -Wpedantic -Werror
build/option: src/option.cpp
	mkdir -p build
	$(CXX) $(CXXFLAGS) src/option.cpp -o build/option

test: build/option
	python3 -m unittest discover -s tests -v

sanitize:
	mkdir -p build
	$(CXX) -std=c++20 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -Wall -Wextra -Wpedantic src/option.cpp -o build/option-sanitize
	OPTION_BINARY=build/option-sanitize python3 -m unittest discover -s tests -v
