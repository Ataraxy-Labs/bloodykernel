SECTIONS { . = SIZEOF_HEADERS; .hash : { *(.hash) } :all .gnu.hash : { *(.gnu.hash) } .dynsym : { *(.dynsym) } .dynstr : { *(.dynstr) } .gnu.version : { *(.gnu.version) } .gnu.version_d : { *(.gnu.version_d) } .dynamic : { *(.dynamic) } :all :dyn .text : { *(.text*) *(.rodata*) } :all time_ = 0x1000; /DISCARD/ : { *(.note*) *(.comment) *(.eh_frame*) } }
PHDRS { all PT_LOAD FLAGS(5) FILEHDR PHDRS; dyn PT_DYNAMIC FLAGS(4); }

VERSION { LINUX_2.6 { global: __vdso_clock_gettime; __vdso_gettimeofday; __vdso_time; __vdso_clock_getres; __vdso_getcpu; local: *; }; }
