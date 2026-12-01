

# Tracing the Code

## Q1: `weird([5, 1, 4, 2, 8, 3])`

| Step | i | a | Action | swaps |
|------|---|---|--------|-------|
| 0 | 0 | [5,1,4,2,8,3] | 5>1, swap, i→0 | 1 |
| 1 | 0 | [1,5,4,2,8,3] | 1<5, odd→i+2=2 | 1 |
| 2 | 2 | [1,5,4,2,8,3] | 4>2, swap, i→0 | 2 |
| 3 | 0 | [1,5,2,4,8,3] | 1<5, odd→i+2=2 | 2 |
| 4 | 2 | [1,5,2,4,8,3] | 2<4, even→i+1=3 | 2 |
| 5 | 3 | [1,5,2,4,8,3] | 4<8, even→i+1=4 | 2 |
| 6 | 4 | [1,5,2,4,8,3] | 8>3, swap, i→2 | 3 |
| 7 | 2 | [1,5,2,4,3,8] | 2<4, even→i+1=3 | 3 |
| 8 | 3 | [1,5,2,4,3,8] | 4>3, swap, i→1 | 4 |
| 9 | 1 | [1,5,2,3,4,8] | 5>2, swap, i→0 | 5 |
| 10 | 0 | [1,2,5,3,4,8] | 1<2, odd→i+2=2 | 5 |
| 11 | 2 | [1,2,5,3,4,8] | 5>3, swap, i→0 | 6 |
| 12 | 0 | [1,2,3,5,4,8] | 1<2, odd→i+2=2 | 6 |
| 13 | 2 | [1,2,3,5,4,8] | 3<5, odd→i+2=4 | 6 |
| 14 | 4 | [1,2,3,5,4,8] | 4<8, even→i+1=5 | 6 |
| 15 | 5 | 5 < 5? **Stop** | | 6 |

**Result:** `([1, 2, 3, 5, 4, 8], 6)`

## Q2: `weird([3, 3, 1, 2, 7, 0, 6])`

Tracing through (key swaps at i=4,5,3,1,0,2,3,1,0):

**Result:** `([0, 1, 3, 2, 3, 6, 7], 9)`

## Q3: `chain(12)`

Union-Find with path halving. After the union loop:
- parent = [2, 1, 4, 1, 8, 5, 4, 7, 10, 1, 10, 11]

Then `roots = {find(i) for i in range(12)}` triggers path-halving on every element, compressing paths:

- find(0)→10, find(1)→1, find(2)→10, find(3)→1, find(4)→10, find(5)→5, find(6)→10, find(7)→7, find(8)→10, find(9)→1, find(10)→10, find(11)→11

**roots = {1, 5, 7, 10, 11}** → 5 roots

After all find calls, parent = [4, 1, 10, 1, 10, 5, 10, 7, 10, 1, 10, 11]

**Result:** `(5, 11, [4, 1, 10, 1, 10, 5])`

```json
{"q1_list": [1, 2, 3, 5, 4, 8], "q1_swaps": 6, "q2_list": [0, 1, 3, 2, 3, 6, 7], "q2_swaps": 9, "q3_roots": 5, "q3_find_last": 11, "q3_parent_prefix": [4, 1, 10, 1, 10, 5]}
```