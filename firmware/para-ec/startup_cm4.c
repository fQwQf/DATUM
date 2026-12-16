#include <stdint.h>

extern uint32_t _estack;
extern uint32_t _sidata;
extern uint32_t _sdata;
extern uint32_t _edata;
extern uint32_t _sbss;
extern uint32_t _ebss;

int ec_main(void);
void SysTick_Handler(void);

void Reset_Handler(void) {
    /* Enable Cortex-M4F CP10/CP11 FPU full access (SCB->CPACR |= 0xF << 20) */
    *(volatile uint32_t *)0xE000ED88UL |= (0xFUL << 20);

    uint32_t *src = &_sidata;
    uint32_t *dst = &_sdata;
    while (dst < &_edata) {
        *dst++ = *src++;
    }
    dst = &_sbss;
    while (dst < &_ebss) {
        *dst++ = 0U;
    }
    (void)ec_main();
    while (1) {
        __asm__ volatile ("wfi");
    }
}

static void Default_Handler(void) {
    while (1) {
        __asm__ volatile ("bkpt #0");
    }
}

__attribute__((section(".isr_vector"), used))
void (* const g_pfnVectors[16])(void) = {
    (void (*)(void))(&_estack),
    Reset_Handler,
    Default_Handler, /* NMI */
    Default_Handler, /* HardFault */
    Default_Handler, /* MemManage */
    Default_Handler, /* BusFault */
    Default_Handler, /* UsageFault */
    0, 0, 0, 0,
    Default_Handler, /* SVCall */
    Default_Handler, /* DebugMon */
    0,
    Default_Handler, /* PendSV */
    SysTick_Handler  /* 1 kHz EC Tick */
};
