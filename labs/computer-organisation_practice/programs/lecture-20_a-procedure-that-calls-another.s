        .text
main:   li   a0, 3
        li   a1, 4
        call sumsq
        li   a7, 1
        ecall
        li   a0, ' '
        li   a7, 11
        ecall
        li   a0, -5
        li   a1, 12
        call sumsq
        li   a7, 1
        ecall
        li   a7, 10
        ecall

sumsq:  addi sp, sp, -16
        sw   ra, 12(sp)
        sw   s0, 8(sp)
        sw   s1, 4(sp)
        mv   s1, a1
        call square
        mv   s0, a0
        mv   a0, s1
        call square
        add  a0, s0, a0
        lw   ra, 12(sp)
        lw   s0, 8(sp)
        lw   s1, 4(sp)
        addi sp, sp, 16
        ret

square: mul  a0, a0, a0
        ret
