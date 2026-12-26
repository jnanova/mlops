        .text
main:   li   s1, 10             # n
        slli a0, s1, 2          # 4n bytes
        li   a7, 9              # sbrk
        ecall
        mv   s0, a0             # base address of the new array
        li   a7, 34
        ecall                   # print it
        li   a0, '\n'
        li   a7, 11
        ecall
        li   t0, 1              # i
        mv   t1, s0             # pointer
fill:   mul  t2, t0, t0
        sw   t2, 0(t1)
        addi t0, t0, 1
        addi t1, t1, 4
        ble  t0, s1, fill
        li   a0, 0              # sum
        mv   t1, s0
        mv   t0, s1
add_up: lw   t2, 0(t1)
        add  a0, a0, t2
        addi t1, t1, 4
        addi t0, t0, -1
        bnez t0, add_up
        li   a7, 1
        ecall
        li   a7, 10
        ecall
