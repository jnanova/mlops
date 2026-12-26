        .data
w:      .asciz "STOP"
        .text
main:   la   s0, w              # s0 = the address of the string
        # ---- your code here: swap w[0] and w[3]
        mv   a0, s0             # print the string
        li   a7, 4
        ecall
        li   a7, 10
        ecall
