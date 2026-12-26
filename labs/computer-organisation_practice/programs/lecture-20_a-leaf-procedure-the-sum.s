        .data
arr:    .word 3, 9, 4, 10, 6
        .text
main:   la   a0, arr
        li   a1, 5
        call sum
        li   a7, 1              # print the sum
        ecall
        li   a7, 10
        ecall

sum:
        # ---- your code here: a0 = a0[0] + ... + a0[a1 - 1]
