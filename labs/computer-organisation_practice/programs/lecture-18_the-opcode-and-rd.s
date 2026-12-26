        .text
main:   li   s0, 0x00C58533     # add a0, a1, a2
        # ---- your code here: s1 = opcode, s2 = rd
        mv   a0, s1
        li   a7, 1
        ecall
        li   a0, ' '
        li   a7, 11
        ecall
        mv   a0, s2
        li   a7, 1
        ecall
        li   a7, 10
        ecall
