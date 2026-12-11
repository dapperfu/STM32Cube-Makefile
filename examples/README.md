# Examples

Work in progress. The layout and the NUCLEO-G474RE blink are a proof of concept, not a finished firmware package.

Bundled firmware projects discovered under an upstream `Examples` or `Applications` directory are copied here during `make extract`.

The directory name is the development board token when the source path contains one, such as `NUCLEO-G474RE`. Otherwise it is the MCU part token, such as `STM32G474RE`. Paths with neither token go to `examples/unclassified/`.

STM32CubeIDE 2.3.0 as unpacked in this repository does not contain those firmware trees. `examples/NUCLEO-G474RE/Blink` is project firmware. Its build stops until a startup assembly file and a linker script from the vendor tree are passed as `STARTUP` and `LDSCRIPT`. This IDE package has linker scripts for newer families only, and its startup plugin is Java rather than assembly.
