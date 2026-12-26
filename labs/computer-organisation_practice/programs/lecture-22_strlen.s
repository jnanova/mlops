        .data
s:      .asciz "computer"
        .text
main:   la   a0, s
        call strlen
        li   a7, 1
        ecall
        li   a7, 10
        ecall

strlen:
        # ---- your code here: a0 = the length of the string at a0
