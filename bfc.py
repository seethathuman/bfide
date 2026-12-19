#!/usr/bin/env python3

from logging import log, ERROR, DEBUG
lazy import struct
lazy import os

import argparse

# compile_snippet brainfuck snippet
def compile_snippet(code: str) -> bytes:
    # Utility function for adding bytes
    def add(value: int | list[int], *args: int):
        if isinstance(value, int):
            value = [value]
        value.extend(args)
        exe.extend(value)

    exe: list[int] = []     # final executable code
    stack: list[int] = []   # offsets for loops.
    for op in code:
        match op:
            case '>':
                add(0x48, 0xFF) # INC
                add(0xC0)       # /0 EAX
            case '<':
                add(0x48, 0xFF) # DEC
                add(0xC8)       # /1 EAX
            case '+':
                add(0xFE)   # INC
                add(0x00)   # /0 [EAX]
            case '-':
                add(0xFE)   # DEC
                add(0x08)   # /1 [EAX]
            case '[':
                stack.append(len(exe))

                add(0x80)   # CMP      <-- cmp_addr
                add(0x38)   # /7 EAX,
                add(0x00)   # 0x00

                add(0x0F, 0x84) # JZ
                add([b for b in (0).to_bytes(4, byteorder="little")]) # rel32
            case ']':
                if not stack:
                    log(ERROR, f'Unmatched ] at 0x{len(exe)}')
                    continue

                cmp_addr = stack.pop()
                jmp_addr = len(exe)

                offset = (jmp_addr + 5) - cmp_addr
                skip_addr = offset - 9

                add(0xE9)   # JMP      <-- jmp_addr
                add([b for b in (-offset).to_bytes(4, byteorder="little", signed=True)])  # rel32


                exe[cmp_addr + 5:cmp_addr+9] = [b for b in skip_addr.to_bytes(4, byteorder="little")]
            case '.':
                add([0x90] * 10)

                add(0x48, 0x31) # XOR
                add(0xFF)       # RDI, RDI  ; clear rdi

                add(0x40, 0xB7)   # MOV DIL,  ; fd
                add(1)      # 1         ; stdout

                add(0x48, 0x96) # XCHG RAX, RSI ; rsi = *[]char

                add(0x48, 0x31) # XOR
                add(0xD2)   # RDX, RDX  ; clear rdx

                add(0x40, 0xB2)   # MOV DIL,  ; len=1
                add(1)      # 1

                add(0x48, 0x31) # XOR
                add(0xC0)   # RAX, RAX  ; clear rax

                add(0xB0)   # MOV Al,  ; syscall type
                add(1)      # 1         ; write

                add(0x0F, 0x05) # syscall

                add(0x48, 0x96) # XCHG RAX, RSI ; restore rax = *[]char
            case ',':
                add([0x90] * 10)

                add(0x48, 0x31) # XOR
                add(0xFF)       # RDI, RDI  ; clear rdi

                add(0x40, 0xB7)   # MOV DIL,  ; fd
                add(0)      # 0         ; stdin

                add(0x48, 0x96) # XCHG RAX, RSI ; rsi = *[]char

                add(0x48, 0x31) # XOR
                add(0xD2)   # RDX, RDX  ; clear rdx

                add(0x40, 0xB2)   # MOV DIL,  ; len=1
                add(1)      # 1

                add(0x48, 0x31) # XOR
                add(0xC0)   # RAX, RAX  ; clear rax

                add(0xB0)   # MOV Al,  ; syscall type
                add(0)      # 0        ; read

                add(0x0F, 0x05) # syscall

                add(0x48, 0x96) # XCHG RAX, RSI ; restore rax = *[]char
            case _:
                log(DEBUG, f'bad {op}')

    while stack:
        log(ERROR, f'Unmatched [ at 0x{stack.pop():x}')
    return bytes(exe)

# compile_snippet brainfuck code into ELF binary
def assemble_elf(code: str) -> bytes:
    exe = compile_snippet(code)

    exe_init = bytearray([
        0x48, 0xB8, # MOV
    ])
    exe_init.extend((0x1000_0000).to_bytes(8, byteorder="little"))

    exe_exit = bytearray([
        0x48, 0x0F, 0xB6,   # MOVzx             ; move the selected byte to RDI, sign extended
        0x38,               # RDI, byte [RAX]   ; RDI=return code

        0x48, 0x31, # XOR   ; clear rax
        0xC0,       # RAX, RAX

        0xB0,   # MOV Al,   ; syscall type
        60,     # 0x3C      ; exit

        0x0F, 0x05, # syscall
    ])

    exe = exe_init + exe + exe_exit

    elf_header = struct.pack(
        '<B3s BBBB 8x HHL QQQI HHH HHH',
        0x7F, b'ELF', # ELF magic

        0x02, # x64 binary
        0x01, # little endian
        0x01, # ELF version
        0x03, # linux ABI

        0x02, # executable file
        0x3E, # x86
        0x01, # ELF version

        0x8000_00B0, # entrypoint
        0x40, # program header table offset
        0, # section header table offset
        0, # processor specific flags, 0 for x86

        0x40, # elf header size
        0x38, # program header table entry size
        2, # program header table entry count

        0, # section header table entry size
        0, # section header table entry count
        0, # index of section that holds section names .shstrtab.
    )

    exe_segment = struct.pack(
        '<LL QQQQQQ',
        1,          # load this segment into memory
        0b101,      # RX
        0,          # file offset
        0x8000_0000,# virtual address
        0,          # physical address, unused
        len(exe),   # bytes in the file
        len(exe),   # bytes in memory
        0x1000,     # alignment, page size
    )
    data_segment = struct.pack(
        '<LL QQQQQQ',
        1,          # load this segment into memory
        0b110,      # RW
        0,          # file offset
        0x1000_0000,# virtual address
        0,          # physical address, unused
        0,          # bytes in the file
        0x5FFF_FFFF,# bytes in memory
        0x1000,     # alignment, page size
    )

    # header + program header + code
    binary = elf_header + exe_segment + data_segment + exe
    return binary

def main():
    parser = argparse.ArgumentParser(
        prog="bfc.py",
        description="Compile brainfuck into x86-64 linux ELFs."
    )
    parser.add_argument(
        "input",
        nargs="?",
        help="Input file path, or program code beginning with an '!'. Read from stdin if not provided.",
    )
    parser.add_argument(
        "--output",
        "-o",
        dest="output",
        default="a.out",
        help="Output path",
    )

    args = parser.parse_args()

    program = ""
    if args.input:
        if args.input.startswith("!"):
            program += args.input
        else:
            with open(args.input, "r") as f:
                program += f.read()
    else:
        while True:
            try:
                program += input()
            except EOFError:
                break

    data = assemble_elf(program)
    with open(args.output, "wb") as f:
        f.write(data)
    os.chmod(args.output, 0o777)


if __name__ == "__main__":
    main()
