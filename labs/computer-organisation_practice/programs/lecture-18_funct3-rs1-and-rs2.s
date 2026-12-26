        .data
sp1:    .asciz " "
        .text
main:   li   s0, 0x00C58533
        andi s1, s0, 0x7F       # opcode
        srli t0, s0, 7
        andi s2, t0, 0x1F       # rd
        # ---- your code here: s3 = funct3, s4 = rs1, s5 = rs2
        mv   a0, s3
        li   a7, 1
        ecall
        la   a0, sp1
        li   a7, 4
        ecall
        mv   a0, s4
        li   a7, 1
        ecall
        la   a0, sp1
        li   a7, 4
        ecall
        mv   a0, s5
        li   a7, 1
        ecall
        li   a7, 10
        ecall
