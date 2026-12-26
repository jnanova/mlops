        .data
v:      .word 3, -7, 0, 12, -1, 5
        .text
main:   la   s0, v              # pointer into the array
        li   s1, 6              # elements left
again:  lw   a0, 0(s0)          # argument
        call relu
        sw   a0, 0(s0)          # result, back in place
        li   a7, 1
        ecall
        li   a0, '\n'
        li   a7, 11
        ecall
        addi s0, s0, 4
        addi s1, s1, -1
        bnez s1, again
        li   a7, 10
        ecall

relu:   bgez a0, positive       # x >= 0: return x
        li   a0, 0              # x < 0: return 0
positive:
        ret
