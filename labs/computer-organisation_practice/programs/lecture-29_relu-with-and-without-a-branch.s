        .data
x:      .word 3, -7, 0, 12, -1, 5, -9, 4
y:      .space 32
        .text
main:   la   a0, x              # ReLU with a branch
        la   a1, y
        li   a2, 8
loop1:  lw   t0, 0(a0)
        bge  t0, zero, keep     # x >= 0: keep it
        li   t0, 0              # x < 0: replace it by 0
keep:   sw   t0, 0(a1)
        addi a0, a0, 4
        addi a1, a1, 4
        addi a2, a2, -1
        bnez a2, loop1
        call print_y
        la   a0, x              # ReLU without a branch
        la   a1, y
        li   a2, 8
loop2:  lw   t0, 0(a0)
        not  t1, t0             # the sign bit of t1 is 1 when x >= 0
        srai t1, t1, 31         # all ones when x >= 0, all zeros when x < 0
        and  t0, t0, t1         # x or 0
        sw   t0, 0(a1)
        addi a0, a0, 4
        addi a1, a1, 4
        addi a2, a2, -1
        bnez a2, loop2
        call print_y
        li   a7, 10
        ecall

print_y:                        # print the 8 words of y on one line
        la   t2, y
        li   t3, 8
print1: lw   a0, 0(t2)
        li   a7, 1
        ecall
        addi t2, t2, 4
        addi t3, t3, -1
        beqz t3, print2
        li   a0, ' '
        li   a7, 11
        ecall
        j    print1
print2: li   a0, '\n'
        li   a7, 11
        ecall
        ret
