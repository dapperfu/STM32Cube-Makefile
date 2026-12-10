# **STM32 Makefile Development Environment**

## **1. Executive summary**

The objective is to replace STM32CubeIDE with a completely Makefile-driven embedded software development environment, following the same architectural principles as the MPC57xx development environment we have been working on.

The environment should be **IDE-independent, not necessarily STM32Cube-independent**. ST already provides most of the underlying software components independently of its IDE. There is no reason to reinvent its peripheral drivers, CMSIS definitions, startup code or device support infrastructure.

The proposed environment would provide:

- GNU Make as the sole build system.
- System-installed ARM GCC and optional LLVM/Clang toolchains.
- Shared Makefile infrastructure across every supported STM32 processor and development board.
- Automatic selection of startup code, linker scripts, processor flags and peripheral drivers.
- ST-LINK programming and debugging directly from the command line.
- CMSIS, HAL, LL and bare-metal register-level development.
- FreeRTOS development support.
- Automated compilation, static analysis, unit testing and hardware testing.
- Board-specific examples with individual README files.
- Cursor and clangd integration without dependencies on IDE-specific project metadata.
- Requirements traceability and atomic Git commits consistent with the MPC57xx development process.

The end result should be that developing firmware for an STM32 is as straightforward as:

```
make
make flash
make monitor
```

Or, for debugging:

```
make debug
```

## **2. Research: Existing STM32 infrastructure**

ST already provides the individual components necessary to construct this environment.

| Component              | Purpose                                  | Proposed disposition            |
| ---------------------- | ---------------------------------------- | ------------------------------- |
| STM32CubeIDE           | Eclipse-based development environment    | Eliminate                       |
| STM32CubeMX            | Pin, clock and peripheral configuration  | Optional code generator         |
| STM32CubeMX2           | Newer configuration environment          | Evaluate, optional              |
| STM32CubeCLT           | Standalone command-line toolchain        | Optional                        |
| STM32CubeCLI           | Command-line tool and package manager    | Optional                        |
| STM32Cube MCU packages | Device-specific software libraries       | Retain                          |
| CMSIS                  | ARM processor and peripheral definitions | Retain                          |
| HAL                    | High-level peripheral drivers            | Retain                          |
| LL                     | Low-level peripheral drivers             | Retain                          |
| ARM GNU Toolchain      | Compiler, assembler and linker           | Primary toolchain               |
| LLVM/Clang             | Alternative compiler and analysis        | Secondary toolchain             |
| STM32CubeProgrammer    | Official programming utility             | Supported backend               |
| OpenOCD                | Open-source programming and debugging    | Default backend where supported |
| GDB                    | Interactive debugging                    | Retain                          |
| FreeRTOS               | Real-time operating system               | Supported                       |
| clangd                 | Code navigation and IntelliSense         | Cursor integration              |
| GNU Make               | Build orchestration                      | Primary build system            |

ST publishes its complete STM32Cube firmware packages on GitHub, including CMSIS, HAL, LL drivers, middleware and development-board examples. These can be obtained without installing STM32CubeIDE.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+2



### **Relevant recent ST developments**

ST introduced its newer **STM32CubeCLI** tooling in October 2026. This provides a `cube` command for installing, managing and pinning versions of individual development tools. It is the successor architecture to the monolithic STM32CubeCLT package.

However, ST currently describes the public STM32CubeCLI interface as beta, with potential changes to command names and organization. It should therefore be an optional tool provisioning mechanism rather than a fundamental dependency of the Makefile infrastructure.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://community.st.com\&sz=32)

Community+2



STM32CubeMX also supports command-line operation and generating GCC-based Makefile projects for supported devices. This provides a practical migration path from existing `.ioc` files without retaining Eclipse.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://dev.st.com\&sz=32)

STM32CubeMX 6.19.0 documentation+1



### **ST's own agentic development tools**

Another particularly relevant development is that ST now publishes an **STM32Cube for Agentic AI Toolkit**, with explicit support for Cursor, Claude Code and GitHub Copilot.

It provides context for accessing ST documentation, embedded software packages and device configuration information. Some of its build and debugging functionality still depends on STM32CubeIDE for VS Code.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://dev.st.com\&sz=32)

STM32Cube for Agentic AI user documentation+2



Cursor should evaluate these components as engineering reference tools, while implementing its own IDE-independent build and debugging infrastructure.

