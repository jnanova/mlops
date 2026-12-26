        .data
w:      .asciz "STOP"
        .text
main:   la   s0, w
        lb   t0, 0(s0)          # rotate left by one: TOPS
        lb   t1, 1(s0)
        sb   t1, 0(s0)
        lb   t1, 2(s0)
        sb   t1, 1(s0)
        lb   t1, 3(s0)
        sb   t1, 2(s0)
        sb   t0, 3(s0)
        mv   a0, s0
        li   a7, 4
        ecall
        li   a0, '\n'
        li   a7, 11
        ecall
        # ---- your code here: print the word at w in hexadecimal
        li   a7, 10
        ecall
