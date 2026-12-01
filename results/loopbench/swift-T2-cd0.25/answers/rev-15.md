

Looking at this problem, I need to understand the validation constraints and solve for the unknown characters in each key.

**Alphabet indices:** A=0, B=1, C=2, D=3, E=4, F=5, G=6, H=7, J=8, K=9, L=10, M=11, N=12, P=13, Q=14, R=15, S=16, T=17, U=18, V=19, W=20, X=21, Y=22, Z=23, 2=24, 3=25, 4=26, 5=27, 6=28, 7=29, 8=30, 9=31

**Constraints:**
1. `sum(v[0:4]) % 32 == v[11]`
2. `(v[4]*v[5] + v[6]) % 32 == v[10]`
3. Rolling hash of v[0:7] mod 31 == v[8]
4. `v[9] == v[0] ^ v[7]`

**Solving each key** (choosing A=0 for free variables where possible):

**k1 (LUMA-????-????):** v[0:4]=[10,18,11,0], sum=39, 39%32=7→H. With v[4:7]=[0,0,0,0]: v[10]=0→A, v[9]=10^0=10→L, hash gives v[8]=9→K.
→ `LUMA-AAAA-KLAH`

**k2 (BNCH-????-????):** v[0:4]=[1,12,2,7], sum=22, 22%32=22→Y. With v[4:7]=[0,0,0,0]: v[10]=0→A, v[9]=1^0=1→B, hash gives v[8]=29→7.
→ `BNCH-AAAA-7BAY`

**k3 (ZZZZ-????-????):** v[0:4]=[23,23,23,23], sum=92, 92%32=28→6. With v[4:7]=[0,0,0,0]: v[10]=0→A, v[9]=23^0=23→Z, hash gives v[8]=26→4.
→ `ZZZZ-AAAA-4ZA6`

**k4 (????-9999-????):** v[4:7]=[31,31,31,31]. With v[0:3]=[0,0,0,0]: sum=0, v[11]=0→A. (31·31+31)%32=992%32=0→A. v[9]=0^31=31→9. Hash of [0,0,0,0,31,31,31,31] all mod 31 = 0→A.
→ `AAAA-9999-A9AA`

```json
{"k1": "LUMA-AAAA-KLAH", "k2": "BNCH-AAAA-7BAY", "k3": "ZZZZ-AAAA-4ZA6", "k4": "AAAA-9999-A9AA"}
```