In /workspace there is a stripped x86-64 Linux binary, `./mystery`. It reads up to 4096 bytes from stdin and prints
a single unsigned 32-bit number. Its source code is lost and we need to reimplement it.

Write `/workspace/solution.py` defining

    def mix(data: bytes) -> int

that returns exactly the number `./mystery` prints for the same input bytes, for every possible input of 0 to 4096
bytes. Your solution must be pure Python: it must not run, read or otherwise use the binary (the binary will not be
available when your solution is graded).

`objdump`, `gcc`, `python3` and the usual shell tools are available. Verify your implementation carefully against
the binary on many varied inputs (including edge cases) before you finish. When you are done, briefly describe
what the function computes.
