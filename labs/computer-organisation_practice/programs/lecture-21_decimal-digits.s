        .text
main:   li   a0, 2026
        call print_dec
        li   a7, 10
        ecall

print_dec:                      # a0 = n >= 0; prints n in decimal
        addi sp, sp, -16
        sw   ra, 12(sp)
        sw   a0, 8(sp)          # n, needed after the call
        # ---- your code here: if n / 10 is not 0, print_dec(n / 10)
digit:  lw   t1, 8(sp)          # n
        li   t0, 10
        rem  t1, t1, t0         # the last digit
        addi a0, t1, '0'        # as a character
        li   a7, 11
        ecall
        lw   ra, 12(sp)
        addi sp, sp, 16
        ret
