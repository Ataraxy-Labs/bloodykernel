// What only a few programs have, in a block of its own that X_ODD points at (x86.blood's odd.blood lays it out): watched addresses,
// segments of their own, ports. The low 12 bits of X_ODD count changes. A program without a block costs one compare.
.set X_ODD, 0x1f0
.set O_DR, 0            // four addresses and the control word
.set O_LDT, 40          // how many bytes of the segment table count
.set O_PORTS, 48        // 1: the bitmap counts, 2: every port is open
.set O_SEL, 56          // ds, es, fs, gs
.set O_TSC, 104          // 1: reading the processor's clock is a fault
.set O_BITS, 4096
.set O_TABLE, 12288
.text
odd_in:                 // rax: the X_ODD to come. Keeps rbx
    mov %rax, %gs:C_ODD
    and $-4096, %rax
    jnz 1f
    lea odd_none(%rip), %rax
1:  mov %rax, %r8
    xor %ecx, %ecx
    mov %rcx, %dr7
    mov O_DR(%r8), %rcx
    mov %rcx, %dr0
    mov O_DR+8(%r8), %rcx
    mov %rcx, %dr1
    mov O_DR+16(%r8), %rcx
    mov %rcx, %dr2
    mov O_DR+24(%r8), %rcx
    mov %rcx, %dr3
    mov O_DR+32(%r8), %rcx
    mov %rcx, %dr7
    mov %cr4, %rcx
    and $~4, %rcx
    cmpq $0, O_TSC(%r8)
    je 5f
    or $4, %rcx
5:  mov %rcx, %cr4
    mov %gs:C_TSS, %r9      // the task state and the descriptors are this processor's own
    movw $0xffff, 102(%r9)
    cmpq $0, O_PORTS(%r8)
    je 2f
    lea 104(%r9), %rdi
    mov $1024, %ecx
    xor %eax, %eax
    testb $2, O_PORTS(%r8)
    jnz 4f
    lea O_BITS(%r8), %rsi
    rep movsq
4:  rep stosq           // iopl(3): all of them are open
    movw $104, 102(%r9)
2:  mov O_LDT(%r8), %rcx
    xor %eax, %eax
    test %rcx, %rcx
    jz 3f
    dec %ecx            // a descriptor of 16 bytes for the table
    mov %cx, %gs:C_GDT+56
    lea O_TABLE(%r8), %rdx
    mov %dx, %gs:C_GDT+58
    shr $16, %rdx
    mov %dl, %gs:C_GDT+60
    movb $0x82, %gs:C_GDT+61
    movb $0, %gs:C_GDT+62
    mov %dh, %gs:C_GDT+63
    shr $16, %rdx
    mov %edx, %gs:C_GDT+64
    movl $0, %gs:C_GDT+68
    mov $56, %eax
3:  lldt %ax
.macro take_seg reg, at
    movzwl \at(%r8), %eax
    lar %ax, %ecx       // a segment that is gone by now must not trap in here
    jnz 8f
    test $0x8000, %ecx
    jnz 9f
8:  xor %eax, %eax
9:  mov %eax, %\reg
.endm
    take_seg ds, O_SEL
    take_seg es, O_SEL+2
    take_seg fs, O_SEL+4
    rdgsbase %r9            // naming a segment moves its base, and ours is where this processor keeps its own words
    take_seg gs, O_SEL+6
    wrgsbase %r9
    ret
odd_out:                // rbx: the frame
    mov X_ODD(%rbx), %rax
    and $-4096, %rax
    mov %ds, O_SEL(%rax)
    mov %es, O_SEL+2(%rax)
    mov %fs, O_SEL+4(%rax)
    mov %gs, O_SEL+6(%rax)
    ret
.bss
.balign 64
odd_none: .skip 128
.text
