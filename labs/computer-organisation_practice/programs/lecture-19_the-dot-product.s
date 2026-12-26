        .data
x:      .byte 12, -7, 33, 0, -128, 5, 99, -1
w:      .byte 3, 4, -2, 9, 1, -6, 2, 127
        .text
main:   la   t0, x
        la   t1, w
        li   t2, 8              # n
        li   a0, 0              # acc
loop:   lb   t3, 0(t0)          # x[i], sign-extended
        lb   t4, 0(t1)          # w[i]
        mul  t3, t3, t4
        add  a0, a0, t3
        addi t0, t0, 1
        addi t1, t1, 1
        addi t2, t2, -1
        bnez t2, loop
        li   a7, 1
        ecall
        li   a7, 10
        ecall
