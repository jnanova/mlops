        .text
main:   li   s0, 0x00C58533
        andi s1, s0, 0x7F       # opcode
        srli t0, s0, 7
        andi s2, t0, 0x1F       # rd
        srli t0, s0, 12
        andi s3, t0, 7          # funct3
        srli t0, s0, 15
        andi s4, t0, 0x1F       # rs1
        srli t0, s0, 20
        andi s5, t0, 0x1F       # rs2
        # ---- your code here: s6 = funct7 rs2 rs1 funct3 rd opcode, with funct7 = 0x20
        mv   a0, s6
        li   a7, 34
        ecall
        li   a7, 10
        ecall
