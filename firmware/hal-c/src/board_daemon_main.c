#include "para_hal.h"
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    const int rc = para_hal_run_selftest();
    if (argc > 1 && strcmp(argv[1], "--self-test") == 0) {
        if (rc == 0) {
            para_sbu_decision_t c1, c2;
            para_sbu_evaluate(PARA_PORT_C1_UART2, 1620U, 690U, true, &c1);
            para_sbu_evaluate(PARA_PORT_C2_CAN0_FD, 690U, 1620U, true, &c2);
            printf("{\"daemon\":\"para-board-daemon\",\"arch_ptr_bits\":%zu,"
                   "\"selftest\":\"PASS\",\"c1_iomux\":\"0x%08X\",\"c2_iomux\":\"0x%08X\"}\n",
                   sizeof(void *) * 8U, c1.iomux_hiword, c2.iomux_hiword);
            return 0;
        }
        fprintf(stderr, "para-board-daemon selftest FAILED with code %d\n", rc);
        return rc;
    }

    printf("Para Board Management Daemon (RK3572 / RK3588 / CIX CD8180) — selftest=%s\n",
           (rc == 0) ? "OK" : "FAIL");
    return rc;
}
