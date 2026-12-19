# bfide

## ide and tools for brainfuck

To run the ide:

1. clone the repo
2. run `go run .`
3. bob is your uncle

## Compiler

Run `python3.15 bfc.py --help` for more info

ONLY OUTPUTS LINUX x64 BINARIES!!!

## What the f*** brainf***??

[Yet another brainfuck reference.](https://brainfuck.org/brainfuck.html)

## Implementation Defined

There are a handful of things that are not specified in the original language specification, 
so there are differences between many brainfuck interpreters available.

This compiler attempts to be faithful to the original C compiler written for the Amiga.

The tape is a 1.5GB array of unsigned bytes that over/underflow.
The head does not wrap around, and will probably crash with a segmentation fault if exceeded.

`#` and other characters are not valid commands, and will be ignored.

Reads from stdin after EOF are ignored and will not modify the tape.

Compiled binaries with loops may not exceed 2GB. (good luck achieving that!) 

Unmatched `[`, or `]` will print a compiler warning but will be ignored in the final program.

### TODO: write better readme