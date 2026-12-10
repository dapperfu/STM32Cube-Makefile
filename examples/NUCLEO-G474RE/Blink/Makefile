STM32_ROOT ?= ../../..

GCC_ROOT := $(STM32_ROOT)/toolchains/gcc
CROSS_COMPILE := $(GCC_ROOT)/bin/arm-none-eabi-

CC := $(CROSS_COMPILE)gcc
OBJCOPY := $(CROSS_COMPILE)objcopy
SIZE := $(CROSS_COMPILE)size

BUILD := $(STM32_ROOT)/build/NUCLEO-G474RE/gcc/debug
TARGET := Blink

MCU_FLAGS := -mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard
CFLAGS := $(MCU_FLAGS) -std=c11 -Wall -Wextra -g -O0 -ffunction-sections -fdata-sections
LDFLAGS := $(MCU_FLAGS) -Wl,--gc-sections -nostartfiles

ifeq ($(origin STARTUP), undefined)
STARTUP :=
endif
ifeq ($(origin LDSCRIPT), undefined)
LDSCRIPT :=
endif

.PHONY: all clean
all: $(BUILD)/$(TARGET).elf $(BUILD)/$(TARGET).hex $(BUILD)/$(TARGET).bin

$(BUILD)/$(TARGET).elf: src/main.c
	@test -n "$(STARTUP)" || { echo "startup assembly was not found in this STM32CubeIDE tree"; exit 1; }
	@test -f "$(STARTUP)" || { echo "startup file missing: $(STARTUP)"; exit 1; }
	@test -n "$(LDSCRIPT)" || { echo "linker script was not found in this STM32CubeIDE tree"; exit 1; }
	@test -f "$(LDSCRIPT)" || { echo "linker script missing: $(LDSCRIPT)"; exit 1; }
	@test -x "$(CC)" || { echo "extracted compiler missing: $(CC)"; exit 1; }
	mkdir -p $(BUILD)
	$(CC) $(CFLAGS) $(LDFLAGS) -T $(LDSCRIPT) $(STARTUP) src/main.c -o $@
	$(SIZE) $@

$(BUILD)/$(TARGET).hex: $(BUILD)/$(TARGET).elf
	$(OBJCOPY) -O ihex $< $@

$(BUILD)/$(TARGET).bin: $(BUILD)/$(TARGET).elf
	$(OBJCOPY) -O binary $< $@

clean:
	rm -rf $(BUILD)
