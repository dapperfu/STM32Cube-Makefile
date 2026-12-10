/*
 * Purpose: Toggle the NUCLEO-G474RE user LED on PA5 from the reset handler.
 * Rationale: The board schematic wires LD2 to PA5, so the blink needs no HAL.
 * Assumptions: Reset has enabled the GPIOA clock and called this function.
 * Constraints: This file does not provide the vector table or the linker script.
 */
void blink_main(void)
{
    volatile unsigned int *const rcc_ahb2enr = (volatile unsigned int *)0x4002104C;
    volatile unsigned int *const gpioa_moder = (volatile unsigned int *)0x48000000;
    volatile unsigned int *const gpioa_odr = (volatile unsigned int *)0x48000014;
    unsigned int delay;

    *rcc_ahb2enr |= 1u;
    *gpioa_moder = (*gpioa_moder & ~(3u << 10)) | (1u << 10);
    for (;;) {
        *gpioa_odr ^= 1u << 5;
        for (delay = 0; delay < 1000000u; delay++) {
        }
    }
}
