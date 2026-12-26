        .data
arr:    .word 12, -5, 7, 31, -3, 25, 31, 4
n:      .word 8
msg:    .asciz " at index "
        .text
main:   la   t0, arr
        lw   t1, n
        lw   s1, 0(t0)          # the best so far
        li   s2, 0              # and its index
        li   t3, 1              # the index of the current element
        addi t0, t0, 4
        addi t1, t1, -1
        # ---- your code here: the loop
        mv   a0, s1
        li   a7, 1
        ecall
        la   a0, msg
        li   a7, 4
        ecall
        mv   a0, s2
        li   a7, 1
        ecall
        li   a7, 10
        ecall
