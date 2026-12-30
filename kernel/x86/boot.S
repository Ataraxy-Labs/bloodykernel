// Everything that can't be said in Blood: from the first instruction to 64 bits, and the way into a program and back.
.set OFF, 0xffffffff80000000        // the kernel lives this far above where it lies in memory

// What each processor has of its own, found through gs while we are in the kernel; struct cpu in machine.c says the same.
.set C_SP, 8            // the stack of whoever called hv_vcpu_run
.set C_FRAME, 16        // the program's frame page
.set C_FS, 24           // our own thread block
.set C_USER_SP, 32
.set C_ROOT, 40         // whose top table is loaded: 0 nobody's, -1 just changing
.set C_TRAP, 48         // where the way in from a program begins to push
.set C_TOP_AT, 56       // the top table, as the processor counts
.set C_TOP, 64          // and as we reach it
.set C_ASKED, 128       // how many times others asked this one to forget
.set C_COMING, 136      // an interrupt for that is on its way
.set C_DONE, 192        // how many of those it has done
.set C_LOOK, 200        // somebody waits for its program to come out
.set C_ODD, 232         // whose watched addresses, segments and ports are in this processor
.set C_PKRU, 240        // and whose memory keys
.set C_TSS, 248         // its task state, with the list of open ports
.set C_KERN, 264         // 1 from the way out of a program to the way in: it uses none of a program's addresses
.set C_EOI, 272          // bit 0: the host need not hear that we took this interrupt
.set C_GDT, 320
.section .note.pvh,"a",@note
    .long 4, 4, 18
    .asciz "Xen"
    .long start32 - OFF
#ifdef STAGES
.macro MARK c
    mov $0x3f8, %edx
    mov $\c, %al
    out %al, (%dx)
.endm
#else
.macro MARK c
.endm
#endif
.section .text.start,"ax"
.code32
.globl start32, start_linux, pdpt, pml4
// The first tables. The same words do in 32 and in 64 bits.
.macro TABLES
    movl $pdpt - OFF + 3, pml4 - OFF            // 4 GB address for address, only until we have jumped up
    movl $pdpt - OFF + 3, pml4 - OFF + 273*8    // all memory, for the kernel
    movl $high - OFF + 3, pml4 - OFF + 511*8    // the kernel itself
    movl $pds - OFF + 3, high - OFF + 510*8
    mov $pdpt - OFF, %edi
    mov $pds - OFF + 3, %eax
    mov $4, %ecx
1:  mov %eax, (%edi)
    movl $0, 4(%edi)
    add $4096, %eax
    add $8, %edi
    loop 1b
    mov $pds - OFF, %edi
    mov $0x183, %eax                // the same for every program: remembered through a change of tables, once CR4 says so (tlb_start)
    mov $2048, %ecx
2:  mov %eax, (%edi)
    movl $0, 4(%edi)
    add $0x200000, %eax
    add $8, %edi
    loop 2b
.endm
// Linux's own way for a monitor that has us in 64 bits already, %rsi at the zero page. We stay there: only the tables and segments become ours.
.code64
start_linux:
    cli
    cld
    rdtsc
    mov %eax, t0 - OFF
    mov %edx, t0 - OFF + 4
    mov %esi, info - OFF
    MARK 'L'
    TABLES
    mov %cr4, %rax
    or $0x620, %rax
    mov %rax, %cr4
    mov $pml4 - OFF, %eax
    mov %rax, %cr3
    mov $0xc0000080, %ecx
    rdmsr
    or $0x901, %eax
    wrmsr
    mov $0x80010033, %eax
    mov %rax, %cr0
    MARK 'M'
    movabs $1f, %rax
    jmp *%rax
1:  lgdt gdt_high(%rip)
    lea stack_top(%rip), %rsp
    pushq $8
    lea start64(%rip), %rax
    pushq %rax
    lretq
.code32
start32:
    cli
    rdtsc
    mov %eax, t0 - OFF
    mov %edx, t0 - OFF + 4
    mov %ebx, info - OFF
    MARK '1'
    mov $stack_top - OFF, %esp
    TABLES
    mov %cr4, %eax
    or $0x620, %eax                 // PAE, SSE
    mov %eax, %cr4
    mov $pml4 - OFF, %eax
    mov %eax, %cr3
    mov $0xc0000080, %ecx
    rdmsr
    or $0x901, %eax                 // long mode, syscall, pages that can't be run
    wrmsr
    MARK '2'
    mov $0x80010033, %eax
    mov %eax, %cr0
    MARK '3'
    lgdt gdt_ptr - OFF
    ljmp $8, $start_low - OFF
