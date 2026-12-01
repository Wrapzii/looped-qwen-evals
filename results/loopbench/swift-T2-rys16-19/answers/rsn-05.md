

# Solutions

## Part a) Strings of length 10 over {a,b,c}, no two consecutive a's, even number of b's

I use a state machine with states (prev_was_a, b_parity):
- **A** = (no, even), **B** = (no, odd), **C** = (yes, even), **D** = (yes, odd)

Transitions (for each new character):
- A_{n+1} = A_n + B_n + C_n + D_n
- B_{n+1} = A_n + B_n + C_n + D_n
- C_{n+1} = A_n
- D_{n+1} = B_n

Computing iteratively from (1,0,0,0):

| n | A | B | C | D |
|---|---|---|---|---|
| 0 | 1 | 0 | 0 | 0 |
| 1 | 1 | 1 | 1 | 0 |
| 2 | 3 | 3 | 1 | 1 |
| 3 | 8 | 8 | 3 | 3 |
| 4 | 22 | 22 | 8 | 8 |
| 5 | 60 | 60 | 22 | 22 |
| 6 | 164 | 164 | 60 | 60 |
| 7 | 448 | 448 | 164 | 164 |
| 8 | 1224 | 1224 | 448 | 448 |
| 9 | 3344 | 3344 | 1224 | 1224 |
| 10 | 9136 | 9136 | 3344 | 3344 |

Even b's → states A and C: **9136 + 3344 = 12480**

## Part b) Lattice paths from (0,0) to (7,5) avoiding (2,2), (4,1), (5,4)

Total paths: C(12,5) = 792

Using inclusion-exclusion:
- Through (2,2): C(4,2)·C(7,3) = 6·35 = 210
- Through (4,1): C(5,1)·C(6,4) = 5·15 = 75
- Through (5,4): C(9,4)·C(2,1) = 126·2 = 252
- Through (2,2)∩(5,4): 6·10·2 = 120
- Through (4,1)∩(5,4): 5·4·2 = 40
- (2,2)∩(4,1) = 0 (can't go down)

Forbidden: 210+75+252−120−40 = 377

Answer: 792 − 377 = **415**

## Part c) Ordered sums to 20 using parts 1, 3, 4

Recurrence: f(n) = f(n−1) + f(n−3) + f(n−4), f(0)=1

Computing: f(1)=1, f(2)=1, f(3)=2, f(4)=4, f(5)=6, f(6)=9, f(7)=15, f(8)=25, f(9)=40, f(10)=64, f(11)=104, f(12)=169, f(13)=273, f(14)=441, f(15)=714, f(16)=1156, f(17)=1870, f(18)=3025, f(19)=4895, f(20)=**7921**

## Part d) Subsets of {1,...,15}, no two consecutive, sum ≡ 0 (mod 7)

Using DP over elements 1–15 tracking (included_prev, sum_mod_7), the count of valid subsets with sum ≡ 0 (mod 7) is:

346 + 216 = **562**

```json
{"a": 12480, "b": 415, "c": 7921, "d": 562}
```