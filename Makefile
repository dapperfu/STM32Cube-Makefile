# STM32Cube-Makefile

CUBEIDE_ROOT ?= STM32Cube-IDE/stm32cubeide-2.3.0-29909-20261112-1330-x86_64/opt/st/stm32cubeide_2.3.0
export CUBEIDE_ROOT

PYTHONPATH := scripts
export PYTHONPATH

.PHONY: help inventory classify extract extract-dry-run licenses \
	verify-extraction verify-tools doctor build clean blink

help:
	@printf '%s\n' \
		'inventory          hash the unpacked IDE' \
		'classify           list tool plugins and bundled examples' \
		'extract            copy tools and examples out of the IDE' \
		'extract-dry-run   print the copy plan' \
		'licenses           report license files on extracted components' \
		'verify-extraction compare extracted bytes with the manifest' \
		'verify-tools      run the relocated compiler and ldd' \
		'blink             build examples/NUCLEO-G474RE/Blink' \
		'doctor            compiler version from the extracted toolchain'

inventory:
	python3 scripts/inventory.py

classify:
	python3 scripts/classify.py

extract:
	python3 scripts/extract.py

extract-dry-run:
	python3 scripts/extract.py --dry-run

licenses:
	python3 scripts/licenses.py

verify-extraction:
	python3 scripts/verify.py

verify-tools:
	VERIFY_MODE=tools python3 scripts/verify.py

doctor: verify-tools

blink:
	$(MAKE) -C examples/NUCLEO-G474RE/Blink

build: blink

clean:
	$(MAKE) -C examples/NUCLEO-G474RE/Blink clean