.code64
start_low:
    movabs $start64, %rax
    jmp *%rax
start64:
    MARK '4'
    lgdt gdt_high(%rip)
    movq $0, pml4(%rip)
    movabs $pml4 - OFF, %rax
    mov %rax, %cr3
    mov $16, %eax
    mov %eax, %ds
    mov %eax, %es
    mov %eax, %ss
    lea stack_top(%rip), %rsp
    MARK '5'
    mov $1, %eax                    // what we can't do without: xsave, AVX and the calls that move fs and gs
    cpuid
    and $0x14000000, %ecx
    cmp $0x14000000, %ecx
    jne 3f
    mov $7, %eax
    xor %ecx, %ecx
    cpuid
    test $1, %bl
    jnz 5f
3:  lea too_old(%rip), %rsi
4:  mov $0x3fd, %edx
    in (%dx), %al
    test $0x20, %al
    jz 4b
    lodsb
    test %al, %al
    jz k_halt
    mov $0x3f8, %edx
    out %al, (%dx)
    mov %al, %cl
    mov $0xe9, %edx
    out %al, (%dx)
    jmp 4b
5:  MARK '6'
    mov %cr4, %rax                  // the wide registers, which Blood's code uses as well
    or $0x50000, %rax
    test $0x80, %bl                 // SMEP: the kernel never runs what lies in a program's pages
    jz 1f
    or $0x100000, %rax
1:  test $0x100000, %ebx            // SMAP: nor reads or writes at a program's addresses. Blood's code reaches programs' pages only through the
    jz 1f                           // stretch of all memory, so there is no stac anywhere; a stray access ends in kern_broke
    or $0x200000, %rax
    movb $1, smap_on(%rip)
1:  mov %rax, %cr4
    mov $7, %eax                    // keys for memory, if there are any
    xor %ecx, %ecx
    cpuid
    test $8, %ecx
    jz 3f
    mov %cr4, %rax
    or $0x400000, %rax
    mov %rax, %cr4
    movl $0x200, wide_on(%rip)
3:  mov $13, %eax                   // which parts there are: 0 to 7 and the keys. AVX-512 is three parts or none
    xor %ecx, %ecx
    cpuid
    and $0x2e7, %eax                // not 3 and 4: MPX, which no program is told of
    cmpl $0, wide_on(%rip)
    jne 4f
    and $0xff, %eax
4:  mov %eax, %edx
    not %edx
    test $0xe0, %edx
    jz 5f
    and $~0xe0, %eax
5:  mov %eax, wide_on(%rip)
    xor %ecx, %ecx
    xor %edx, %edx
    xsetbv
    mov wide_on(%rip), %eax
    and $0xff, %eax
    mov %eax, wide_kept(%rip)
    mov $13, %eax                   // a store that leaves out what is not in use
    mov $1, %ecx
    cpuid
    and $1, %eax
    mov %al, wide_opt(%rip)
    MARK '7'
    // our own thread block, for the language's runtime
    lea tls_end(%rip), %rdi         // first its starting values, right below the block
    mov $tls_size, %rcx
    sub %rcx, %rdi
    lea tls_first(%rip), %rsi
    mov $tls_given, %rcx
    rep movsb
    lea tls_end(%rip), %rax
    mov %rax, (%rax)
    mov %rax, %rdi
    call k_wrfs
    lea cpus(%rip), %rdi
    mov %rdi, (%rdi)
    mov %rax, C_FS(%rdi)
    lea pml4(%rip), %rax
    mov %rax, C_TOP(%rdi)
    movabs $pml4 - OFF, %rax
    mov %rax, C_TOP_AT(%rdi)
    lea trap_top(%rip), %rax
    mov %rax, C_TRAP(%rdi)
    call k_wrgs
    mov $0xc0000081, %ecx           // which segments syscall and sysret use
    xor %eax, %eax
#if BROKEN == 22
    mov $0x00100008, %edx
#else
    mov $0x00130008, %edx           // with the 3 of a program's segments: sysret adds it itself on Intel, but on AMD not to the stack's
