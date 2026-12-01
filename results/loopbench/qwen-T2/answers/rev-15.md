

Looking at this problem, I need to understand the validation constraints and solve for the unknown characters.

**Alphabet indices:** A=0, B=1, C=2, D=3, E=4, F=5, G=6, H=7, J=8, K=9, L=10, M=11, N=12, P=13, Q=14, R=15, S=16, T=17, U=18, V=19, W=20, X=21, Y=22, Z=23, 2=24, 3=25, 4=26, 5=27, 6=28, 7=29, 8=30, 9=31

**Constraints** (for 12 chars v[0]–v[11]):
- v[11] = sum(v[0..3]) % 32
- v[10] = (v[4]·v[5] + v[6]) % 32
- v[8] = iterative hash: x=(x·7+c)%31 over v[0..7]
- v[9] = v[0] ^ v[7]

**Strategy:** For each key, the first group is fixed. I'll set the middle group to `AAAA` (all zeros) to simplify, then compute the last group.

**k1: LUMA-**** (v=[10,18,11,0,...])**
- v[11] = 39%32 = 7→H, v[10]=0→A, v[9]=10^0=10→L, v[8]=9→K
- → `LUMA-AAAA-KLHA`

**k2: BNCH-**** (v=[1,12,2,7,...])**
- v[11] = 22%32 = 22→Y, v[10]=0→A, v[9]=1^0=1→B, v[8]=16→S
- → `BNCH-AAAA-SBYA`

**k3: ZZZZ-**** (v=[23,23,23,23,...])**
- v[11] = 92%32 = 28→6, v[10]=0→A, v[9]=23^0=23→Z, v[8]=2→C
- → `ZZZZ-AAAA-CZ6A`

**k4: ****-9999-**** (v[4..7]=31)**
- v[10] = (31·31+31)%32 = 992%32 = 0→A
- Picking v[0..3]=0: v[11]=0→A, v[9]=0^31=31→9, v[8]=0→A
- → `AAAA-9999-A9AA`

```json
{"k1": "LUMA-AAAA-KLHA", "k2": "BNCH-AAAA-SBYA", "k3": "ZZZZ-AAAA-CZ6A", "k4": "AAAA-9999-A9AA"}
```