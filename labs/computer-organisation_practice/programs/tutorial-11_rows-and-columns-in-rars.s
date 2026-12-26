        .data
m:      .word  1,  2,  3,  4,  5,  6,  7,  8
        .word  9, 10, 11, 12, 13, 14, 15, 16
        .word 17, 18, 19, 20, 21, 22, 23, 24
        .word 25, 26, 27, 28, 29, 30, 31, 32
        .word 33, 34, 35, 36, 37, 38, 39, 40
        .word 41, 42, 43, 44, 45, 46, 47, 48
        .word 49, 50, 51, 52, 53, 54, 55, 56
        .word 57, 58, 59, 60, 61, 62, 63, 64
        .text
main:   la   s0, m              # the matrix: element (i, j) is at m + 32 i + 4 j
        li   s2, 8              # its size
        li   s1, 0              # the sum by rows
        li   t0, 0              # i
rows:   li   t1, 0              # j
row1:   slli t2, t0, 5          # 32 i
        slli t3, t1, 2          # 4 j
        add  t2, t2, t3
        add  t2, t2, s0
        lw   t4, 0(t2)
        add  s1, s1, t4
        addi t1, t1, 1
        blt  t1, s2, row1
        addi t0, t0, 1
        blt  t0, s2, rows
cols:   li   s3, 0              # the sum by columns
        li   t1, 0              # j
col0:   li   t0, 0              # i
col1:   slli t2, t0, 5
        slli t3, t1, 2
        add  t2, t2, t3
        add  t2, t2, s0
        lw   t4, 0(t2)
        add  s3, s3, t4
        addi t0, t0, 1
        blt  t0, s2, col1
        addi t1, t1, 1
        blt  t1, s2, col0
        mv   a0, s1             # print both sums
        li   a7, 1
        ecall
        li   a0, 10             # newline
        li   a7, 11
        ecall
        mv   a0, s3
        li   a7, 1
        ecall
        li   a0, 10
        li   a7, 11
        ecall
        li   a7, 10
        ecall
