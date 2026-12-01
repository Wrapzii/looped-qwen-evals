

Tracing each function step by step:

**Q1: `weird([5, 1, 4, 2, 8, 3])`**
- i=0: 5>1 swap → [1,5,4,2,8,3], swaps=1, i=0
- i=0: 1≤5, odd → i=2
- i=2: 4>2 swap → [1,5,2,4,8,3], swaps=2, i=0
- i=0: 1≤5, odd → i=2
- i=2: 2≤4, even → i=3
- i=3: 4≤8, even → i=4
- i=4: 8>3 swap → [1,5,2,4,3,8], swaps=3, i=2
- i=2: 2≤4, even → i=3
- i=3: 4>3 swap → [1,5,2,3,4,8], swaps=4, i=1
- i=1: 5>2 swap → [1,2,5,3,4,8], swaps=5, i=0
- i=0: 1≤2, odd → i=2
- i=2: 5>3 swap → [1,2,3,5,4,8], swaps=6, i=0
- i=0: 1≤2, odd → i=2
- i=2: 3≤5, odd → i=4
- i=4: 4≤8, even → i=5 → loop ends

Result: `[1, 2, 3, 5, 4, 8]`, 6 swaps.

**Q2: `weird([3, 3, 1, 2, 7, 0, 6])`**
- i=0: 3≤3, odd → i=2
- i=2: 1≤2, odd → i=4
- i=4: 7>0 swap → [3,3,1,2,0,7,6], swaps=1, i=2
- i=2: 1≤2, odd → i=4
- i=4: 0≤7, even → i=5
- i=5: 7>6 swap → [3,3,1,2,0,6,7], swaps=2, i=3
- i=3: 2>0 swap → [3,3,1,0,2,6,7], swaps=3, i=1
- i=1: 3>1 swap → [3,1,3,0,2,6,7], swaps=4, i=0
- i=0: 3>1 swap → [1,3,3,0,2,6,7], swaps=5, i=0
- i=0: 1≤3, odd → i=2
- i=2: 3>0 swap → [1,3,0,3,2,6,7], swaps=6, i=0
- i=0: 1≤3, odd → i=2
- i=2: 0≤3, even → i=3
- i=3: 3>2 swap → [1,3,0,2,3,6,7], swaps=7, i=1
- i=1: 3>0 swap → [1,0,3,2,3,6,7], swaps=8, i=0
- i=0: 1>0 swap → [0,1,3,2,3,6,7], swaps=9, i=0
- i=0: 0≤1, even → i=1
- i=1: 1≤3, odd → i=3
- i=3: 2≤3, even → i=4
- i=4: 3≤6, odd → i=6 → loop ends

Result: `[0, 1, 3, 2, 3, 6, 7]`, 9 swaps.

**Q3: `chain(12)`**
Union operations (i=2..11):
- i=2 (even): parent[0]=2
- i=3 (div3): parent[3]=1
- i=4 (even): parent[2]=4
- i=6 (div3): parent[6]=4
- i=8 (even): parent[4]=8
- i=9 (div3): parent[9]=1
- i=10 (even): parent[8]=10

Final parent: `[2, 1, 4, 1, 8, 5, 4, 7, 10, 1, 10, 11]`
Roots: {0, 1, 5, 7, 10, 11} → 6 roots; find(11)=11.

```json
{"q1_list": [1, 2, 3, 5, 4, 8], "q1_swaps": 6, "q2_list": [0, 1, 3, 2, 3, 6, 7], "q2_swaps": 9, "q3_roots": 6, "q3_find_last": 11, "q3_parent_prefix": [2, 1, 4, 1, 8, 5]}
```