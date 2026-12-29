OFF = 0xffffffff80000000;
entry_ = start_linux - OFF; /* monitors that know PVH take the note instead */
ENTRY(entry_)
PHDRS { all PT_LOAD FLAGS(7); note PT_NOTE FLAGS(4); tls PT_TLS; }
SECTIONS {
  . = OFF + 0x1000000;
  .text : AT(ADDR(.text) - OFF) { KEEP(*(.text.start)) *(.text .text.*) } :all
  .note.pvh : AT(ADDR(.note.pvh) - OFF) { KEEP(*(.note.pvh)) } :all :note
  .rodata : AT(ADDR(.rodata) - OFF) { *(.rodata .rodata.*) } :all
  .init_array : { *(.init_array .init_array.*) } :all
  .data.rel.ro : AT(ADDR(.data.rel.ro) - OFF) { *(.data.rel.ro .data.rel.ro.*) *(.got .got.*) } :all
  .data : AT(ADDR(.data) - OFF) { *(.data .data.*) } :all
  .tdata : AT(ADDR(.tdata) - OFF) ALIGN(64) { tls_first = .; *(.tdata .tdata.*) tls_last = .; } :all :tls
  .tbss : AT(ADDR(.tbss) - OFF) { *(.tbss .tbss.*) tls_top = .; } :all :tls
  .bss : AT(ADDR(.bss) - OFF) { *(.bss .bss.*) *(COMMON) } :all
  end_ = .;
  tls_given = tls_last - tls_first;
  tls_size = (tls_top - tls_first + 63) & ~63;
  /DISCARD/ : { *(.eh_frame*) *(.comment) *(.note.GNU-stack) *(.gcc_except_table*) }
}
