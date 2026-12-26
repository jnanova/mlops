        .data
arr:    .word 3, 9, 4, 10, 6
        .text
main:   la   a0, arr
        li   a1, 5
        call mean
        li   a7, 1              # print the mean
        ecall
        li   a7, 10
        ecall

mean:
        # ---- your code here: a0 = sum(a0, a1) / a1

sum:    li   t0, 0
s_loop: lw   t1, 0(a0)
        add  t0, t0, t1
        addi a0, a0, 4
        addi a1, a1, -1
        bnez a1, s_loop
        mv   a0, t0
        ret
