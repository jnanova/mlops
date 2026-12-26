        .text
main:   li   s0, 37             # C, degrees Celsius
        slli t0, s0, 3          # 8C
        add  s1, t0, s0         # 9C
        # ---- your code here: s3 = 10F = 2 * s1 + 320; s4 = s3 / 10; s5 = s3 % 10
        mv   a0, s4             # whole degrees
        li   a7, 1
        ecall
        li   a0, '.'
        li   a7, 11
        ecall
        mv   a0, s5             # tenths
        li   a7, 1
        ecall
        li   a7, 10
        ecall