#endif
    wrmsr
    lea on_call(%rip), %rax
    mov %rax, %rdx
    shr $32, %rdx
    mov $0xc0000082, %ecx
    wrmsr
    mov $0xc0000084, %ecx
    mov $0x47700, %eax
    xor %edx, %edx
    wrmsr
    // 32 kinds of trap, the timer, one that means nothing, and three from other processors: forget (34), come out (35), wake up (36); and the devices (37)
    lea traps(%rip), %rsi
    lea idt(%rip), %rdi
    mov $38, %ecx
3:  mov %rsi, %rax
    mov %ax, (%rdi)
    movw $8, 2(%rdi)
    movw $0x8e00, 4(%rdi)
    shr $16, %rax
    mov %ax, 6(%rdi)
    shr $16, %rax
    mov %eax, 8(%rdi)
    add $16, %rdi
    add $16, %rsi
    loop 3b
    movw $0xee00, idt+3*16+4(%rip)      // programs may say int3
    lidt idt_ptr(%rip)
    mov $0xff, %al                  // the old interrupt chips stay quiet
    out %al, $0x21
    out %al, $0xa1
    // a watched word read by `mov (word), %ss` traps only after the next instruction. When that is `syscall`, it traps in on_call, on the program's stack
    // and with its gs: so 1 has a stack of its own as well, and so have 2, 8 and 18, which come at any time
#if BROKEN != 19 && BROKEN != 20
    movb $2, idt+1*16+4(%rip)
    movb $3, idt+2*16+4(%rip)
    movb $4, idt+8*16+4(%rip)
    movb $4, idt+18*16+4(%rip)
#endif
    movb $1, idt+14*16+4(%rip)      // a page fault of the kernel's own gets a stack of its own: compiled code keeps words below its stack
    mov info(%rip), %edi
    call machine_start
    jmp k_halt
k_wrfs:
    mov %rdi, %rax
    mov %rdi, %rdx
    shr $32, %rdx
    mov $0xc0000100, %ecx
    wrmsr
    ret
k_wrgs:                                     // rdi: this processor's own words
    mov %rdi, %rax
    mov %rdi, %rdx
    shr $32, %rdx
    mov $0xc0000101, %ecx
    wrmsr
    ret
.globl k_wrfs, k_wrgs, k_enter_as, k_out, k_in, k_ticks, k_halt, k_cpuid, k_rdmsr, k_wrmsr, k_sleep, hv_vcpu_run
k_out: mov %edi, %edx; mov %esi, %eax; out %al, %dx; ret
k_in: mov %edi, %edx; xor %eax, %eax; in %dx, %al; ret
k_ticks: lfence; rdtsc; shl $32, %rdx; or %rdx, %rax; ret
// The monitor is asked to end the machine, and does so when its own thread gets to it. The fault that ends a machine whose monitor does not know this port comes only seconds later (2^32 to 2^33 ticks):
// for Firecracker it is an error, and it was often faster than that thread.
k_halt: mov $0xfe, %al; out %al, $0x64; rdtsc; lea 2(%rdx), %ecx; 1: pause; rdtsc; sub %ecx, %edx; js 1b; lidt none(%rip); int3; 2: hlt; jmp 2b
k_cpuid: push %rbx; mov %edi, %eax; xor %ecx, %ecx; mov %rsi, %r8; cpuid; mov %eax, (%r8); mov %ebx, 4(%r8); mov %ecx, 8(%r8); mov %edx, 12(%r8); pop %rbx; ret
k_rdmsr: mov %edi, %ecx                     // a register that this processor refuses, whatever it said of itself, does not end the start (Linux does the same): it reads as 0,
at_rdmsr: rdmsr; shl $32, %rdx; or %rdx, %rax; ret
no_rdmsr: xor %eax, %eax; ret
k_wrmsr: mov %edi, %ecx; mov %rsi, %rax; mov %rsi, %rdx; shr $32, %rdx // and 1 comes back from a write that was refused
at_wrmsr: wrmsr; xor %eax, %eax; ret
no_wrmsr: mov $1, %eax; ret
k_enter_as:                                 // rdi: our gdt's length and place, rsi: which task state in it
    lgdt (%rdi)
    lidt idt_ptr(%rip)
    ltr %si
    mov $16, %eax
    mov %eax, %ds
    mov %eax, %es
    mov %eax, %ss
    ret
k_sleep: sti
at_hlt: hlt; cli; ret                 // until any interrupt; its handler only says it was there

