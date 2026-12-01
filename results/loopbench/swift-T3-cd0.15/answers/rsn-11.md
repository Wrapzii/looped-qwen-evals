

Looking at this problem, I need to compute Sprague-Grundy values for single piles under the rules:
- Remove 1, 3, or 4 stones from a pile
- Split a pile into two non-empty piles of **different** sizes

## Computing Grundy Values for Single Piles

**G(0) = 0** (no pile)

**G(1):** Remove 1 → empty. Options: {0}. → **G(1) = 1**

**G(2):** Remove 1 → G(1)=1. No split (1+1 same size). Options: {1}. → **G(2) = 0**

**G(3):** Remove 1→G(2)=0, Remove 3→G(0)=0, Split 1+2→1⊕0=1. Options: {0,1}. → **G(3) = 2**

**G(4):** Remove 1→2, Remove 3→1, Remove 4→0, Split 1+3→1⊕2=3. Options: {0,1,2,3}. → **G(4) = 4**

**G(5):** Remove 1→4, Remove 3→0, Remove 4→1, Split 1+4→5, 2+3→2. Options: {0,1,2,4,5}. → **G(5) = 3**

**G(6):** Remove 1→3, Remove 3→2, Remove 4→0, Split 1+5→2, 2+4→4. Options: {0,2,3,4}. → **G(6) = 1**

**G(7):** Remove 1→1, Remove 3→4, Remove 4→2, Split 1+6→0, 2+5→3, 3+4→6. Options: {0,1,2,3,4,6}. → **G(7) = 5**

**G(8):** Remove 1→5, Remove 3→3, Remove 4→4, Split 1+7→4, 2+6→1, 3+5→1. Options: {1,3,4,5}. → **G(8) = 0**

**G(9):** Remove 1→0, Remove 3→1, Remove 4→3, Split 1+8→1, 2+7→5, 3+6→3, 4+5→7. Options: {0,1,3,5,7}. → **G(9) = 2**

**G(10):** Remove 1→2, Remove 3→5, Remove 4→1, Split 1+9→3, 2+8→0, 3+7→7, 4+6→5. Options: {0,1,2,3,5,7}. → **G(10) = 4**

**G(11):** Remove 1→4, Remove 3→0, Remove 4→5, Split 1+10→5, 2+9→2, 3+8→2, 4+7→1, 5+6→2. Options: {0,1,2,4,5}. → **G(11) = 3**

**G(12):** Remove 1→3, Remove 3→2, Remove 4→0, Split 1+11→2, 2+10→4, 3+9→0, 4+8→4, 5+7→6. Options: {0,2,3,4,6}. → **G(12) = 1**

**G(13):** Remove 1→1, Remove 3→4, Remove 4→2, Split 1+12→0, 2+11→3, 3+10→6, 4+9→6, 5+8→3, 6+7→4. Options: {0,1,2,3,4,6}. → **G(13) = 5**

## Evaluating Each Position

| Position | XOR of Grundy values | Result |
|----------|---------------------|--------|
| p7 | G(7)=5 | ≠0 → **first** |
| p10 | G(10)=4 | ≠0 → **first** |
| p5_6 | 3⊕1=2 | ≠0 → **first** |
| p8_9_11 | 0⊕2⊕3=1 | ≠0 → **first** |
| p2_2_13 | 0⊕0⊕5=5 | ≠0 → **first** |

```json
{"p7": "first", "p10": "first", "p5_6": "first", "p8_9_11": "first", "p2_2_13": "first", "grundy12": 1}
```