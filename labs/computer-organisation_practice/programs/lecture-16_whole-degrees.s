        .text
main:   li   s0, 37             # C, degrees Celsius
        slli t0, s0, 3          # 8C
        add  s1, t0, s0         # 9C = 8C + C
        # ---- your code here: s2 = s1 / 5 + 32
        mv   a0, s2             # print F
        li   a7, 1
        ecall
        li   a7, 10
        ecall