// The frame page, as x86.blood lays it out
.set F_SP, 0xf8
.set F_PC, 0x100
.set F_FLAGS, 0x108
.set F_ESR, 0x110
.set F_FAR, 0x118
.set F_TP, 0x120
.set F_VEC, 0x128
.set F_PKRU, 0x1f8
.set F_CODE, 0x130
.set F_FORGET, 0x140
.set F_DO, 0x148
.set F_TTBR, 0x150
.set X_DI, 0x158
.set X_SI, 0x160
.set X_DX, 0x168
.set X_10, 0x170
.set X_8, 0x178
.set X_9, 0x180
.set X_AX, 0x188
.set X_BX, 0x190
.set X_BP, 0x198
.set X_12, 0x1a0
.set X_13, 0x1a8
.set X_14, 0x1b0
.set X_15, 0x1b8
.set X_CX, 0x1c0
.set X_11, 0x1c8
.set X_GS, 0x1d0
.set X_FULL, 0x1d8
.set X_CALL, 0x1e0
.set F_ASKED, 0xfc0               // how many were answered from the card since the last turn
.set F_CARD, 0xf80                // who the program is (who_card in x86.blood): 0, or its first word is `stir`; then the answers

#include "rare.S"
// Runs the program whose registers are in the frame until it comes back. rdi: the frame. Answers 0 for a call or a trap, 1 for the timer.
hv_vcpu_run:
    push %rbx
    push %rbp
    push %r12
    push %r13
    push %r14
    push %r15
    mov %rsp, %gs:C_SP
    mov %rdi, %gs:C_FRAME
    mov %rdi, %rbx
    testb $14+64, F_DO(%rbx)                // 64: only wait for what others had forgotten
    jz 1f
    sub $8, %rsp                            // others may remember the same: they forget first, and so do we
    call k_tell
    add $8, %rsp
1:  mov F_TTBR(%rbx), %rdi
    cmp %gs:C_ROOT, %rdi
    je 5f
    sub $8, %rsp                            // another program: its top table becomes ours
    call k_root
    add $8, %rsp
    cmpb $0, refill(%rip)                   // Linux 6.1 leaves this out where the processor keeps guesses apart itself, and so do we
    je 5f
.rept 32                                    // where the last program's calls would have come back to is forgotten
    call 8f
    int3
8:
.endr
    add $256, %rsp
5:  xor %eax, %eax                          // from here on we may use the program's addresses: first that is said, then we look whether anybody asked us to forget while we were in the kernel
    xchg %rax, %gs:C_KERN
#if BROKEN != 22
    mov %gs:C_ASKED, %rax
    cmp %gs:C_DONE, %rax
    je 6f
    mov %cr3, %rcx
    mov %rcx, %cr3
    mov %rax, %gs:C_DONE
6:
#endif
    mov X_ODD(%rbx), %rax
    cmp %gs:C_ODD, %rax
    je 9f
    call odd_in
9:  mov wide_kept(%rip), %eax
    xor %edx, %edx
    xrstor 0x200(%rbx)
    testl $0x200, wide_on(%rip)
    jz 9f
    mov F_PKRU(%rbx), %eax
    cmp %gs:C_PKRU, %eax
    je 9f
    xor %ecx, %ecx
    xor %edx, %edx
    wrpkru
9:
    mov F_TP(%rbx), %rax
    wrfsbase %rax
    mov %gs:C_TRAP, %rsp
    mov X_GS(%rbx), %rax
    swapgs                                  // from here on gs is the program's
    wrgsbase %rax
    cmpq $0, X_CALL(%rbx)
    je 6f
    mov (%rbx), %rax
    mov %rax, X_AX(%rbx)
    movq $0, X_CALL(%rbx)
6:  mov F_PC(%rbx), %rcx                    // an address no program can have would trap in here instead of there
    mov %rcx, %rax
    shr $47, %rax
    jz 7f
    movabs $0x7ffffffff000, %rcx
7:  mov F_FLAGS(%rbx), %r11
    and $0x250dd5, %r11
    or $0x202, %r11
    mov X_DI(%rbx), %rdi
    mov X_SI(%rbx), %rsi
    mov X_DX(%rbx), %rdx
    mov X_10(%rbx), %r10
    mov X_8(%rbx), %r8
    mov X_9(%rbx), %r9
    mov X_BP(%rbx), %rbp
    mov X_12(%rbx), %r12
    mov X_13(%rbx), %r13
    mov X_14(%rbx), %r14
    mov X_15(%rbx), %r15
    cmpb $0, buffers_leak(%rip)
    je 7f
    verw user_data(%rip)                    // the processor's buffers are emptied, on those that would show them to the program
