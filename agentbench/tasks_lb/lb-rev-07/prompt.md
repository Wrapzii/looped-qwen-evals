Below is the x86-64 disassembly (GCC, System V ABI, AT&T syntax) of a small C function compiled with -O2. The C source is not available.

C signature: `long h(const int *a, int n)`

```asm
0000000000000000 <h>:
   0:	test   %esi,%esi
   2:	jle    58 <h+0x58>
   4:	movslq %esi,%rsi
   7:	xor    %ecx,%ecx
   9:	xor    %eax,%eax
   b:	xor    %r9d,%r9d
   e:	xchg   %ax,%ax
  10:	imul   $0xaaaaaaab,%ecx,%r8d
  17:	mov    (%rdi,%rcx,4),%edx
  1a:	mov    %edx,%r10d
  1d:	sub    $0x55555556,%r8d
  24:	neg    %r10d
  27:	cmp    $0x55555555,%r8d
  2e:	cmovb  %r10d,%edx
  32:	movslq %edx,%rdx
  35:	add    %rdx,%rax
  38:	mov    $0x0,%edx
  3d:	cmovs  %rdx,%rax
  41:	cmp    %rax,%r9
  44:	cmovl  %rax,%r9
  48:	add    $0x1,%rcx
  4c:	cmp    %rcx,%rsi
  4f:	jne    10 <h+0x10>
  51:	mov    %r9,%rax
  54:	ret
  55:	nopl   (%rax)
  58:	xor    %r9d,%r9d
  5b:	mov    %r9,%rax
  5e:	ret
```

1. Write an equivalent Python function `h(a: list[int]) -> int` in a ```python block. The Python version takes the array as a list (n == len(a)); values are small so no overflow occurs. It will be run on hidden inputs and must match the compiled code exactly.
2. What does the C function return for:
   - `h({5,-2,3,4,-10,8,1}, 7)`
   - `h({-1,-2,-3,7,7,7}, 6)`


When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"q1": <int>, "q2": <int>}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.