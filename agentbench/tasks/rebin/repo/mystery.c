#include <stdint.h>
#include <stdio.h>

static uint32_t mix(const unsigned char *s, size_t n) {
    uint32_t h = 0x9e3779b9u, acc = 0;
    for (size_t i = 0; i < n; i++) {
        unsigned c = s[i];
        if (c >= 'a' && c <= 'z') c -= 32;
        if (i % 4 == 3) h ^= h >> 13;
        h = (h ^ c) * 0x01000193u;
        h = (h << 7) | (h >> 25);
        if (c == ',') {
            acc += h & 0xffffu;
            h = 0x9e3779b9u + (uint32_t)i;
        }
    }
    return h ^ acc ^ (uint32_t)n;
}

int main(void) {
    static unsigned char buf[4096];
    size_t n = fread(buf, 1, sizeof buf, stdin);
    printf("%u\n", mix(buf, n));
    return 0;
}