7:  cmpq $0, X_FULL(%rbx)
    jne 8f
    mov X_AX(%rbx), %rax
    mov F_SP(%rbx), %rsp
    mov X_BX(%rbx), %rbx
    sysretq
8:  pushq $0x1b
    pushq F_SP(%rbx)
    push %r11
    pushq $0x23
    push %rcx
    mov X_11(%rbx), %r11
    mov X_CX(%rbx), %rcx
    mov X_AX(%rbx), %rax
    mov X_BX(%rbx), %rbx
at_out:
    iretq

// Linux's loop: enough taken branches that none of the program's are remembered when the kernel guesses where to go
clear_bhb:
    mov $5, %ecx
    call 1f
    lfence
    ret
.balign 64
1:  call 2f
    ret
.balign 64
2:  mov $5, %eax
3:  jmp 4f
    nop
4:  sub $1, %eax
    jnz 3b
    sub $1, %ecx
    jnz 1b
    ret
.data
user_data: .word 0x23
.globl card_of
.balign 64                                  // C clears it with instructions that want this
card_of:                                    // which word of the card answers a call: getpid, getppid, getuid, geteuid, getgid, getegid, gettid
.set n, 0
.rept 256
    .byte (n == 39) * -1 + (n == 110) * -2 + (n == 102) * -3 + (n == 107) * -4 + (n == 104) * -5 + (n == 108) * -6 + (n == 186) * -7
    .set n, n+1
.endr
.text
on_call:                                    // a request: rcx is where to go back to, r11 the flags
#if BROKEN == 17 || BROKEN == 19
    int $1                                  // what `mov (watched), %ss; syscall` does
    int $2
#elif BROKEN == 18 || BROKEN == 20
    int $18
#endif
    swapgs
    mov %rsp, %gs:C_USER_SP
    mov %gs:C_FRAME, %rsp
    mov %rbx, X_BX(%rsp)
    cmp $255, %eax
    ja 1f
    movzbl %al, %ebx                        // a guess of the processor's past the check above still stays within these 256
    movzbl card_of(%rbx), %ebx
    test %ebx, %ebx
    jz 1f
    cmpq $0, F_CARD(%rsp)
    je 1f
    mov F_CARD(%rsp,%rbx,8), %rax           // who it is stands on its card; rcx and r11 are still what the way back wants
    incq F_ASKED(%rsp)                      // in a line that nobody else touches: road_ns makes the kernel's time of it
    mov X_BX(%rsp), %rbx
    mov %gs:C_USER_SP, %rsp
    swapgs
    sysretq
1:  mov %rsp, %rbx
    mov %rax, X_AX(%rbx)
    mov %rcx, F_PC(%rbx)
    mov %r11, F_FLAGS(%rbx)
    mov %rcx, X_CX(%rbx)
    mov %r11, X_11(%rbx)
    mov %gs:C_USER_SP, %rax
    mov %rax, F_SP(%rbx)
    movq $0, X_FULL(%rbx)
    movq $1, X_CALL(%rbx)
    movq $8, F_VEC(%rbx)
    movq $0x54000000, F_ESR(%rbx)
    mov %gs:C_TRAP, %rsp
    pushq $0
save:                                       // everything else, and home to whoever called hv_vcpu_run; the answer is on the stack
    movq $1, %gs:C_KERN
    mov %rdi, X_DI(%rbx)
    mov %rsi, X_SI(%rbx)
    mov %rdx, X_DX(%rbx)
    mov %r10, X_10(%rbx)
    mov %r8, X_8(%rbx)
    mov %r9, X_9(%rbx)
    mov %rbp, X_BP(%rbx)
    mov %r12, X_12(%rbx)
    mov %r13, X_13(%rbx)
    mov %r14, X_14(%rbx)
    mov %r15, X_15(%rbx)
    rdfsbase %rax
    mov %rax, F_TP(%rbx)
    swapgs
    rdgsbase %rax
    swapgs
    mov %rax, X_GS(%rbx)
    cmpq $0, X_ODD(%rbx)
    je 1f
    call odd_out
