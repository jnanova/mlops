        .text
main:   li   s0, 37             # C, degrees Celsius
        # ---- your code here: s1 = 9 * s0, with slli and add
        mv   a0, s1             # print 9C
        li   a7, 1
        ecall
        li   a7, 10             # exit
        ecall
