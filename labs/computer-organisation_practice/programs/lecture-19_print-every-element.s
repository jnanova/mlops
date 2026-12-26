        .data
arr:    .word 12, -5, 7, 31, -3, 25, 31, 4
n:      .word 8
        .text
main:   la   t0, arr            # pointer to the current element
        lw   t1, n              # elements left
        # ---- your code here: the loop
        li   a7, 10
        ecall