1:
    testl $0x200, wide_on(%rip)
    jz 2f
    xor %ecx, %ecx
    rdpkru
    mov %eax, %gs:C_PKRU
    mov %rax, F_PKRU(%rbx)
2:  mov wide_kept(%rip), %eax
    xor %edx, %edx
    cmpb $0, wide_opt(%rip)
    je 1f
    xsaveopt 0x200(%rbx)
    jmp 2f
1:  xsave 0x200(%rbx)
2:
    cld
    ldmxcsr plain(%rip)
    mov %gs:C_FS, %rax
    wrfsbase %rax
    cmpb $0, bhi_soft(%rip)
    je 3f
    call clear_bhb
3:
    pop %rax
    mov %gs:C_SP, %rsp
    pop %r15
    pop %r14
    pop %r13
    pop %r12
    pop %rbp
    pop %rbx
    ret

.balign 16
traps:
.set n, 0
.rept 38
    .balign 16
    .if (n == 8) || (n >= 10 && n <= 14) || (n == 17) || (n == 21)
    .else
    push $0
    .endif
    push $n
    jmp on_trap
    .set n, n+1
.endr
on_trap:                                    // number, code, pc, cs, flags, sp, ss
#if BROKEN == 19 || BROKEN == 20
    jmp 1f                                  // as it was before they had stacks of their own
#endif
    cmpl $18, (%rsp)
    ja 1f
    cmpl $2, (%rsp)                         // nobody here asks for one
    je 3f
    cmpl $8, (%rsp)
    je 2f
    cmpl $18, (%rsp)
    je 2f
    cmpl $1, (%rsp)
    jne 1f
    testb $3, 24(%rsp)
    jnz 1f
    push %rax                               // the first step of on_call or of a trap, see above. gs may be the program's: nothing here needs it
    mov $0xffff0ff0, %eax
    mov %rax, %dr6
    pop %rax
    andl $~0x100, 32(%rsp)
3:  add $16, %rsp
    iretq
2:  mov 56(%rsp), %rax                      // the processor or its memory is broken: whose words these are lies above the frame
    wrgsbase %rax
    mov (%rsp), %rdi
    mov 8(%rsp), %rsi
    mov 16(%rsp), %rdx
    mov 40(%rsp), %r8
    mov %cr2, %rcx
    mov %gs:C_FS, %rax
    wrfsbase %rax
    mov %gs:C_TRAP, %rsp
    call kern_broke
    jmp k_halt
1:  testb $3, 24(%rsp)
    jz own_trap
    swapgs
    cmpb $0, smap_on(%rip)                  // a program may set AC itself, which would switch SMAP off in here; on_call's mask clears it for requests
    je 1f
    clac
1:  cmpl $34, (%rsp)
    jae for_others
from_program:
    push %rbx
    mov %gs:C_FRAME, %rbx
    mov %rax, X_AX(%rbx)
    pop %rax
    mov %rax, X_BX(%rbx)
    mov %rcx, X_CX(%rbx)
    mov %r11, X_11(%rbx)
    mov 16(%rsp), %rax
    mov %rax, F_PC(%rbx)
    mov 32(%rsp), %rax
    mov %rax, F_FLAGS(%rbx)
    mov 40(%rsp), %rax
    mov %rax, F_SP(%rbx)
    movq $1, X_FULL(%rbx)
    movq $0, X_CALL(%rbx)
    mov 8(%rsp), %rcx                       // the processor's word on why, which a signal's frame repeats
    mov %rcx, F_CODE(%rbx)
    mov (%rsp), %r11
    cmp $32, %r11
    jae 3f
    cmp $14, %r11
    je 1f
    movq $8, F_VEC(%rbx)
    cmp $1, %r11
    jne 7f
    mov %dr6, %rax                          // which of the watched addresses it was
    mov %rax, F_FAR(%rbx)
    mov $0xffff0ff0, %eax
    mov %rax, %dr6
7:  or $0xfc000000, %r11d
    mov %r11, F_ESR(%rbx)
    jmp 2f
1:  movq $8, F_VEC(%rbx)
    mov %cr2, %rax
    mov %rax, F_FAR(%rbx)
    test $32, %cl                           // it is there, but the program's own keys forbid it
    jz 9f
    mov $0xfc00000e, %eax
    mov %rax, F_ESR(%rbx)
    jmp 2f
