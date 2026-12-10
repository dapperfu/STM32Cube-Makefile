# STM32CubeIDE decomposition, first slice

The installer is already unpacked. The live IDE is `STM32Cube-IDE/stm32cubeide-2.3.0-29909-20261112-1330-x86_64/opt/st/stm32cubeide_2.3.0`. `.gitignore` ignores `**/STM32Cube-IDE/*`. This slice builds the extraction machinery and a GCC Blink that does not need Eclipse. Hardware flash, the full device database, Debian packages, and a CubeMX replacement stay later slices.

Observed plugins:

- `com.st.stm32cube.ide.mcu.externaltools.gnu-tools-for-stm32.14.3.rel1.linux64_1.0.100.202602081740`
- `com.st.stm32cube.ide.mcu.externaltools.cubeprogrammer.linux64_2.2.600.202608181627`
- `com.st.stm32cube.ide.mcu.externaltools.stlink-gdb-server.linux64_2.2.600.202610020835`
- `com.st.stm32cube.ide.mcu.externaltools.openocd.linux64_2.4.600.202608181633`

No LLVM plugin was listed. Bundled firmware examples, when present, are copied to `examples/` grouped by development board, then by chip. This CubeIDE package does not ship STM32Cube firmware example trees.

## Scope

- Leave the unpacked IDE unmodified.
- Python utilities and Makefile targets: `inventory`, `classify`, `extract`, `extract-dry-run`, `licenses`, `verify-extraction`, `verify-tools`.
- Copy the GNU toolchain, CubeProgrammer, ST-LINK GDB server, and OpenOCD into `toolchains/` and `tools/`, each with `ORIGIN.json` and license files found beside that component.
- Provenance in `manifests/`.
- Gitignore vendor copies. Commit project-owned scripts, Makefiles, and requirements.
- Shared Make includes for the extracted GCC 14.3 driver. Register-level Blink for NUCLEO-G474RE uses a startup file and linker script only after they are located. If they are absent, the build stops.
- `make flash` and `make debug` call the extracted tools and are not claimed verified without a board.
