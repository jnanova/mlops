        .data
arr1:   .word 3, 9, 4, 10, 6
arr2:   .word 100, 0, 50, 70
        .text
main:   la   a0, arr1
        li   a1, 5
        call mean
        # ---- your code here: keep the first mean, and call mean on arr2 (4 elements)
        sub  a0, a0, s1         # the second mean minus the first
        li   a7, 1
        ecall
        li   a7, 10
        ecall

mean:   addi sp, sp, -16
        sw   ra, 12(sp)
        sw   s0, 8(sp)
        mv   s0, a1
        call sum
        div  a0, a0, s0
        lw   s0, 8(sp)
        lw   ra, 12(sp)
        addi sp, sp, 16
        ret

sum:    li   t0, 0
s_loop: lw   t1, 0(a0)
        add  t0, t0, t1
        addi a0, a0, 4
        addi a1, a1, -1
        bnez a1, s_loop
        mv   a0, t0
        ret
