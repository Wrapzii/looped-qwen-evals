

Looking at this problem, I need to understand the validation constraints and solve for the free variables in each key.

**Alphabet indices:** A=0, B=1, C=2, D=3, E=4, F=5, G=6, H=7, J=8, K=9, L=10, M=11, N=12, P=13, Q=14, R=15, S=16, T=17, U=18, V=19, W=20, X=21, Y=22, Z=23, 2=24, 3=25, 4=26, 5=27, 6=28, 7=29, 8=30, 9=31

**Constraints on the 12 characters v[0]..v[11]:**
1. `sum(v[0..3]) % 32 == v[11]`
2. `(v[4]*v[5]+v[6]) % 32 == v[10]`
3. Rolling hash of v[0..7] mod 31 == v[8]
4. `v[9] == v[0] ^ v[7]`

For each key, the first group is fixed, so I choose v[4..7] = 0 (AAAA) and compute the rest.

**k1: LUMA-????-????** → v[0..3] = [10,18,11,0]
- sum=39, 39%32=7 → v[11]=H
- Hash: 10→26→7→18→2→14→5→4 → v[8]=E
- v[9]=10^0=10→L, v[10]=0→A
- **LUMA-AAAA-ELAH**

**k2: BNCH-????-????** → v[0..3] = [1,12,2,7]
- sum=22, 22%32=22 → v[11]=Y
- Hash: 1→19→11→22→30→24→13→29 → v[8]=7
- v[9]=1^0=1→B, v[10]=0→A
- **BNCH-AAAA-7BAY**

**k3: ZZZZ-????-????** → v[0..3] = [23,23,23,23]
- sum=92, 92%32=28 → v[11]=6
- Hash: 23→29→20→8→25→20→16→19 → v[8]=V
- v[9]=23^0=23→Z, v[10]=0→A
- **ZZZZ-AAAA-VZA6**

**k4: ????-9999-????** → v[4..7] = [31,31,31,31]
- Picking v[0..3]=[0,0,0,0]: sum=0 → v[11]=A
- Hash: 0→0→0→0→0→0→0→0 → v[8]=A
- v[9]=0^31=31→9, v[10]=(31·31+31)%32=0→A
- **AAAA-9999-A99A**

```json
{"k1": "LUMA-AAAA-ELAH", "k2": "BNCH-AAAA-7BAY", "k3": "ZZZZ-AAAA-VZA6", "k4": "AAAA-9999-A99A"}
```