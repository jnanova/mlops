        .data
s:      .asciz "Hello, RISC-V world"
u:      .asciz "naïve café"
        .text
main:   la   a0, s
        call strlen
        li   a7, 1              # 19 bytes
        ecall
        li   a0, '\n'
        li   a7, 11
        ecall
        la   a0, s
        call upper              # in place
        la   a0, s
        li   a7, 4
        ecall
        li   a0, '\n'
        li   a7, 11
        ecall
        la   a0, u
        call strlen             # bytes
        li   a7, 1
        ecall
        li   a0, ' '
        li   a7, 11
        ecall
        la   a0, u
        call utf8len            # characters
        li   a7, 1
        ecall
        li   a7, 10
        ecall

strlen: mv   t0, a0             # p = s
sl_loop:
        lbu  t1, 0(t0)
        beqz t1, sl_done        # the 0 byte ends the string
        addi t0, t0, 1
        j    sl_loop
sl_done:
        sub  a0, t0, a0         # length = p - s
        ret

upper:  lbu  t0, 0(a0)
        beqz t0, up_done
        li   t1, 'a'
        blt  t0, t1, up_next    # below 'a': not a lower-case letter
        li   t1, 'z'
        bgt  t0, t1, up_next    # above 'z': not one either
        addi t0, t0, -32        # 'a' - 'A' = 32
        sb   t0, 0(a0)
up_next:
        addi a0, a0, 1
        j    upper
up_done:
        ret

utf8len:
        li   t2, 0              # count
u8_loop:
        lbu  t0, 0(a0)
        beqz t0, u8_done
        andi t1, t0, 0xC0       # the top two bits
        li   t3, 0x80
        beq  t1, t3, u8_next    # 10xxxxxx continues a character: do not count it
        addi t2, t2, 1
u8_next:
        addi a0, a0, 1
        j    u8_loop
u8_done:
        mv   a0, t2
        ret
