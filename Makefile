.PHONY: help check-bundle-size test build

help:
	@printf '%s\n' 'make test               Check rendered behavior without contacting openBD' \
		'make check-bundle-size  Check that each bundle file is at most 5 MB' \
		'make build              Build the production site in public/'

check-bundle-size:
	python3 scripts/check-bundle-size.py

test:
	python3 -m unittest discover -s tests -v

build:
	hugo --panicOnWarning