- [STM32Cube for Agentic AI documentation](https://dev.st.com/stm32cube-agentic-ai/stm32cube-agentic-ai-doc/?utm_source=chatgpt.com)
- [STM32CubeCLI documentation](https://dev.st.com/stm32cube-docs/stm32cubecli/latest/en/index.html?utm_source=chatgpt.com)

## **3. Proposed software architecture**

Logical architecture. FreeRTOS and HAL are optional layers; bare-metal applications can bypass them.

The most important architectural decision is to separate the following layers:

| Layer        | Responsibility                                             |
| ------------ | ---------------------------------------------------------- |
| Architecture | Cortex-M instruction set, ABI, FPU, compiler configuration |
| Family       | STM32 family-specific CMSIS and driver libraries           |
| Device       | Exact MCU, memory map, interrupts, startup code            |
| Board        | LEDs, buttons, oscillators, connectors, pin assignments    |
| Application  | User-developed firmware                                    |
| Toolchain    | Compilation, linking and binary generation                 |
| Programmer   | Flashing, verification, reset and debugging                |
| Testing      | Host tests, target tests and hardware validation           |

Adding another STM32 device or development board should not require modifying the common compilation rules.

## **4. Initial processor and board support**

The architecture should accommodate the STM32 Cortex-M portfolio without attempting to qualify every STM32 device in the first implementation.

| Family            | Processor architecture | Proposed development board | Phase |
| ----------------- | ---------------------- | -------------------------- | ----- |
| STM32F4           | Cortex-M4F             | NUCLEO-F446RE              | 1     |
| STM32G4           | Cortex-M4F             | NUCLEO-G474RE              | 1     |
| STM32F1           | Cortex-M3              | NUCLEO-F103RB              | 2     |
| STM32F0           | Cortex-M0              | NUCLEO-F072RB              | 2     |
| STM32G0           | Cortex-M0+             | NUCLEO-G071RB              | 2     |
| STM32L0           | Cortex-M0+             | NUCLEO-L073RZ              | 2     |
| STM32L4           | Cortex-M4F             | NUCLEO-L476RG              | 2     |
| STM32F7           | Cortex-M7F             | NUCLEO-F767ZI              | 3     |
| STM32H7           | Cortex-M7F             | NUCLEO-H743ZI2             | 3     |
| STM32H5           | Cortex-M33             | NUCLEO-H563ZI              | 3     |
| STM32U5           | Cortex-M33             | NUCLEO-U575ZI-Q            | 3     |
| STM32H7 dual-core | Cortex-M7/M4           | NUCLEO-H745ZI-Q            | 4     |
| STM32N6           | Cortex-M55             | STM32N6570-DK              | 4     |

I would start with the NUCLEO-G474RE and NUCLEO-F446RE. Both have integrated ST-LINK programming and debugging, a user LED and virtual serial port capabilities. ST also supplies extensive firmware examples for these boards.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.st.com\&sz=32)

Product - STMicroelectronics+2



The G4 is particularly relevant to controls engineering because it provides a platform for PWM, ADC, DMA, motor-control and FDCAN development.

## **5. Proposed repository structure**

Working repository name: `STM32-Examples`.

```
STM32-Examples/
├── README.md
├── Makefile
├── AGENTS.md
├── LICENSE
├── .gitmodules
├── .gitignore
│
├── .cursor/
│   └── rules/
│       ├── engineering.mdc
│       ├── requirements.mdc
│       ├── comments.mdc
│       ├── commits.mdc
│       ├── makefile.mdc
│       └── packaging.mdc
│
├── make/
│   ├── stm32.mk
│   ├── common.mk
│   ├── compile.mk
│   ├── link.mk
│   ├── artifacts.mk
│   ├── flash.mk
│   ├── debug.mk
│   ├── test.mk
│   ├── freertos.mk
│   ├── analysis.mk
│   ├── package.mk
│   └── toolchains/
│       ├── gcc.mk
│       └── clang.mk
│
├── architectures/
│   ├── cortex-m0.mk
│   ├── cortex-m0plus.mk
│   ├── cortex-m3.mk
│   ├── cortex-m4.mk
│   ├── cortex-m7.mk
│   ├── cortex-m33.mk
│   └── cortex-m55.mk
│
├── families/
│   ├── stm32f0/
│   ├── stm32f1/
│   ├── stm32f4/
│   ├── stm32g0/
│   ├── stm32g4/
│   └── stm32h7/
│
├── devices/
│   ├── STM32F446RET6/
│   │   ├── device.mk
│   │   ├── device.toml
│   │   └── flash.ld
│   └── STM32G474RET6/
│       ├── device.mk
│       ├── device.toml
│       └── flash.ld
│
├── boards/
│   ├── NUCLEO-F446RE/
│   │   ├── board.mk
│   │   ├── board.toml
│   │   ├── board.c
│   │   ├── board.h
│   │   ├── clock.c
│   │   ├── openocd.cfg
│   │   ├── pinout.tsv
│   │   └── README.md
│   └── NUCLEO-G474RE/
│
├── third_party/
│   ├── STM32CubeF4/
│   ├── STM32CubeG4/
│   ├── FreeRTOS-Kernel/
│   └── dependencies.lock
│
├── examples/
│   ├── basics/
│   │   ├── Blink/
│   │   ├── BlinkLL/
│   │   ├── BlinkBareMetal/
│   │   ├── ButtonInterrupt/
│   │   ├── HelloWorld/
│   │   ├── Heartbeat/
│   │   └── Watchdog/
│   ├── peripherals/
│   │   ├── ADC/
│   │   ├── ADC_DMA/
│   │   ├── PWM/
│   │   ├── SPI/
│   │   ├── I2C/
│   │   ├── UART/
│   │   ├── CAN/
│   │   ├── FDCAN/
│   │   ├── Ethernet/
│   │   └── USB/
│   ├── freertos/
│   │   ├── Blink/
│   │   ├── HeartbeatCAN/
│   │   ├── Tickless/
│   │   └── TaskTiming/
│   └── applications/
│       ├── FaultManager/
│       ├── PIDController/
│       └── XCP/
│
├── tools/
│   ├── stm32-new
│   ├── stm32-import
│   ├── stm32-list
│   ├── stm32-doctor
│   ├── stm32-probe
│   ├── stm32-monitor
│   └── stm32-test
│
├── stm32_references/
│   ├── datasheets/
│   ├── reference_manuals/
│   ├── programming_manuals/
│   ├── errata/
│   ├── schematics/
│   └── board_manuals/
│
├── reqs/
├── tests/
│   ├── unit/
│   ├── build/
│   ├── integration/
│   └── hardware/
├── docs/
├── debian/
└── build/
```

Third-party libraries shall retain their original upstream organization. They shall not be copied into each example.

## **6. Makefile interface**

Every example shall expose a consistent set of targets, regardless of the selected STM32 device.

| Command                 | Function                               |
| ----------------------- | -------------------------------------- |
| `make`                  | Build firmware                         |
| `make -j8`              | Parallel compilation                   |
| `make clean`            | Remove selected build artifacts        |
| `make rebuild`          | Clean and rebuild                      |
| `make flash`            | Program, verify and reset MCU          |
| `make verify`           | Verify firmware against MCU flash      |
| `make reset`            | Reset MCU                              |
| `make erase`            | Explicitly erase approved flash region |
| `make debug`            | Start GDB debugging session            |
| `make gdbserver`        | Start standalone debugging server      |
| `make monitor`          | Open serial terminal                   |
| `make size`             | Report memory utilization              |
| `make symbols`          | Generate symbol listing                |
| `make disasm`           | Generate assembly disassembly          |
| `make map`              | Generate linker map                    |
| `make hex`              | Generate Intel HEX                     |
| `make bin`              | Generate raw binary                    |
| `make compile_commands` | Generate clangd compilation database   |
| `make test`             | Execute host-based tests               |
| `make test-hw`          | Execute physical hardware tests        |
| `make lint`             | Run static analysis                    |
| `make doctor`           | Validate development environment       |
| `make info`             | Print effective build configuration    |
| `make list-boards`      | Enumerate supported boards             |
| `make list-devices`     | Enumerate supported MCUs               |
| `make list-examples`    | Enumerate available examples           |
| `make dist`             | Package firmware artifacts             |
| `make deb`              | Package development environment        |
| `make help`             | Document supported targets             |

### **Example application Makefile**

The application-level Makefile should be this simple:

```
TARGET := HeartbeatCAN

BOARD ?= NUCLEO-G474RE
TOOLCHAIN ?= gcc
CONFIG ?= debug
DRIVER ?= hal
RTOS ?= freertos

SOURCES := \
    src/main.c \
    src/heartbeat.c \
    src/can.c

HAL_MODULES := gpio rcc fdcan tim

STM32_ROOT ?= ../../..

include $(STM32_ROOT)/make/stm32.mk
```

All common logic shall reside in the shared Makefile infrastructure.

Users should be able to select configurations from the command line:

```
make BOARD=NUCLEO-G474RE
make BOARD=NUCLEO-F446RE
make CONFIG=release
make TOOLCHAIN=clang
make DRIVER=ll
make DRIVER=cmsis
make RTOS=none
```

Unsupported combinations shall fail with a descriptive error rather than silently selecting an alternative processor, peripheral or library.

Changing a board does not automatically make board-specific firmware portable. Examples shall declare compatible boards and required peripheral capabilities.

### **Custom hardware**

A development board shall not be mandatory.

```
make MCU=STM32G474RET6 BOARD=custom
```

Custom hardware shall be able to supply its own clock configuration, pin mapping, linker overrides and debugging configuration while reusing the common device infrastructure.

## **7. Compiler and toolchain support**

### **GNU GCC**

Use the system-installed bare-metal ARM toolchain as the initial reference compiler:

```
arm-none-eabi-gcc
arm-none-eabi-g++
arm-none-eabi-as
arm-none-eabi-ld
arm-none-eabi-ar
arm-none-eabi-objcopy
arm-none-eabi-objdump
arm-none-eabi-size
arm-none-eabi-readelf
```

ARM provides standalone GNU toolchains for Cortex-M bare-metal development.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://learn.arm.com\&sz=32)

Arm Learning Paths+1



The initial Linux Mint 22 development environment can be provisioned using:

```
sudo apt install \
    build-essential \
    git \
    gcc-arm-none-eabi \
    binutils-arm-none-eabi \
    libnewlib-arm-none-eabi \
    gdb-multiarch \
    openocd \
    stlink-tools \
    clang \
    clangd \
    clang-tidy \
    cppcheck \
    python3 \
    python3-venv \
    python3-serial \
    bear
```

C++ runtime libraries shall be separately installed and validated for C++ projects.

No Snap packages shall be required.

### **LLVM/Clang**

LLVM should be implemented as a first-class alternative after establishing the GCC baseline.

For example:

```
clang \
    --target=arm-none-eabi \
    -mcpu=cortex-m4 \
    -mthumb \
    -mfpu=fpv4-sp-d16 \
    -mfloat-abi=hard \
    -c main.c
```

Initially, Clang can compile application code while the GNU cross-toolchain supplies the linker and runtime libraries. A fully LLVM-based configuration can be added after verifying startup code, linker scripts, compiler runtime and C library compatibility.

Clang cross-compilation requires explicit target and appropriate runtime/sysroot configuration. Merely replacing GCC with Clang is insufficient.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://clang.llvm.org\&sz=32)

Clang



### **Architecture configuration**

| Core       | CPU argument          | FPU configuration        |
| ---------- | --------------------- | ------------------------ |
| Cortex-M0  | `-mcpu=cortex-m0`     | Software floating point  |
| Cortex-M0+ | `-mcpu=cortex-m0plus` | Software floating point  |
| Cortex-M3  | `-mcpu=cortex-m3`     | Software floating point  |
| Cortex-M4  | `-mcpu=cortex-m4`     | Device-dependent         |
| Cortex-M7  | `-mcpu=cortex-m7`     | Device-dependent SP/DP   |
| Cortex-M33 | `-mcpu=cortex-m33`    | Device-dependent         |
| Cortex-M55 | `-mcpu=cortex-m55`    | Device-dependent FPU/MVE |

All STM32 Cortex-M targets shall use the appropriate Thumb instruction configuration.

The exact MCU configuration, not merely its family or CPU name, shall determine FPU, DSP, TrustZone and other optional architectural features.

Every object linked into a firmware image shall use a compatible ABI.

## **8. Device and board configuration**

### **Device definition**

Example `devices/STM32G474RET6/device.mk`:

```
MCU := STM32G474RET6

FAMILY := stm32g4
ARCH := cortex-m4

DEVICE_DEFINE := STM32G474xx

FPU := fpv4-sp-d16
FLOAT_ABI ?= hard

STARTUP := startup_stm32g474xx.s
SYSTEM_SOURCE := system_stm32g4xx.c

CUBE_PACKAGE := STM32CubeG4

LINKER_SCRIPT := $(DEVICE_DIR)/flash.ld
OPENOCD_TARGET := target/stm32g4x.cfg
```

ST's CMSIS device implementation already provides the device-specific preprocessor definitions and system initialization files. These should be reused instead of rewritten.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



Each device descriptor shall identify:

- Exact MCU part number.
- CPU and instruction set.
- Floating-point hardware and ABI.
- Flash and RAM regions, including separate memory banks.
- Interrupt vector table.
- Startup implementation.
- System initialization implementation.
- CMSIS device header.
- Supported peripheral inventory.
- Debugging interface.
- Applicable datasheets, reference manuals and errata.

### **Board definition**

The board support package shall separately describe board-specific configuration.

```
BOARD := NUCLEO-G474RE
MCU := STM32G474RET6

PROGRAMMER ?= openocd
PROBE_INTERFACE := stlink

BOARD_SOURCES := \
    $(BOARD_DIR)/board.c \
    $(BOARD_DIR)/clock.c
```

The accompanying `board.toml` shall contain structured metadata for oscillator sources, LEDs, buttons, UART connections, GPIO availability, connector pinouts, peripheral alternate functions and applicable hardware revisions.

This is conceptually the STM32 equivalent of the separation between e200 CPU support, MPC57xx chip support and DEVKIT-specific hardware.

## **9. STM32Cube software library integration**

The project shall support four distinct programming styles.

| Mode           | Software dependency                 | Intended use                        |
| -------------- | ----------------------------------- | ----------------------------------- |
| `DRIVER=hal`   | CMSIS + HAL                         | Rapid application development       |
| `DRIVER=ll`    | CMSIS + selected LL components      | Lower-level peripheral control      |
| `DRIVER=cmsis` | CMSIS                               | Register-level embedded development |
| `DRIVER=mixed` | CMSIS + selected HAL and LL modules | Optimized production applications   |

For example:

```
make DRIVER=hal
make DRIVER=ll
make DRIVER=cmsis
```

Use the official ST repositories as the primary source of vendor software:

| Repository                                                                              | Purpose                       |
| --------------------------------------------------------------------------------------- | ----------------------------- |
| [STM32CubeF4](https://github.com/STMicroelectronics/STM32CubeF4?utm_source=chatgpt.com) | F4 firmware package           |
| [STM32CubeG4](https://github.com/STMicroelectronics/STM32CubeG4?utm_source=chatgpt.com) | G4 firmware package           |
| [STM32CubeL4](https://github.com/STMicroelectronics/STM32CubeL4?utm_source=chatgpt.com) | L4 firmware package           |
| [STM32CubeH7](https://github.com/STMicroelectronics/STM32CubeH7?utm_source=chatgpt.com) | H7 firmware package           |
| [CMSIS 6](https://github.com/ARM-software/CMSIS_6?utm_source=chatgpt.com)               | ARM CMSIS                     |
| [FreeRTOS-Kernel](https://github.com/FreeRTOS/FreeRTOS-Kernel?utm_source=chatgpt.com)   | RTOS kernel                   |
| [ST OpenOCD](https://github.com/STMicroelectronics/OpenOCD?utm_source=chatgpt.com)      | ST-specific debugging support |

STM32Cube packages can contain multiple Git submodules. Dependencies shall be pinned to compatible revisions rather than tracking the latest commit of each individual component independently.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



### **Dependency management requirements**

- Vendor software shall be version-pinned.
- Vendor code shall remain unmodified wherever possible.
- Vendor modifications shall be maintained as documented patches or separate commits.
- Every dependency shall have recorded licensing information.
- The build shall operate without network access after dependency provisioning.
- Normal compilation shall never automatically download or update dependencies.
- HAL sources shall be selected according to the application's declared modules and their dependencies.
- Duplicate copies of CMSIS, HAL and FreeRTOS shall not be maintained across examples.

## **10. Replacing STM32CubeMX functionality**

STM32CubeIDE is relatively easy to replace. STM32CubeMX is a more complicated problem because it contains substantial device configuration knowledge.

It handles pin multiplexing, clock trees, peripheral configuration, interrupt priorities, DMA routing and initialization code generation.

I recommend implementing this in three stages.

**Stage 1: Source-based configuration**

Maintain ordinary C source files for clock initialization, GPIO, interrupts and peripherals. Reuse validated ST examples.

**Stage 2: STM32CubeMX import**

Import existing `.ioc` projects and generated source code into the shared Makefile environment.

**Stage 3: Native declarative configuration**

Introduce an optional machine-readable peripheral configuration format that Cursor can edit and validate.

### **Proposed native configuration format**

For example, `hardware.toml`:

```
[device]
part = "STM32G474RET6"
board = "NUCLEO-G474RE"

[clock]
source = "HSI"
sysclk_hz = 170000000

[gpio.heartbeat]
pin = "PA5"
mode = "output"
initial = false

[uart.console]
instance = "USART2"
baudrate = 115200
tx = "PA2"
rx = "PA3"

[pwm.output_1]
instance = "TIM2"
channel = 1
pin = "PA0"
frequency_hz = 1000
duty_cycle = 0.5

[can.bus_1]
instance = "FDCAN1"
nominal_bitrate = 500000
```

This is a proposed schema, not an electrically validated configuration.

Eventually, the configuration tool should validate:

- Peripheral availability.
- Package-specific pin availability.
- Alternate-function mappings.
- Conflicting pin assignments.
- Clock tree constraints.
- Peripheral clock frequencies.
- PLL configuration limits.
- DMA and DMAMUX routing.
- Timer channel assignments.
- Interrupt priorities.
- Board electrical constraints.

**Do not attempt to recreate the entirety of STM32CubeMX during the initial implementation.** Establish a working firmware development environment first. A complete configuration engine is a separate substantial engineering effort.

## **11. Importing existing STM32CubeIDE projects**

Implement a command-line migration utility:

```
stm32-import \
    --source ~/STM32CubeIDE/workspace/MyProject \
    --output ./examples/applications/MyProject
```

The importer shall inspect:

```
.project
.cproject
.mxproject
*.ioc
*.launch
*.ld

Core/
Drivers/
Middlewares/

Debug/
Release/
```

It shall extract or identify:

| Configuration             | Migration destination                   |
| ------------------------- | --------------------------------------- |
| MCU part number           | Device selection                        |
| Compiler CPU flags        | Architecture configuration              |
| Preprocessor definitions  | Application Makefile                    |
| Include paths             | Application Makefile                    |
| Source file lists         | Application Makefile                    |
| Excluded sources          | Explicit source selection               |
| Linked resources          | Resolved source paths                   |
| Optimization settings     | Build profile                           |
| Linker script             | Device/application linker configuration |
| Startup assembly          | Device support                          |
| HAL configuration         | Application configuration               |
| Debug configuration       | GDB/OpenOCD configuration               |
| Pre/post-build operations | Makefile targets                        |
| Middleware                | Dependency configuration                |

### **Migration process**

1. Inventory the original project without modifying it.
2. Capture its compiler and linker configuration.
3. Identify the precise MCU.
4. Preserve application source code and generated initialization code.
5. Generate the standalone Makefile.
6. Compile with equivalent compiler settings.
7. Compare compiler commands, ELF structure, symbols and memory usage.
8. Execute functional regression tests.
9. Report every unsupported or ambiguous configuration.
10. Remove IDE metadata only from the successfully migrated copy.

The `.ioc` configuration should be retained when useful. It is hardware configuration data, not inherently an Eclipse dependency.

## **12. Flashing and debugging**

### **Programming backends**

| Backend                 | Priority  | Purpose                               |
| ----------------------- | --------- | ------------------------------------- |
| OpenOCD                 | Primary   | Open-source programming and debugging |
| STM32CubeProgrammer CLI | Secondary | Official device-specific programming  |
| ST-LINK tools           | Secondary | Lightweight programming               |
| ST-LINK GDB server      | Secondary | Official debugging backend            |
| USB DFU                 | Optional  | Bootloader-based programming          |
| J-Link                  | Optional  | External probe support                |

The programming interface shall be independent of the application.

### **OpenOCD example**

```
openocd \
    -f interface/stlink.cfg \
    -f target/stm32g4x.cfg \
    -c "program build/firmware.elf verify reset exit"
```

OpenOCD already provides a combined programming, verification and reset operation.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://openocd.org\&sz=32)

openocd.org+1



### **STM32CubeProgrammer example**

```
STM32_Programmer_CLI \
    -c port=SWD \
    -d build/firmware.hex \
    -v \
    -rst
```

ST provides STM32CubeProgrammer as a standalone Linux command-line application with ST-LINK SWD and JTAG support.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.st.com\&sz=32)

Software - STMicroelectronics+1



The exact backend commands shall be tested against the pinned tool versions.

The public Makefile interface shall remain consistent:

```
make flash PROGRAMMER=openocd
make flash PROGRAMMER=cubeprog
make flash PROGRAMMER=stlink
```

### **Multiple connected development boards**

Support explicit probe selection:

```
make flash PROBE_SERIAL=003A002F12345678
```

If multiple probes are connected and none is specified, the operation shall fail rather than programming an arbitrary board.

The programmer shall validate the detected device identification and available flash information against the selected target wherever the probe permits. MCU identifiers shared between multiple devices shall not be treated as definitive part-number identification.

### **Debugging**

```
make debug
```

This shall start the debugging server and launch GDB with the correct ELF and target configuration.

Supported debugging operations shall include:

- Hardware and software breakpoints where supported.
- Source-level stepping.
- Register inspection.
- Memory inspection.
- Peripheral register inspection using available SVD definitions.
- Watchpoints.
- Interrupt inspection.
- Reset and halt.
- FreeRTOS task inspection where supported.

The project shall also support attaching a debugging session without reflashing or resetting the device.

Mass erase, option-byte modification, readout-protection changes and other destructive programming operations shall require explicit commands.

## **13. FreeRTOS integration**

FreeRTOS shall be an optional application dependency rather than part of the mandatory device support layer.

```
RTOS := freertos

FREERTOS_HEAP := static
FREERTOS_TICKLESS := 1
```

The common Makefile shall automatically select an appropriate upstream FreeRTOS port based on architecture, compiler and security configuration.

Requirements include static and dynamic allocation configurations, interrupt priority validation, stack overflow detection, tickless idle, runtime statistics, configurable assertions and explicit ownership of SysTick or alternative timer sources.

HAL timing and FreeRTOS timing shall be integrated without duplicate interrupt handlers or competing time-base ownership.

The initial reference applications shall follow the MPC5744P example structure.

## **14. Reference firmware examples**

| Example            | Function                              | Equipment                         |
| ------------------ | ------------------------------------- | --------------------------------- |
| BlinkBareMetal     | Direct register-level LED control     | Board only                        |
| BlinkLL            | LED control using LL                  | Board only                        |
| BlinkHAL           | LED control using HAL                 | Board only                        |
| ButtonInterrupt    | Interrupt-driven push button          | Board only                        |
| HelloWorld         | Serial communication over ST-LINK VCP | Board only                        |
| Heartbeat          | Periodic counters and LED activity    | Board only                        |
| ClockVerification  | Verify configured clock output        | Oscilloscope                      |
| ADC                | Analog voltage measurement            | Jumper or potentiometer           |
| ADC_DMA            | Continuous ADC acquisition            | Signal source                     |
| PWM                | Hardware PWM generation               | Oscilloscope                      |
| GPIOBenchmark      | Measure maximum GPIO toggle frequency | Oscilloscope                      |
| TimerBenchmark     | Verify timer frequency and jitter     | Oscilloscope                      |
| UARTLoopback       | Serial data integrity                 | Jumper                            |
| CANLoopback        | Internal CAN controller loopback      | Compatible board                  |
| CANHeartbeat       | Periodic CAN transmission             | CAN transceiver/analyzer          |
| FDCANHeartbeat     | CAN FD transmission                   | CAN FD transceiver/analyzer       |
| Watchdog           | Verify watchdog reset                 | Board only                        |
| FreeRTOSBlink      | Multiple scheduled tasks              | Board only                        |
| FreeRTOSTickless   | Tickless idle operation               | Board, optional power measurement |
| FreeRTOSTaskTiming | Task execution and jitter             | Oscilloscope                      |
| EthernetServer     | Lightweight HTTP server               | Ethernet-capable board            |
| FaultManager       | Fault detection and recovery          | Board only                        |
| PIDController      | Discrete closed-loop controller       | Simulated or physical plant       |
| XCP                | Calibration and measurement           | Supported transport               |

Every example shall contain:

```
ExampleName/
├── Makefile
├── README.md
├── src/
├── include/
└── tests/
```

Every README shall document the example's purpose, supported boards, required hardware, wiring, build commands, expected behavior and verification procedure.

Hardware examples shall explicitly distinguish between onboard peripherals and peripherals requiring external transceivers or other components.

## **15. Build artifacts**

Each successful build shall produce an organized artifact directory:

```
build/
└── NUCLEO-G474RE/
    └── gcc/
        └── debug/
            ├── Heartbeat.elf
            ├── Heartbeat.hex
            ├── Heartbeat.bin
            ├── Heartbeat.map
            ├── Heartbeat.lst
            ├── Heartbeat.sym
            ├── Heartbeat.size
            ├── build-info.json
            ├── compile_commands.json
            └── obj/
```

Build directories shall additionally distinguish configurations with different ABI, driver, RTOS, source or compiler settings, either through explicit directory names or a configuration fingerprint.

`build-info.json` shall record:

- Git commit and dirty status.
- Compiler and linker versions.
- Selected device and board.
- Effective compiler and linker flags.
- Vendor library revisions.
- Build configuration.
- Firmware checksum.
- Flash and RAM utilization.

Reproducible firmware builds shall avoid uncontrolled timestamps and absolute source paths in the generated binaries.

## **16. Formal engineering requirements**

Use the same requirements-driven engineering approach as the MPC57xx toolchain and firmware projects, with MIL-STD-498-style documentation and an ISO 26262-oriented development process.

The following are proposed initial top-level requirements.

| Requirement ID | Requirement                                                                                             |
| -------------- | ------------------------------------------------------------------------------------------------------- |
| STM32-BLD-001  | The project SHALL use GNU Make as its sole mandatory build system.                                      |
| STM32-BLD-002  | The project SHALL build without STM32CubeIDE installed.                                                 |
| STM32-BLD-003  | The project SHALL support offline compilation after dependency provisioning.                            |
| STM32-BLD-004  | All common compilation rules SHALL reside in shared Makefile includes.                                  |
| STM32-BLD-005  | The build system SHALL support parallel compilation.                                                    |
| STM32-BLD-006  | The build system SHALL detect changes to source files, headers, linker scripts and build configuration. |
| STM32-BLD-007  | The build system SHALL reject unsupported configurations.                                               |
| STM32-TC-001   | The project SHALL support the system-installed ARM GNU toolchain.                                       |
| STM32-TC-002   | The project SHALL support a documented LLVM/Clang configuration.                                        |
| STM32-DEV-001  | Device selection SHALL uniquely identify the target MCU.                                                |
| STM32-DEV-002  | Architecture, family, device and board configurations SHALL be maintained separately.                   |
| STM32-DEV-003  | Device configuration SHALL be traceable to manufacturer documentation.                                  |
| STM32-DEV-004  | Linker scripts SHALL accurately represent the selected device's configured memory regions.              |
| STM32-DEP-001  | Third-party software dependencies SHALL be version-pinned.                                              |
| STM32-DEP-002  | Third-party software SHALL retain applicable licensing information.                                     |
| STM32-DRV-001  | The environment SHALL support CMSIS-based bare-metal development.                                       |
| STM32-DRV-002  | The environment SHALL support STM32 HAL development.                                                    |
| STM32-DRV-003  | The environment SHALL support STM32 LL development.                                                     |
| STM32-RTOS-001 | The environment SHALL support FreeRTOS as an optional dependency.                                       |
| STM32-RTOS-002 | FreeRTOS port selection SHALL correspond to the selected target architecture.                           |
| STM32-PRG-001  | Every flashable example SHALL implement a `make flash` target.                                          |
| STM32-PRG-002  | Programming operations SHALL verify programmed firmware.                                                |
| STM32-PRG-003  | Programming operations SHALL reject detectable target mismatches.                                       |
| STM32-PRG-004  | Destructive programming operations SHALL require explicit invocation.                                   |
| STM32-DBG-001  | The environment SHALL support source-level GDB debugging.                                               |
| STM32-DBG-002  | Debugging SHALL NOT require proprietary IDE project metadata.                                           |
| STM32-IMP-001  | The environment SHALL support migration of STM32CubeIDE projects.                                       |
| STM32-IMP-002  | Project migration SHALL preserve the original project.                                                  |
| STM32-IMP-003  | Unsupported migration settings SHALL be reported.                                                       |
| STM32-ART-001  | Every successful firmware build SHALL produce ELF, HEX and BIN artifacts.                               |
| STM32-ART-002  | Every firmware build SHALL produce a linker map and build provenance record.                            |
| STM32-TST-001  | Every supported example SHALL have a documented verification procedure.                                 |
| STM32-TST-002  | Automated tests SHALL distinguish hardware tests from host tests.                                       |
| STM32-TST-003  | Hardware verification SHALL NOT be reported as passed unless executed on hardware.                      |
| STM32-DOC-001  | Every example SHALL contain a standalone README.                                                        |
| STM32-DOC-002  | Newly implemented hardware-specific behavior SHALL reference applicable manufacturer documentation.     |
| STM32-DOC-003  | Requirements-driven code SHALL include applicable requirement identifiers.                              |
| STM32-PKG-001  | The development environment SHALL support Debian packaging.                                             |
| STM32-PKG-002  | Package installation SHALL NOT require STM32CubeIDE.                                                    |
| STM32-CI-001   | Continuous integration SHALL build all declared supported example configurations.                       |

These requirements establish engineering discipline and traceability. They do not independently establish ISO 26262 compliance, ASIL-D suitability or tool qualification.

## **17. Test and verification plan**

### **Automated test categories**

| Test category          | Verification                                                   |
| ---------------------- | -------------------------------------------------------------- |
| Build                  | All supported examples compile and link                        |
| Incremental build      | Only affected objects are rebuilt                              |
| Parallel build         | Repeated `make -j` operations succeed                          |
| Configuration          | Changing MCU, compiler or ABI invalidates incompatible objects |
| Negative configuration | Unsupported MCUs, boards and peripherals fail correctly        |
| Linker                 | Flash, RAM, stack and heap regions are valid                   |
| Startup                | Reset handler, vector table, `.data` and `.bss` initialization |
| ABI                    | Floating-point calling conventions are compatible              |
| Reproducibility        | Identical controlled inputs produce identical firmware         |
| Dependency             | Missing or modified vendor dependencies are detected           |
| Migration              | Original project configurations are preserved                  |
| Packaging              | Installation, upgrade, removal and permissions                 |
| Unit testing           | Hardware-independent application logic                         |
| Programming            | Flash verification and device mismatch detection               |
| Debugging              | Breakpoints, stepping, reset and register access               |
| Hardware               | Actual peripheral functionality                                |
| Timing                 | Measured execution frequency and jitter                        |
| Regression             | Previously supported configurations continue working           |

### **Initial build test matrix**

Initial candidate configurations for portable Blinky examples

| **Configuration**   | **F446RE** | **G474RE** |
| ------------------- | ---------- | ---------- |
| GCC / Debug / HAL   |            |            |
| GCC / Release / HAL |            |            |
| GCC / Debug / LL    |            |            |
| GCC / Release / LL  |            |            |
| GCC / CMSIS         |            |            |
| GCC / FreeRTOS      |            |            |
| Clang / HAL         |            |            |
| Clang / LL          |            |            |
| Clang / CMSIS       |            |            |
| Clang / FreeRTOS    |            |            |

Planned verification, not yet executed

### **Hardware verification**

A hardware test fixture should eventually support USB-connected ST-LINK probes, serial interfaces, SocketCAN devices, GPIO loopback connections and oscilloscope-based timing measurements.

This would allow reuse of the same general hardware verification principles as the MPC5744P projects.

For example:

```
make test-hw \
    BOARD=NUCLEO-G474RE \
    PROBE_SERIAL=003A002F12345678 \
    SERIAL_PORT=/dev/ttyACM0 \
    CAN_INTERFACE=can0
```

Test results shall be recorded in JSON, CSV and JUnit XML formats where applicable.

## **18. Debian packaging**

The common development infrastructure should be installable system-wide, allowing independent firmware repositories to reuse it without copying Makefile logic.

Proposed package name:

```
stm32-make
```

Proposed installed layout:

```
/usr/bin/stm32-new
/usr/bin/stm32-import
/usr/bin/stm32-list
/usr/bin/stm32-doctor
/usr/bin/stm32-monitor

/usr/share/stm32-make/make/
/usr/share/stm32-make/architectures/
/usr/share/stm32-make/devices/
/usr/share/stm32-make/boards/
/usr/share/stm32-make/templates/
/usr/share/doc/stm32-make/
```

Vendor libraries shall be packaged separately where appropriate, or provisioned into a documented user-managed dependency directory. Redistribution rights shall be checked component by component.

### **Installed development workflow**

```
sudo apt install ./stm32-make.deb
```

Create a new project:

```
stm32-new \
    --name MyController \
    --board NUCLEO-G474RE \
    --driver hal \
    --rtos freertos
```

Build and program:

```
cd MyController

make
make flash
make monitor
```

The generated project Makefile could be as simple as:

```
TARGET := MyController

BOARD := NUCLEO-G474RE
DRIVER := hal
RTOS := freertos

SOURCES := src/main.c

include /usr/share/stm32-make/make/stm32.mk
```

The package shall follow your existing Git-based artifact naming convention:

```
stm32-make~git20261210.0123456789ab.deb
```

For a dirty working tree:

```
stm32-make~git20261210.0123456789ab.dirty.deb
```

A tagged build may include the tag. Debian's internal package version shall separately conform to Debian versioning rules.

A custom compiler should not be bundled into this package. The build environment shall reuse the system compiler, debugger and programmer installations.

## **19. Cursor implementation plan**

The following phases shall be executed in order. Each phase shall conclude with a documented verification result and atomic commits before proceeding.

Implementation dependency sequence

## **Implementation checklist**

0 of 48 tasks completed

# **0%**

**Phase 0: Engineering baseline**

0/6

Inventory the existing STM32 projects and development environment.

Inspect the MPC5744P Makefile infrastructure for reusable design patterns.

Inspect existing .cursor/rules/ and adopt applicable engineering rules.

Obtain official device documentation and establish stm32_references/.

Establish requirements, architecture and verification documents.

Pin initial STM32Cube and toolchain versions.

**Phase 1: Minimum viable build**

0/6

Implement a standalone NUCLEO-G474RE firmware build.

Reuse official startup assembly and CMSIS system initialization.

Create a validated linker script.

Implement register-level LED blinking.

Produce ELF, HEX, BIN, MAP and disassembly artifacts.

Verify compilation without STM32CubeIDE.

**Phase 2: Common Makefile infrastructure**

0/6

Separate architecture, family, device and board definitions.

Implement shared compilation and linking rules.

Implement automatic dependency generation.

Add debug and release configurations.

Add configuration-sensitive build directories.

Add NUCLEO-F446RE support without duplicating common rules.

**Phase 3: Programming and debugging**

0/6

Implement OpenOCD programming backend.

Implement STM32CubeProgrammer backend.

Implement explicit probe selection and target validation.

Implement GDB server and debugging commands.

Implement serial monitoring.

Physically verify programming, reset and debugging.

**Phase 4: Vendor drivers and FreeRTOS**

0/6

Integrate pinned STM32Cube HAL and LL libraries.

Implement per-application driver selection.

Integrate upstream FreeRTOS kernel ports.

Implement static allocation and tickless configurations.

Create reference peripheral and RTOS examples.

Verify interrupt and timer ownership.

**Phase 5: Migration and verification**

0/6

Implement STM32CubeIDE project importer.

Preserve and compare original build configurations.

Implement build matrix tests.

Implement negative configuration tests.

Implement host unit tests and hardware test runners.

Create CI configuration and machine-readable test reports.

**Phase 6: Debian packaging**

0/6

Implement stm32-new, stm32-list and stm32-doctor.

Create project and application templates.

Implement Debian package construction.

Verify package licensing and dependency declarations.

Test installation, upgrade and removal on a clean system.

Build and flash an independent project using the installed package.

**Phase 7: Architecture expansion**

0/6

Validate LLVM/Clang compilation and runtime compatibility.

Add Cortex-M0, M0+ and M3 configurations.

Add Cortex-M7 support and cache-aware startup.

Add Cortex-M33 and TrustZone configurations.

Add dual-core device support with explicit core selection.

Extend the verified device and board support matrix.

&#x20;Copy implementation checklist as Markdown

## **20. Engineering instructions for Cursor**

Cursor shall inspect and follow all existing project rules before modifying source code.

### **Engineering documentation**

The following documentation shall be developed and maintained:

| Document                            | MIL-STD-498 equivalent |
| ----------------------------------- | ---------------------- |
| Software Development Plan           | SDP                    |
| Software Requirements Specification | SRS                    |
| Software Design Description         | SDD                    |
| Interface Design Description        | IDD                    |
| Software Test Plan                  | STP                    |
| Software Test Description           | STD                    |
| Software Test Report                | STR                    |
| Software Version Description        | SVD                    |
| Requirements Traceability Matrix    | RTM                    |

These documents shall be maintained as version-controlled Markdown files.

### **Source code documentation**

All newly implemented functions and substantive hardware-specific code shall follow upstream commenting conventions.

For example:

```
/*
 * Initialize the configured peripheral clock
 * before accessing peripheral registers.
 *
 * [Req: STM32-DEV-003]
 * [Reference: stm32_references/reference_manuals/
 * RM0440.pdf, applicable RCC section]
 */
```

Cursor shall replace illustrative references with verified document identifiers, paths and page or section numbers.

References shall identify the manufacturer's document part number wherever available.

Cursor shall not fabricate requirements traceability, register definitions, documentation references or verification results.

### **Git commit policy**

All existing ISO 26262-oriented commit message templates shall be followed.

Every commit shall be atomic, independently reviewable and associated with the applicable requirements and reference material.

An illustrative commit message:

```
stm32: add STM32G474RE device configuration

Purpose:
Introduce device-specific build configuration,
startup code selection and memory layout.

Req:
STM32-DEV-001
STM32-DEV-002
STM32-DEV-004

Reference:
<Verified datasheet part number and section>
<Verified reference manual part number and section>

Verification:
GCC debug build: PASS
GCC release build: PASS
Physical hardware: NOT RUN

Safety impact:
Incorrect memory configuration may prevent
firmware startup or corrupt memory.

Tokens:
<Estimated token usage>
```

The actual commit structure shall follow the existing project template rather than replacing it with this illustrative format.

### **Definition of done**

The initial project shall be considered complete when a clean Linux installation without STM32CubeIDE or STM32CubeMX can execute:

```
sudo apt install ./stm32-make.deb

stm32-new \
    --name Blinky \
    --board NUCLEO-G474RE

cd Blinky

make doctor
make -j$(nproc)
make flash
make debug
```

The resulting firmware must be verified on physical hardware.

## **21. Estimated implementation effort**

These are planning estimates for engineering and agent-assisted development, not measured execution times.

Estimated engineering effort

Minimum viable Makefile build

4–8 h

Shared build infrastructure

8–16 h

Flashing and debugging

4–12 h

HAL, LL and FreeRTOS

8–16 h

CubeIDE project importer

8–24 h

Testing and CI

8–24 h

Debian packaging

4–8 h

LLVM integration

8–24 h

Core development environment

# **52–132 h**

Full native CubeMX replacement

# **Separate project**

The estimates exclude comprehensive STM32 portfolio coverage, formal tool qualification, complete device-database development and full hardware qualification.

## **22. Recommended final direction**

Rather than creating just another STM32 example repository, I would divide this into two repositories.

**stm32-make**

Reusable development infrastructure

- Shared Makefiles
- Device database
- Board database
- Programming tools
- Project importer
- Project generator
- Debian package

**STM32-Examples**

Reference firmware and verification

- Bare-metal examples
- HAL and LL examples
- FreeRTOS examples
- Controls applications
- Peripheral benchmarks
- Hardware regression tests

This would give you an extensible STM32 development SDK rather than a collection of individually maintained Makefile projects. It also creates a reusable architecture that could eventually accommodate STM32, MPC57xx and other embedded processor families under consistent engineering practices.

The initial board selection, GCC-first implementation, OpenOCD default and repository separation are proposed design decisions. I have not inspected the local MPC5744P repository or executed any STM32 firmware builds for this proposal. Cursor's first phase shall reconcile these decisions with your existing infrastructure.

The ultimate goal is that **Cursor is the software engineering interface, GNU Make is the build interface, and the physical hardware is the verification authority.** No proprietary IDE is required.
--
# **Cursor Plan Addendum: STM32CubeIDE Decomposition**

## **1. Revised project objective**

The project SHALL use **STM32CubeIDE as the upstream software distribution**, extracting and reorganizing its useful components into a rational, top-level, Makefile-driven development environment.

The objective is not to recreate the STM32 development ecosystem from independently downloaded components. STMicroelectronics has already assembled the necessary tools, configurations, libraries and device support.

The objective is to eliminate the Eclipse dependency and its convoluted directory structure while retaining the underlying engineering functionality.

STM32CubeIDE shall effectively become an upstream vendor dependency, much like a vendor SDK.

### **Architectural changes to the previous proposal**

| Component          | Previous proposal              | Revised proposal                                            |
| ------------------ | ------------------------------ | ----------------------------------------------------------- |
| Compiler           | System-installed GCC           | STM32CubeIDE-distributed GCC                                |
| LLVM               | Independently installed        | Extract ST-distributed toolchain if available               |
| Debugger           | System GDB                     | STM32CubeIDE-distributed GDB                                |
| Programmer         | OpenOCD primary                | ST-distributed CubeProgrammer primary                       |
| Debug server       | OpenOCD primary                | ST-LINK GDB server primary                                  |
| Device database    | Independently assembled        | Extract from STM32CubeIDE and associated packages           |
| Linker scripts     | Independently maintained       | Extract and organize existing ST linker scripts             |
| Startup code       | STM32Cube packages             | Extract and organize existing ST startup code               |
| Firmware libraries | Independently downloaded       | Reuse installed STM32Cube firmware repositories             |
| Eclipse            | Eliminate                      | Isolate within original upstream directory                  |
| Licensing          | Dependency-level documentation | Explicit license preservation for every extracted component |
| Build system       | GNU Make                       | GNU Make                                                    |

ST's documentation confirms that STM32CubeIDE already integrates STM32CubeProgrammer's command-line interface and the ST-LINK GDB server. Its compiler toolchains and other external tools are distributed through its plugin infrastructure.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://dev.st.com\&sz=32)

STM32CubeIDE 2.3.0 documentation+2



There is no technical reason that standalone executables must remain buried within version-specific Eclipse plugin paths, provided their runtime dependencies and applicable license conditions are preserved.

## **2. Proposed repository organization**

The original STM32CubeIDE distribution SHALL remain intact. Extracted components SHALL reside outside the IDE directory at the repository root.

```
STM32/
├── LICENSE
├── README.md
├── AGENTS.md
├── Makefile
├── .gitignore
│
├── STM32Cube-IDE/
│   ├── LICENSE
│   ├── plugins/
│   ├── features/
│   ├── configuration/
│   └── ... original distribution ...
│
├── toolchains/
│   ├── gcc/
│   │   ├── LICENSE
│   │   ├── bin/
│   │   ├── include/
│   │   ├── lib/
│   │   ├── libexec/
│   │   ├── share/
│   │   └── arm-none-eabi/
│   └── clang/
│       └── LICENSE
│
├── tools/
│   ├── STM32CubeProgrammer/
│   │   ├── LICENSE
│   │   ├── bin/
│   │   ├── lib/
│   │   └── ... runtime resources ...
│   ├── ST-LINK_gdbserver/
│   │   ├── LICENSE
│   │   ├── bin/
│   │   └── lib/
│   ├── ST-LINK_server/
│   │   └── LICENSE
│   ├── OpenOCD/
│   │   ├── LICENSE
│   │   ├── bin/
│   │   └── scripts/
│   └── CubeMX/
│       └── LICENSE
│
├── devices/
│   ├── LICENSE
│   ├── STM32F0/
│   ├── STM32F1/
│   ├── STM32F2/
│   ├── STM32F3/
│   ├── STM32F4/
│   ├── STM32F7/
│   ├── STM32G0/
│   ├── STM32G4/
│   ├── STM32H5/
│   ├── STM32H7/
│   ├── STM32L0/
│   ├── STM32L1/
│   ├── STM32L4/
│   ├── STM32L5/
│   ├── STM32U5/
│   ├── STM32N6/
│   └── ...
│
├── drivers/
│   ├── CMSIS/
│   │   └── LICENSE
│   ├── HAL/
│   │   └── LICENSE
│   ├── LL/
│   │   └── LICENSE
│   └── BSP/
│       └── LICENSE
│
├── middleware/
│   ├── FreeRTOS/
│   │   └── LICENSE
│   ├── USB/
│   │   └── LICENSE
│   ├── LwIP/
│   │   └── LICENSE
│   └── FatFs/
│       └── LICENSE
│
├── startup/
│   ├── LICENSE
│   └── ...
├── linker/
│   ├── LICENSE
│   └── ...
├── svd/
│   ├── LICENSE
│   └── ...
├── boards/
│   ├── LICENSE
│   └── ...
├── templates/
│   ├── LICENSE
│   └── ...
│
├── make/
├── scripts/
├── examples/
├── tests/
├── reqs/
├── docs/
├── debian/
├── stm32_references/
│
├── licenses/
│   ├── STMicroelectronics/
│   ├── GNU/
│   ├── ARM/
│   ├── Apache/
│   ├── BSD/
│   └── MIT/
│
└── manifests/
    ├── upstream.json
    ├── components.tsv
    ├── files.tsv
    ├── licenses.tsv
    ├── dependencies.tsv
    ├── checksums.sha256
    └── redistribution.tsv
```

This is the proposed destination hierarchy. Cursor SHALL determine which components actually exist in the supplied STM32CubeIDE installation, rather than assuming every component is bundled.

Mixed-license directories SHALL contain a license index and component-specific license files instead of incorrectly applying one license to everything.

## **3. Decomposition architecture**

**No normal firmware development operation shall require Eclipse, Java, OSGi or the Eclipse plugin loader.**

Components that genuinely require Java, such as certain configuration tools, may remain available as optional standalone utilities, but shall not be dependencies of the build, flash or debug workflow.

## **4. STM32CubeIDE component inventory**

Cursor SHALL recursively analyze the entire STM32CubeIDE installation before performing any extraction.

This includes:

- Eclipse plugins and features.
- JAR archives.
- Native executables and shared libraries.
- Compiler runtime libraries.
- Device configuration databases.
- XML and JSON hardware descriptions.
- SVD files.
- Linker scripts and startup assembly.
- Code generation templates.
- Flash algorithms and external loaders.
- Debug configurations.
- Documentation.
- License and copyright files.
- Installed STM32Cube firmware repositories.

### **Component disposition**

Every discovered component SHALL be classified.

| Classification                     | Disposition                           |
| ---------------------------------- | ------------------------------------- |
| Standalone executable              | Extract with runtime dependencies     |
| Compiler toolchain                 | Extract complete distribution         |
| Firmware source code               | Organize by family and function       |
| Device metadata                    | Organize by device                    |
| Configuration data                 | Preserve and organize                 |
| Documentation                      | Preserve                              |
| License                            | Preserve and associate with component |
| Eclipse-specific UI                | Leave in upstream directory           |
| Eclipse-specific build integration | Replace with Makefile functionality   |
| Java-dependent configuration tool  | Evaluate standalone usability         |
| Unknown component                  | Document and investigate              |
| Restricted redistribution          | Local extraction only, pending review |

Nothing shall be silently discarded.

## **5. Deconstructing the Eclipse plugin directory**

STM32CubeIDE uses long, version-dependent plugin names such as:

```
plugins/
└── com.st.stm32cube.ide.mcu.externaltools.
    gnu-tools-for-stm32.12.3.rel1.linux64_
    1.0.100.202403111256/
    └── tools/
        ├── bin/
        ├── lib/
        ├── libexec/
        ├── share/
        └── arm-none-eabi/
```

Similar structures exist for the ST-LINK GDB server and other external tools.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://docs.rtems.org\&sz=32)

docs.rtems.org+1



The GNU toolchain above should become:

```
toolchains/gcc/12.3.rel1/
├── LICENSE
├── ORIGIN.json
├── bin/
├── lib/
├── libexec/
├── share/
└── arm-none-eabi/
```

Cursor SHALL NOT simply copy executables from `bin/`. The entire relocatable compiler toolchain must be preserved, including compiler internals, multilib configurations, target libraries and license notices.

### **Proposed extraction mapping**

| Original plugin pattern or component | Destination                  |
| ------------------------------------ | ---------------------------- |
| `*gnu-tools-for-stm32*`              | `toolchains/gcc/`            |
| ST LLVM/Clang toolchain              | `toolchains/clang/`          |
| `*stlink-gdb-server*`                | `tools/ST-LINK_gdbserver/`   |
| STM32CubeProgrammer resources        | `tools/STM32CubeProgrammer/` |
| ST-LINK server resources             | `tools/ST-LINK_server/`      |
| OpenOCD resources                    | `tools/OpenOCD/`             |
| MCU configuration resources          | `devices/`                   |
| Peripheral register definitions      | `svd/`                       |
| Linker script resources              | `linker/`                    |
| Startup assembly resources           | `startup/`                   |
| Project templates                    | `templates/`                 |
| Flash algorithms                     | `tools/STM32CubeProgrammer/` |
| Development board metadata           | `boards/`                    |
| Eclipse CDT and UI plugins           | Remain upstream              |

These patterns are discovery hints, not an exhaustive or verified plugin inventory. Cursor SHALL identify exact plugin names from the actual installed version.

## **6. Mandatory license preservation**

This is a first-class project requirement, not a documentation task to be completed afterward.

ST publishes both the overarching STM32CubeIDE Software License Agreement, SLA0048, and version-specific additional license terms identifying third-party components.

- [STM32CubeIDE Software License Agreement SLA0048](https://dev.st.com/stm32cube-docs/stm32cubeide/2.3.0/en/docs/markup/SLAA48/SLA0048_STM32CubeIDE.html?utm_source=chatgpt.com)
- STM32CubeIDE 2.3.0 Additional License Terms
- [STM32CubeIDE official distribution](https://www.st.com/en/development-tools/stm32cubeide.html?utm_source=chatgpt.com)

SLA0048 provides conditional redistribution permissions, including preservation of notices, restrictions on applicable ST-specific software usage and protection of separately licensed components. Third-party and open-source components retain their respective licenses.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://dev.st.com\&sz=32)

STM32CubeIDE 2.3.0 documentation+1



### **License requirements**

| Requirement   | Description                                                                               |
| ------------- | ----------------------------------------------------------------------------------------- |
| STM32-LIC-001 | Every extracted component SHALL retain its original license.                              |
| STM32-LIC-002 | Every extracted component root directory SHALL contain a `LICENSE` file.                  |
| STM32-LIC-003 | STMicroelectronics-specific code SHALL include its applicable STMicroelectronics license. |
| STM32-LIC-004 | Original copyright notices SHALL be preserved verbatim.                                   |
| STM32-LIC-005 | Original license documents SHALL NOT be replaced with summaries.                          |
| STM32-LIC-006 | Third-party components SHALL retain their respective licenses.                            |
| STM32-LIC-007 | Nested components with different licenses SHALL retain separate license files.            |
| STM32-LIC-008 | All applicable `NOTICE`, `COPYING`, `COPYRIGHT` and attribution files SHALL be preserved. |
| STM32-LIC-009 | Every extracted file SHALL be traceable to its upstream source and applicable license.    |
| STM32-LIC-010 | Components with unidentified licenses SHALL be reported and excluded from redistribution. |
| STM32-LIC-011 | Debian packages SHALL preserve all applicable licensing information.                      |
| STM32-LIC-012 | The root project license SHALL NOT implicitly relicense vendor components.                |
| STM32-LIC-013 | Source availability obligations for redistributed binaries SHALL be satisfied.            |
| STM32-LIC-014 | License verification SHALL be an automated release gate.                                  |

### **STMicroelectronics-specific directories**

For example:

```
tools/ST-LINK_gdbserver/
├── LICENSE
├── COPYRIGHT
├── ORIGIN.json
├── LICENSES/
│   ├── SLA0048.txt
│   └── ... third-party licenses ...
├── bin/
└── lib/
```

And for device-specific firmware:

```
drivers/HAL/STM32G4/
├── LICENSE
├── ORIGIN.json
├── Inc/
└── Src/
```

The applicable license for ST-LINK utilities may differ from the applicable license for STM32 HAL drivers.

**Do not assign SLA0048 indiscriminately to all STMicroelectronics code.** Cursor SHALL determine the applicable license from the original source distribution and associated documentation.

### **Expected licensing classifications**

| Component           | License to investigate and preserve         |
| ------------------- | ------------------------------------------- |
| GCC                 | GPL and applicable runtime exceptions       |
| GNU Binutils        | Applicable GPL terms                        |
| GDB                 | Applicable GPL terms                        |
| Newlib              | Multiple component-specific licenses        |
| LLVM/Clang          | Apache 2.0 with LLVM exceptions             |
| OpenOCD             | GPL and component-specific terms            |
| CMSIS               | Applicable ARM CMSIS license                |
| STM32 HAL           | Family/package-specific license             |
| STM32 LL            | Family/package-specific license             |
| FreeRTOS            | Version-specific kernel license             |
| LwIP                | BSD license                                 |
| FatFs               | Applicable FatFs license                    |
| STM32CubeProgrammer | Applicable ST license and third-party terms |
| ST-LINK GDB server  | Applicable ST license and third-party terms |
| ST device databases | Applicable ST license                       |
| Eclipse             | EPL and plugin-specific licenses            |

This table SHALL serve as an investigation checklist, not as authoritative licensing assignments.

## **7. File-level provenance**

Every extracted file SHALL be traceable to its original location.

Each component directory shall include an `ORIGIN.json` manifest.

```
{
  "component": "ST-LINK_gdbserver",
  "vendor": "STMicroelectronics",
  "upstream": "STM32CubeIDE",
  "upstream_version": null,
  "component_version": null,
  "original_path": null,
  "destination_path": "tools/ST-LINK_gdbserver",
  "license_files": [
    "LICENSE"
  ],
  "license_status": "pending-verification",
  "redistribution_status": "pending-review",
  "modified": false,
  "sha256_manifest": "checksums.sha256"
}
```

The extraction utility SHALL populate this manifest from actual discovered data. Unverified fields SHALL remain explicitly unknown rather than being fabricated.

### **Component inventory**

`manifests/components.tsv`:

```
component	version	vendor	source	destination	license	status
```

### **File inventory**

`manifests/files.tsv`:

```
source_path	destination_path	sha256	component	license
```

### **License inventory**

`manifests/licenses.tsv`:

```
component	license_id	license_path	source_path	verified
```

### **Redistribution inventory**

`manifests/redistribution.tsv`:

```
component	status	obligations	evidence
```

Generate an SPDX or CycloneDX software bill of materials from these manifests.

## **8. Automated extraction utilities**

Implement the following utilities under `scripts/`:

| Script            | Function                                      |
| ----------------- | --------------------------------------------- |
| `inventory.py`    | Recursively inventory STM32CubeIDE            |
| `classify.py`     | Classify discovered components                |
| `extract.py`      | Extract components into top-level directories |
| `licenses.py`     | Discover and associate licensing information  |
| `dependencies.py` | Identify runtime dependencies                 |
| `relocate.py`     | Validate and configure relocated tools        |
| `verify.py`       | Compare extracted files with upstream         |
| `sbom.py`         | Generate software bill of materials           |
| `compare.py`      | Compare two STM32CubeIDE releases             |
| `report.py`       | Generate extraction and compliance reports    |

Python standard-library functionality should be preferred for archive handling, XML parsing, hashing and filesystem operations.

The extraction process SHALL be deterministic and idempotent.

### **Makefile targets**

```
make inventory
make classify
make extract
make licenses
make verify-extraction
make verify-tools
make verify-licenses
make sbom
make report
```

A complete extraction:

```
make extract \
    CUBEIDE_ROOT=./STM32Cube-IDE
```

An extraction preview:

```
make extract-dry-run
```

Comparison against another release:

```
make compare \
    OLD_CUBEIDE=/opt/st/stm32cubeide_old \
    NEW_CUBEIDE=/opt/st/stm32cubeide_new
```

The original installation SHALL remain unmodified throughout this process.

## **9. Relocation and runtime dependency analysis**

Extracting tools from Eclipse is not sufficient. They must continue to function correctly after relocation.

Cursor SHALL investigate:

- ELF `RPATH` and `RUNPATH`.
- Relative library locations.
- Shared library dependencies.
- Symbolic links.
- Executable permissions.
- Compiler search paths.
- GDB Python dependencies.
- Compiler sysroot configuration.
- Flash loader search paths.
- ST device database lookup paths.
- Hardcoded installation paths.
- USB permissions and udev rules.
- Environment variables.
- Java and OSGi dependencies.

### **Linux diagnostic utilities**

```
file <executable>

readelf -d <executable>

objdump -p <executable>

lddtree <executable>

strace -f -e trace=file <executable>
```

For GCC:

```
arm-none-eabi-gcc --version

arm-none-eabi-gcc -print-search-dirs

arm-none-eabi-gcc -print-sysroot

arm-none-eabi-gcc -print-multi-lib

arm-none-eabi-gcc -print-libgcc-file-name
```

Use wrapper scripts or documented environment variables where necessary. Avoid modifying upstream binaries. Any unavoidable binary modification must receive a separate technical and license review.

## **10. STM32CubeIDE device database extraction**

This could be one of the most valuable parts of the project beyond the Makefile system itself.

Cursor SHALL investigate extracting the device metadata available in STM32CubeIDE and any locally installed associated STM32Cube packages.

Normalize the available information into the following structure:

```
devices/
└── STM32G4/
    └── STM32G474RET6/
        ├── LICENSE
        ├── ORIGIN.json
        ├── device.toml
        ├── device.mk
        ├── memory.tsv
        ├── peripherals.tsv
        ├── interrupts.tsv
        ├── pins.tsv
        ├── alternate-functions.tsv
        ├── dma.tsv
        └── README.md
```

### **Target metadata**

| Data                   | Purpose                           |
| ---------------------- | --------------------------------- |
| MCU part number        | Exact target selection            |
| Processor architecture | Compiler flags                    |
| CPU core               | Explicit core selection           |
| Flash regions          | Linker generation                 |
| RAM regions            | Linker generation                 |
| FPU                    | ABI selection                     |
| Package                | Physical pin availability         |
| Peripheral instances   | Application capability validation |
| GPIO pins              | Pin configuration                 |
| Alternate functions    | Peripheral routing                |
| Interrupt vectors      | Startup configuration             |
| DMA requests           | DMA configuration                 |
| Clock sources          | Clock configuration               |
| SVD resources          | Debugger register inspection      |
| Flash loaders          | Programming support               |
| Device identifiers     | Target verification               |
| Debug interface        | Programmer configuration          |

Metadata missing from the installation SHALL be identified as missing. It must not be inferred from a similar processor without supporting manufacturer documentation.

This device database could eventually provide the foundation for a text-based alternative to STM32CubeMX.

## **11. Updated Makefile toolchain integration**

All builds SHALL default to the toolchain extracted from STM32CubeIDE.

Example shared `make/toolchain.mk`:

```
STM32_ROOT ?= $(abspath $(dir $(lastword \
    $(MAKEFILE_LIST)))/..)

include $(STM32_ROOT)/make/generated/tool-versions.mk

GCC_ROOT := $(STM32_ROOT)/toolchains/gcc/$(GCC_VERSION)

CROSS_COMPILE := $(GCC_ROOT)/bin/arm-none-eabi-

CC      := $(CROSS_COMPILE)gcc
CXX     := $(CROSS_COMPILE)g++
AS      := $(CROSS_COMPILE)as
AR      := $(CROSS_COMPILE)ar
LD      := $(CROSS_COMPILE)ld
GDB     := $(CROSS_COMPILE)gdb
SIZE    := $(CROSS_COMPILE)size
OBJCOPY := $(CROSS_COMPILE)objcopy
OBJDUMP := $(CROSS_COMPILE)objdump
READELF := $(CROSS_COMPILE)readelf
```

The generated version configuration SHALL be derived from the upstream inventory.

The compiler driver, rather than direct invocation of `ld`, should perform normal firmware linking to ensure correct runtime and multilib selection.

No version-dependent Eclipse plugin paths SHALL appear in application Makefiles.

### **ST programming tools**

```
PROGRAMMER_ROOT := $(STM32_ROOT)/tools/STM32CubeProgrammer

PROGRAMMER := $(PROGRAMMER_ROOT)/bin/STM32_Programmer_CLI

GDBSERVER_ROOT := $(STM32_ROOT)/tools/ST-LINK_gdbserver

GDBSERVER := $(GDBSERVER_ROOT)/bin/ST-LINK_gdbserver
```

These paths illustrate the desired layout. Extraction and relocation tests shall establish the actual paths and any necessary wrappers.

The resulting application workflow remains:

```
make
make flash
make debug
make monitor
```

## **12. Updating the upstream STM32CubeIDE version**

Updating STM32CubeIDE SHALL NOT require manually reorganizing its plugin directory again.

```
make upstream-import CUBEIDE_ROOT=/opt/st/stm32cubeide
make inventory
make extract
make verify-extraction
make verify-tools
make verify-licenses
make test
```

The update report SHALL identify:

- Added and removed components.
- Updated compiler and debugger versions.
- Newly supported STM32 devices.
- Changes to linker scripts and startup files.
- Device database changes.
- Changed license terms.
- New third-party dependencies.
- Changed executable checksums.
- Previously supported functionality that no longer passes verification.

Multiple compiler versions SHALL be supported when required for reproducible historical firmware builds.

## **13. Additional formal requirements**

| Requirement ID     | Requirement                                                                    |
| ------------------ | ------------------------------------------------------------------------------ |
| STM32-UPSTREAM-001 | STM32CubeIDE SHALL be the primary upstream tool distribution.                  |
| STM32-UPSTREAM-002 | The original upstream distribution SHALL remain unmodified.                    |
| STM32-UPSTREAM-003 | Extracted components SHALL reside outside the original IDE directory.          |
| STM32-UPSTREAM-004 | Every extracted component SHALL retain upstream version information.           |
| STM32-EXT-001      | The extraction process SHALL be automated.                                     |
| STM32-EXT-002      | The extraction process SHALL be deterministic.                                 |
| STM32-EXT-003      | Repeated extraction SHALL produce equivalent results from identical inputs.    |
| STM32-EXT-004      | Extracted files SHALL retain upstream checksums unless explicitly modified.    |
| STM32-EXT-005      | Modifications to extracted files SHALL be documented.                          |
| STM32-EXT-006      | Unclassified components SHALL be reported.                                     |
| STM32-EXT-007      | Upstream directory structure SHALL be preserved in provenance records.         |
| STM32-REL-001      | Extracted tools SHALL operate independently of Eclipse.                        |
| STM32-REL-002      | Normal build operations SHALL NOT invoke Java.                                 |
| STM32-REL-003      | Normal programming operations SHALL NOT invoke Eclipse.                        |
| STM32-REL-004      | Normal debugging operations SHALL NOT invoke Eclipse.                          |
| STM32-REL-005      | Runtime dependencies SHALL be explicitly documented.                           |
| STM32-REL-006      | Extracted tools SHALL operate when the original IDE directory is inaccessible. |
| STM32-REL-007      | Missing runtime dependencies SHALL produce descriptive errors.                 |
| STM32-DB-001       | Available device metadata SHALL be extracted and normalized.                   |
| STM32-DB-002       | Extracted device metadata SHALL retain source provenance.                      |
| STM32-DB-003       | Missing device metadata SHALL NOT be fabricated.                               |
| STM32-VER-001      | Extracted compiler versions SHALL match upstream compiler versions.            |
| STM32-VER-002      | Extracted tool functionality SHALL be verified against upstream functionality. |
| STM32-VER-003      | Upstream version changes SHALL produce a component difference report.          |

## **14. Revised Cursor implementation sequence**

## **Decomposition implementation checklist**

0 of 35 tasks completed

# **0%**

**Phase 0: Preserve upstream**

Locate STM32CubeIDE installation.

Record upstream version and checksums.

Archive all license documentation.

Establish unmodified upstream directory.

**Phase 1: Inventory**

Enumerate all files, plugins and archives.

Identify standalone tools and dependencies.

Identify device databases and firmware resources.

Associate original license documents.

**Phase 2: Extraction**

Implement deterministic extraction scripts.

Create normalized top-level directories.

Extract complete toolchain distributions.

Copy component-specific license files.

Generate file and component manifests.

**Phase 3: Relocation**

Validate compiler search paths.

Resolve shared-library dependencies.

Validate programmer and debug server execution.

Remove runtime dependencies on upstream Eclipse paths.

**Phase 4: Device organization**

Extract available MCU metadata.

Organize linker scripts and startup files.

Organize CMSIS, HAL and LL drivers.

Organize SVD files and board resources.

**Phase 5: Makefile integration**

Implement common Makefile includes.

Configure extracted compiler and debugger.

Implement flash, verify, debug and monitor targets.

Build initial hardware examples.

**Phase 6: Verification**

Compare upstream and extracted compiler behavior.

Verify every extracted component's license coverage.

Test with original IDE directory inaccessible.

Flash and debug physical STM32 hardware.

Generate SBOM and verification reports.

**Phase 7: Packaging**

Evaluate redistribution obligations.

Package original project infrastructure.

Package eligible extracted components separately.

Provide local extraction for restricted components.

Verify Debian installation and removal.

&#x20;Copy checklist for Cursor

All previously established MPC57xx-style engineering rules, requirements traceability, source comments, reference documentation and atomic commit templates remain applicable.

## **15. Git repository and distribution policy**

I would separate the extraction infrastructure from the extracted vendor payloads.

The Git repository can contain the original Makefiles, extraction utilities, manifests, documentation and application examples. Extracted proprietary binaries and vendor resources should initially be ignored by Git until their redistribution conditions have been verified.

```
/STM32Cube-IDE/
/toolchains/
/tools/vendor/
/build/
/extracted/
```

Adjust these rules to match the final directory structure and track original project-owned files separately.

The Debian packaging system should support independently installable packages:

| Package                 | Contents                                |
| ----------------------- | --------------------------------------- |
| `stm32-make`            | Common Makefiles and original utilities |
| `stm32-cube-extract`    | Upstream extraction infrastructure      |
| `stm32-toolchain-gcc`   | Eligible extracted GNU toolchain        |
| `stm32-toolchain-clang` | Eligible extracted LLVM toolchain       |
| `stm32-device-support`  | Device metadata and startup resources   |
| `stm32-drivers`         | CMSIS, HAL and LL                       |
| `stm32-programmer`      | Eligible programming tools              |
| `stm32-debugger`        | Eligible debugging tools                |
| `stm32-examples`        | Reference applications                  |

Copying a license file alone does not necessarily satisfy all redistribution obligations. Where redistribution eligibility has not been established, use local extraction from the user's own STM32CubeIDE installation instead.

## **16. Final acceptance test**

The definitive test of this project is whether STM32CubeIDE can be made completely inaccessible after extraction.

In an isolated test environment:

```
make inventory
make extract
make verify-extraction
make verify-licenses
make verify-tools
```

Temporarily isolate the original upstream directory:

```
mv STM32Cube-IDE STM32Cube-IDE.disabled
```

Then execute:

```
make list-devices
make list-boards
make doctor

cd examples/basics/Blink

make clean
make -j$(nproc)
make size
make flash
make debug
```

All of these operations SHALL succeed without the original Eclipse installation.

Restore the upstream directory after testing.

I have verified ST's distribution architecture and published licensing framework, but have not inspected your actual STM32CubeIDE installation. Exact component names, versions, license assignments and available hardware databases shall be determined by the automated inventory phase.

**The fundamental design philosophy is to treat STM32CubeIDE as a vendor SDK delivered in an inconvenient container. Preserve the engineering components, preserve the licensing, preserve the provenance, and replace Eclipse with GNU Make.**
--
Follow ALL .cursor/rules DIRECTLY. Each file created SHALL have 1! commit associated with it. Any  file edits are 1 commit at.

Commit Messages and Code Comments SHALL follow their respective templates.
