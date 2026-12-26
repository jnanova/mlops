        .data
s:      .asciz "computer"
        .text
main:   la   a0, s
        call strlen
        mv   a1, a0             # the length
        la   a0, s
        call reverse
        la   a0, s
        li   a7, 4
        ecall
        li   a7, 10
        ecall

reverse:
        # ---- your code here: reverse the a1 characters at a0

strlen: li   t0, 0
sl_loop:
        add  t1, a0, t0
        lbu  t2, 0(t1)
        beqz t2, sl_done
        addi t0, t0, 1
        j    sl_loop
sl_done:
        mv   a0, t0
        ret
