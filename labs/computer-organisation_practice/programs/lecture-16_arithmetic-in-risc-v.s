        .data
msg1:   .asciz "f = "
msg2:   .asciz "\n10g = "
        .text
main:   li   t0, 25             # g
        li   t1, 17             # h
        li   t2, 9              # i
        li   t3, 3              # j
        add  t4, t0, t1         # g + h
        add  t5, t2, t3         # i + j
        sub  s0, t4, t5         # f = (g + h) - (i + j)
        slli t4, t0, 3          # 8g
        slli t5, t0, 1          # 2g
        add  s1, t4, t5         # 10g = 8g + 2g
        la   a0, msg1           # print "f = "
        li   a7, 4
        ecall
        mv   a0, s0             # print f
        li   a7, 1
        ecall
        la   a0, msg2
        li   a7, 4
        ecall
        mv   a0, s1
        li   a7, 1
        ecall
        li   a7, 10             # exit
        ecall
