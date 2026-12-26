        .data
arr:    .word 12, -5, 7, 31, -3, 25, 31, 4
n:      .word 8
        .text
main:   la   t0, arr
        lw   t1, n
        lw   s1, 0(t0)          # the best so far: arr[0]
        addi t0, t0, 4          # start at arr[1]
        addi t1, t1, -1
        # ---- your code here: the loop
        mv   a0, s1
        li   a7, 1
        ecall
        li   a7, 10
        ecall
