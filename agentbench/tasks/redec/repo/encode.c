#include <stdint.h>
#include <stdio.h>

static unsigned char in[1 << 20], out[(1 << 20) * 2 + 64];
static size_t on;
static uint8_t key;

static void put(uint8_t b) { out[on++] = b; }
static void data(uint8_t p) {
    put(p ^ key);
    key = (uint8_t)(key * 33u + p + 1u);
}

int main(void) {
    size_t n = fread(in, 1, sizeof in, stdin), i = 0;
    unsigned sum = 0;
    put('Q'), put('X'), put('1');
    for (size_t v = n;; v >>= 7) {  /* LEB128 length */
        if (v < 0x80) { put((uint8_t)v); break; }
        put((uint8_t)(0x80 | (v & 0x7f)));
    }
    key = 0x5a;
    for (size_t k = 0; k < n; k++) sum += in[k];
    while (i < n) {
        size_t r = 1;
        while (i + r < n && in[i + r] == in[i] && r < 130) r++;
        if (r >= 4) {
            put((uint8_t)(0x80 | (r - 4)));
            data(in[i]);
            i += r;
            continue;
        }
        size_t j = i;
        while (j < n && j - i < 128) {
            size_t q = 1;
            while (j + q < n && in[j + q] == in[j] && q < 4) q++;
            if (q >= 4) break;
            j++;
        }
        put((uint8_t)(j - i - 1));
        for (size_t k = i; k < j; k++) data(in[k]);
        i = j;
    }
    put((uint8_t)(sum & 0xff));
    fwrite(out, 1, on, stdout);
    return 0;
}
