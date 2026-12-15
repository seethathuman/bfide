#!/usr/bin/env python3
lazy import struct
lazy import os

import argparse

# compile_snippet brainfuck snippet
def compile_snippet(code: str) -> bytes:
    exe: list[int] = []
    in_loop = ''
    for op in code:
        if in_loop:
            pass
        match op:
            case '>':
                exe.append(0xFE) # INC
                exe.append(0xC0) # /0 EAX
            case '<':
                exe.append(0xFE)  # DEC
                exe.append(0xC8)  # /1 EAX
            case '+':
                exe.append(0xFE)  # INC
                exe.append(0x00)  # /0 [EAX]
            case '-':
                exe.append(0xFE)  # DEC
                exe.append(0x08)  # /1 [EAX]
            case '[':
                in_loop = ' '
            case _:
                print(op, end='')
    return bytes(exe)

# compile_snippet brainfuck code into ELF binary
def assemble_elf(code: str) -> bytes:
    exe = compile_snippet(code)

    elf_header = struct.pack(
        '<B3s BBB8x HHL QQQL HHH HHH',
        0x7F, 'ELF', # ELF magic

        0x02, # x64 binary
        0x01, # ELF version
        0x03, # linux ABI

        0x02, # executable file
        0x03, # x86
        0x01, # ELF version

        0x40000000, # entrypoint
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
        1, # load this segment into memory
        0b101, # RX
        0xB0, # file offset, [0x40 + (0x38 * 2)]
        0x40000000, # virtual address
        0, # physical address, unused
        len(exe), # bytes in the file
        len(exe), # bytes in memory
        0x1000, # alignment, page size
    )
    data_segment = struct.pack(
        '<LL QQQQQQ',
        1, # load this segment into memory
        0b110, # RW
        0, # file offset
        0, # virtual address
        0, # physical address, unused
        0, # bytes in the file
        0x3FFFFFFF, # bytes in memory
        0x1000, # alignment, page size
    )

    binary = elf_header + exe_segment + data_segment + exe
    return binary

def main():
    parser = argparse.ArgumentParser(
        prog="bfc.py",
        description="Compile brainfuck into x86-64 linux ELFs."
    )
    parser.add_argument(
        "input",
        default="",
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

    program = args.program
    while args.program == "":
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
