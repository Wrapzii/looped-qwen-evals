"""Reference encoder (mirrors encode.c) and decoder for the redec task."""


def encode(s: bytes) -> bytes:
    out = bytearray(b"QX1")
    v = len(s)
    while True:
        if v < 0x80:
            out.append(v)
            break
        out.append(0x80 | (v & 0x7F))
        v >>= 7
    key = 0x5A

    def data(p):
        nonlocal key
        out.append(p ^ key)
        key = (key * 33 + p + 1) & 0xFF

    n, i = len(s), 0
    while i < n:
        r = 1
        while i + r < n and s[i + r] == s[i] and r < 130:
            r += 1
        if r >= 4:
            out.append(0x80 | (r - 4))
            data(s[i])
            i += r
            continue
        j = i
        while j < n and j - i < 128:
            q = 1
            while j + q < n and s[j + q] == s[j] and q < 4:
                q += 1
            if q >= 4:
                break
            j += 1
        out.append(j - i - 1)
        for k in range(i, j):
            data(s[k])
        i = j
    out.append(sum(s) & 0xFF)
    return bytes(out)


def decode(b: bytes) -> bytes:
    if b[:3] != b"QX1":
        raise ValueError("magic")
    i, n, shift = 3, 0, 0
    while True:
        if i >= len(b) or shift > 63:
            raise ValueError("length")
        c = b[i]
        i += 1
        n |= (c & 0x7F) << shift
        shift += 7
        if c < 0x80:
            break
    out, key = bytearray(), 0x5A

    def take():
        nonlocal i, key
        if i >= len(b) - 1:
            raise ValueError("truncated")
        p = b[i] ^ key
        i += 1
        key = (key * 33 + p + 1) & 0xFF
        return p

    while len(out) < n:
        if i >= len(b) - 1:
            raise ValueError("truncated")
        h = b[i]
        i += 1
        if h & 0x80:
            out += bytes([take()]) * ((h & 0x7F) + 4)
        else:
            for _ in range(h + 1):
                out.append(take())
    if len(out) != n or i != len(b) - 1 or b[i] != sum(out) & 0xFF:
        raise ValueError("check")
    return bytes(out)