9:  mov $0x90000000, %eax                   // a page is missing: for reading, for writing (0x40), or to run it
    test $2, %cl
    jz 4f
    or $0x40, %eax
4:  test $16, %cl
    jz 5f
    mov $0x80000000, %eax
5:  mov %rax, F_ESR(%rbx)
2:  mov %gs:C_TRAP, %rsp
    pushq $0
    jmp save
3:  je 6f
    mov %gs:C_TRAP, %rsp                    // 35 and 37, which were told already that we heard them, or 33, which wants no word
    pushq $2
    cmpl $0, many(%rip)                     // alone, everything that comes is like the timer
    jne save
    movq $1, (%rsp)
    jmp save
6:  call quiet
    mov %gs:C_TRAP, %rsp
    pushq $1
    jmp save
for_others:                                 // another processor wants something while our program runs
    push %rax
    push %rcx
    call quiet
    cmpl $34, 16(%rsp)
    jne 1f
    xor %eax, %eax
    xchg %rax, %gs:C_COMING                 // from here on it takes a new one
    mov %gs:C_ASKED, %rax                   // read first: who asks after this gets an interrupt of its own
#if BROKEN != 3
    mov %cr3, %rcx
    mov %rcx, %cr3
#endif
    mov %rax, %gs:C_DONE
1:  cmpl $37, 16(%rsp)                      // a device: counted, and somebody under the lock looks what it was
    jne 3f
    lock incl dev_count(%rip)
    pop %rcx
    pop %rax
    jmp from_program
3:  cmpl $35, 16(%rsp)
    jne 2f
    cmpq $0, %gs:C_LOOK
    je 2f
    pop %rcx
    pop %rax
    jmp from_program
2:  pop %rcx
    pop %rax
    add $16, %rsp
    swapgs
at_back:
    iretq
quiet:                                      // tells the timer's chip that we heard it
    btrl $0, %gs:C_EOI                      // one instruction, so the host sees it done or not done
    jc 2f
    push %rax
    cmpl $0, x2apic(%rip)
    jne 1f
    movabs $0xffff8880fee000b0, %rax
    movl $0, (%rax)
    pop %rax
2:  ret
1:  push %rcx
    push %rdx
    mov $0x80b, %ecx
    xor %eax, %eax
    xor %edx, %edx
    wrmsr
    pop %rdx
    pop %rcx
    pop %rax
    ret
own_trap:                                   // inside the kernel: the timer while we sleep, and pages of large reservations (machine.c)
    cmpq $14, (%rsp)
    jne 3f
    push %rax
    push %rcx
    push %rdx
    push %rsi
    push %rdi
    push %r8
    push %r9
    push %r10
    push %r11
    push %rbp
    mov %rsp, %rbp
    mov %cr2, %rdi
    mov 88(%rsp), %rsi
    and $-16, %rsp
    cld
    call lazy_page
    mov %rbp, %rsp
    pop %rbp
    test %eax, %eax
    pop %r11
    pop %r10
    pop %r9
    pop %r8
    pop %rdi
    pop %rsi
    pop %rdx
    pop %rcx
    pop %rax
    jz 3f
    add $16, %rsp
    iretq
3:
    cmpl $32, (%rsp)
    jb 1f
    cmpl $33, (%rsp)
    je 2f
    cmpl $37, (%rsp)
    jne 4f
    lock incl dev_count(%rip)
4:  cmpl $34, (%rsp)
    jne 7f
    lock andq $0, %gs:C_COMING              // in the kernel nothing is forgotten here: that is looked at on the way out
7:  call quiet
2:  cmpq $at_hlt, 16(%rsp)                  // between `sti` and `hlt`, where none may come but under some monitors does: this was what the sleep waits for
    jne 5f
    incq 16(%rsp)                           // past the `hlt`
5:  add $16, %rsp
    iretq
1:  cmpl $13, (%rsp)
    jne 1f
    cmpq $at_rdmsr, 16(%rsp)
    jne 6f
    movq $no_rdmsr, 16(%rsp)
    jmp 5b
6:  cmpq $at_wrmsr, 16(%rsp)
    jne 1f
    movq $no_wrmsr, 16(%rsp)
    jmp 5b
1:  cmpq $at_back, 16(%rsp)                 // the last step out to a program failed: gs is the program's already, and without ours the words below would trap without end
    je 8f
    cmpq $at_out, 16(%rsp)
    jne 9f
