        .data
w:      .asciz "STOP"
        .text
main:   la   s0, w
        # ---- your code here: w = w[1] w[2] w[3] w[0]
        mv   a0, s0
        li   a7, 4
        ecall
        li   a7, 10
        ecall
