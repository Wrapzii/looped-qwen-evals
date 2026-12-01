

Looking at this problem, I need to understand the validation constraints and solve for the free variables in each key.

**Alphabet indices:** A=0, B=1, C=2, D=3, E=4, F=5, G=6, H=7, J=8, K=9, L=10, M=11, N=12, P=13, Q=14, R=15, S=16, T=17, U=18, V=19, W=20, X=21, Y=22, Z=23, 2=24, 3=25, 4=26, 5=27, 6=28, 7=29, 8=30, 9=31

**Constraints for a key `ABCD-EFGH-IJKL` (v[0]..v[11]):**
1. `sum(v[0:4]) % 32 == v[11]`
2. `(v[4]*v[5]+v[6]) % 32 == v[10]`
3. Rolling hash: `x=0; for c in v[0:8]: x=(x*7+c)%31; x == v[8]`
4. `v[9] == v[0] ^ v[7]`

For each key, I set the free middle-group characters to 0 (A) and computed the determined characters:

**k1 (LUMA-????-????):** v[0:4]=[10,18,11,0] → sum=39, 39%32=7→H. Rolling hash gives v[8]=4(E), v[9]=10^0=10(L), v[10]=0(A), v[11]=7(H)
→ `LUMA-AAAA-EALAH`

**k2 (BNCH-????-????):** v[0:4]=[1,12,2,7] → sum=22, 22%32=22→Y. Rolling hash gives v[8]=29(7), v[9]=1^0=1(B), v[10]=0(A), v[11]=22(Y)
→ `BNCH-AAAA-7BAY`

**k3 (ZZZZ-????-????):** v[0:4]=[23,23,23,23] → sum=92, 92%32=28→6. Rolling hash gives v[8]=19(V), v[9]=23^0=23(Z), v[10]=0(A), v[11]=28(6)
→ `ZZZZ-AAAA-VZA6`

**k4 (????-9999-????):** v[4:8]=[31,31,31,31]. Picking v[0:4]=[0,0,0,0] → sum=0, 0%32=0→A. (31·31+31)%32=992%32=0→A. Rolling hash all zeros→v[8]=0(A), v[9]=0^31=31(9), v[10]=0(A), v[11]=0(A)
→ `AAAA-9999-A9AA`

```json
{"k1": "LUMA-AAAA-EALAH", "k2": "BNCH-AAAA-7BAY", "k3": "ZZZZ-AAAA-VZA6", "k4": "AAAA-9999-A9AA"}
```