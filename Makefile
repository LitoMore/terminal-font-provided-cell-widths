.PHONY: all code-font code-test code-demo test package

all: code-font

code-font:
	uv run --locked python font/build_code.py

code-test:
	uv run --locked python -m unittest Tests.test_code

code-demo:
	./demo.command --code

test: code-test
	npm --prefix web run build
	npm --prefix web test

package: test
	npm --prefix web run offline
	uv run --locked python scripts/package.py