8:  swapgs
9:  mov %cr2, %rcx
    mov (%rsp), %rdi
    mov 8(%rsp), %rsi
    mov 16(%rsp), %rdx
    mov 40(%rsp), %r8
    mov %gs:C_FS, %rax
    wrfsbase %rax
    and $-16, %rsp
    call kern_broke
    jmp k_halt
.data
.balign 16
gdt: .quad 0, 0x00af9a000000ffff, 0x00cf92000000ffff, 0x00cff2000000ffff, 0x00affa000000ffff, 0x0000890000002068, 0, 0, 0
gdt_ptr: .word 71; .long gdt - OFF
gdt_high: .word 71; .quad gdt
idt_ptr: .word 4095; .quad idt
none: .word 0; .quad 0
plain: .long 0x1f80
.globl dev_count, wide_on, wide_kept
.balign 64
dev_count: .long 0                 // how often a device spoke up
.balign 64
too_old: .asciz "kern: this processor is too old: xsave, AVX and FSGSBASE are needed\n"
.bss
.balign 4096
.globl t0, cpus, tls_end, pml4, pdpt, gdt
cpus: .skip 4096*32
pml4: .skip 4096
pdpt: .skip 4096
high: .skip 4096
pds: .skip 16384
idt: .skip 4096
t0: .skip 8
info: .skip 8
.globl wide_on, wide_kept
wide_on: .skip 8                    // the parts programs may use, and those stored with xsave
wide_kept: .skip 8
wide_opt: .skip 8
smap_on: .skip 8
.balign 64
    .skip 65536                     // the runtime's own per-thread words lie below the block
tls_end: .skip 256
.balign 4096
    .skip 2097152
stack_top:
    .skip 65536
trap_top:
.text
.globl _setjmp, _longjmp, setjmp, longjmp
setjmp: _setjmp: mov %rbx, (%rdi); mov %rbp, 8(%rdi); mov %r12, 16(%rdi); mov %r13, 24(%rdi); mov %r14, 32(%rdi); mov %r15, 40(%rdi); lea 8(%rsp), %rdx; mov %rdx, 48(%rdi); mov (%rsp), %rdx; mov %rdx, 56(%rdi); xor %eax, %eax; ret
longjmp: _longjmp: and $-16, %rsp; call kern_jumped // only a trap comes here (machine.c, tripped)

// The first steps of every other processor. It starts in 16 bits below 1 MB, so machine.c copies this to 0x10000 and writes down there who comes next.
.set LOW, 0x10000
.section .rodata
.globl ap_code, ap_end, ap_who
.balign 16
ap_code:
.code16
    cli
    cld
    mov %cs, %ax
    mov %ax, %ds
    lgdtl ap_gdt_ptr - ap_code
    mov %cr0, %eax
    or $1, %eax
    mov %eax, %cr0
    ljmpl $8, $LOW + ap32 - ap_code
.code32
ap32:
    mov $16, %eax
    mov %eax, %ds
    mov %eax, %es
    mov %eax, %ss
    mov $0x620, %eax
    mov %eax, %cr4
    mov LOW + ap_top - ap_code, %eax
    mov %eax, %cr3
    mov $0xc0000080, %ecx
    rdmsr
    or $0x901, %eax
    wrmsr
    mov $0x80010033, %eax           // this also turns the caches on
    mov %eax, %cr0
    ljmp $24, $LOW + ap64 - ap_code
.code64
ap64:
    mov LOW + ap_who - ap_code, %rdi
    mov LOW + ap_stack - ap_code, %rsp
    movabs $ap_high, %rax
    jmp *%rax
.balign 8
ap_gdt: .quad 0, 0x00cf9a000000ffff, 0x00cf92000000ffff, 0x00af9a000000ffff
ap_gdt_ptr: .word 31; .long LOW + ap_gdt - ap_code
.balign 8
ap_who: .quad 0
ap_stack: .quad 0
ap_top: .quad 0
ap_end:
.text
ap_high:                                    // rdi: this processor's own words
    lgdt gdt_high(%rip)
    pushq $8                                // the same place under the same name as on the first processor
    lea 1f(%rip), %rax
    push %rax
    lretq
1:  call k_wrgs
    xor %ebp, %ebp
    call ap_start
2:  cli
    hlt
    jmp 2b
