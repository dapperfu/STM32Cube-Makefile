# STM32Cube-Makefile

Work in progress. What is here is a proof of concept.

STM32CubeIDE 2.3.0 stays unpacked and unmodified under `STM32Cube-IDE/`. `make extract` copies the bundled GCC 14.3 toolchain, STM32CubeProgrammer, ST-LINK GDB server, and OpenOCD into `toolchains/` and `tools/`. Those copies are gitignored. `make verify-tools` runs the relocated compiler without Eclipse.

`examples/NUCLEO-G474RE/Blink` is a register-level LED toggle. This IDE package has no G474 startup assembly and no G474 linker script, so `make blink` stops until `STARTUP` and `LDSCRIPT` point at those vendor files. Bundled firmware examples, when an upstream tree contains them, are copied under `examples/` by board name or chip name. This package has none.
