# First-slice requirements

## STM32-UPSTREAM-002

The original STM32CubeIDE directory SHALL remain unmodified by inventory, classification, extraction, and license association.

## STM32-EXT-002

The extraction process SHALL be deterministic. The same upstream tree SHALL select the same destination paths.

## STM32-EXT-003

A repeated extraction of an unchanged upstream tree SHALL leave destination file contents unchanged.

## STM32-LIC-001

Every extracted component SHALL retain each license, copyright, notice, and copying file found in its upstream plugin directory. A component with no such file SHALL be recorded with license status unknown.

## STM32-REL-001

Extracted compiler, programmer, and debug-server executables SHALL be invocable without starting Eclipse.

## STM32-REL-002

Firmware compilation SHALL invoke the extracted compiler driver and SHALL NOT invoke Java.

## STM32-EX-001

Bundled firmware examples found under an Examples or Applications directory SHALL be copied to examples/, grouped by development-board name when one is present in the path, otherwise by MCU part token.
