        .data
calls:  .word 0
args:   .word 5, 10, 12, 13
        .text
main:   la   s0, args
        li   s1, 4
next:   lw   a0, 0(s0)
        call fact
        li   a7, 1
        ecall
        li   a0, '\n'
        li   a7, 11
        ecall
        addi s0, s0, 4
        addi s1, s1, -1
        bnez s1, next
        li   a0, 20
        call fib
        li   a7, 1
        ecall
        li   a0, ' '
        li   a7, 11
        ecall
        lw   a0, calls
        li   a7, 1
        ecall
        li   a7, 10
        ecall

fact:   addi sp, sp, -8
        sw   ra, 4(sp)
        sw   a0, 0(sp)
        li   t0, 1
        bge  a0, t0, L1
        li   a0, 1
        addi sp, sp, 8
        ret
L1:     addi a0, a0, -1
        call fact
        mv   t1, a0
        lw   a0, 0(sp)
        lw   ra, 4(sp)
        addi sp, sp, 8
        mul  a0, a0, t1
        ret

fib:    la   t0, calls          # count this call
        lw   t1, 0(t0)
        addi t1, t1, 1
        sw   t1, 0(t0)
        li   t0, 2
        blt  a0, t0, fib_base   # fib(0) = 0, fib(1) = 1
        addi sp, sp, -16
        sw   ra, 12(sp)
        sw   s0, 8(sp)
        sw   s1, 4(sp)
        mv   s0, a0             # n
        addi a0, s0, -1
        call fib                # fib(n - 1)
        mv   s1, a0
        addi a0, s0, -2
        call fib                # fib(n - 2)
        add  a0, s1, a0
        lw   ra, 12(sp)
        lw   s0, 8(sp)
        lw   s1, 4(sp)
        addi sp, sp, 16
fib_base:
        ret
