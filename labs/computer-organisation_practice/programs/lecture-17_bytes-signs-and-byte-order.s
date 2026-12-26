        .data
w:      .word 0x12345678
b:      .byte 0x80
        .text
main:   la   s0, w
        lbu  a0, 0(s0)          # the byte at the address of the word
        li   a7, 34             # print in hexadecimal
        ecall
        li   a0, ' '
        li   a7, 11
        ecall
        lbu  a0, 3(s0)          # the byte three addresses later
        li   a7, 34
        ecall
        li   a0, '\n'
        li   a7, 11
        ecall
        la   s1, b
        lb   a0, 0(s1)          # 0x80 sign-extended
        li   a7, 1
        ecall
        li   a0, ' '
        li   a7, 11
        ecall
        lbu  a0, 0(s1)          # 0x80 zero-extended
        li   a7, 1
        ecall
        li   a7, 10
        ecall
