`/workspace/encode` is a stripped x86-64 Linux binary from an old system. It reads bytes from stdin (up to 1 MiB)
and writes an encoded form of them to stdout. We have archives of its output but lost the decoder and the source.

Write `/workspace/decode.py` defining

    def decode(blob: bytes) -> bytes

that returns the original input for any output of `./encode`. If `blob` is not a valid encoding (wrong header,
truncated, or corrupted so that it does not check out), `decode` must raise `ValueError` instead of returning
garbage. Pure Python only: the binary will not be available when your decoder is graded.

`objdump`, `gcc`, `python3` and the usual shell tools are available. Work out the format from the binary's code and
its behaviour, then test your decoder on many varied inputs (empty, short, long, repetitive, random) by
round-tripping through `./encode`. When you are done, describe the format.
