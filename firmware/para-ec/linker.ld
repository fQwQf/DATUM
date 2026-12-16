/* Para-EC STM32G431GBU6 Linker Script (124KB Code Flash + 4KB ECC Epoch NVRAM, 32KB SRAM, Cortex-M4F) */
MEMORY
{
    FLASH         (rx)  : ORIGIN = 0x08000000, LENGTH = 124K
    CLUSTER_NVRAM (r)   : ORIGIN = 0x0801F000, LENGTH = 4K
    SRAM          (rwx) : ORIGIN = 0x20000000, LENGTH = 32K
}

_estack = ORIGIN(SRAM) + LENGTH(SRAM);

SECTIONS
{
    .text :
    {
        KEEP(*(.isr_vector))
        *(.text*)
        *(.rodata*)
        . = ALIGN(8);
        _etext = .;
    } > FLASH

    _sidata = LOADADDR(.data);
    .data :
    {
        . = ALIGN(4);
        _sdata = .;
        *(.data*)
        . = ALIGN(4);
        _edata = .;
    } > SRAM AT> FLASH

    .bss :
    {
        . = ALIGN(4);
        _sbss = .;
        *(.bss*)
        *(COMMON)
        . = ALIGN(4);
        _ebss = .;
    } > SRAM
}
