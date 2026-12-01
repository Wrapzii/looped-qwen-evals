

Let \(G(n)\) be the Sprague-Grundy value of a single pile of size \(n\), with \(G(0)=0\).  
For \(n>0\), the options are:

- remove \(1,3,\) or \(4\) stones, giving \(G(n-k)\);
- split into two nonempty piles of different sizes \(a\) and \(n-a\), giving \(G(a)\oplus G(n-a)\).

Computing up to 13:

\[
\begin{array}{c|cccccccccccccc}
n & 0&1&2&3&4&5&6&7&8&9&10&11&12&13\\
\hline
G(n)&0&1&0&2&4&3&1&5&0&2&4&3&1&5
\end{array}
\]

So:

- \(p7\): \(G(7)=5 \neq 0\) → first
- \(p10\): \(G(10)=4 \neq 0\) → first
- \(p5\_6\): \(G(5)\oplus G(6)=3\oplus 1=2 \neq 0\) → first
- \(p8\_9\_11\): \(G(8)\oplus G(9)\oplus G(11)=0\oplus 2\oplus 3=1 \neq 0\) → first
- \(p2\_2\_13\): \(G(2)\oplus G(2)\oplus G(13)=0\oplus 0\oplus 5=5 \neq 0\) → first
- \(G(12)=1\)

```json
{"p7": "first", "p10": "first", "p5_6": "first", "p8_9_11": "first", "p2_2_13": "first", "grundy12": 1}
```