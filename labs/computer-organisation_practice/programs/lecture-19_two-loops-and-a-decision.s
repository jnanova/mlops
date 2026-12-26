        .data
arr:    .word 12, -5, 7, 0, -3, 25, 8, -1, 4, 9
n:      .word 10
        .text
main:   la   a0, arr
        lw   a1, n
        call sum_index
        li   a7, 1
        ecall
        li   a0, ' '
        li   a7, 11
        ecall
        la   a0, arr
        lw   a1, n
        call sum_pointer
        li   a7, 1
        ecall
        li   a0, ' '
        li   a7, 11
        ecall
        la   t0, arr            # count the negative elements
        lw   t1, n
        li   a0, 0
cnt:    lw   t2, 0(t0)
        bgez t2, skip           # not negative: skip the increment
        addi a0, a0, 1
skip:   addi t0, t0, 4
        addi t1, t1, -1
        bnez t1, cnt
        li   a7, 1
        ecall
        li   a7, 10
        ecall

sum_index:
        li   t0, 0
        li   t1, 0
si_loop:
        bge  t1, a1, si_done
        slli t2, t1, 2
        add  t2, a0, t2
        lw   t3, 0(t2)
        add  t0, t0, t3
        addi t1, t1, 1
        j    si_loop
si_done:
        mv   a0, t0
        ret

sum_pointer:
        ble  a1, zero, sp_empty
        mv   a5, a0
        slli a1, a1, 2
        add  a3, a0, a1
        li   a0, 0
sp_loop:
        lw   a4, 0(a5)
        add  a0, a0, a4
        addi a5, a5, 4
        bne  a5, a3, sp_loop
        ret
sp_empty:
        li   a0, 0
        ret
