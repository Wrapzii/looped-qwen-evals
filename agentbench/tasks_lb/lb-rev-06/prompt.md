Below is the x86-64 disassembly (GCC, System V ABI, AT&T syntax) of a small C function compiled with -O2. The C source is not available.

C signature: `unsigned g(unsigned x)`

```asm
0000000000000000 <g>:
   0:	mov    %edi,%ecx
   2:	add    %edi,%edi
   4:	shr    $1,%ecx
   6:	and    $0xaaaaaaaa,%edi
   c:	and    $0x55555555,%ecx
  12:	or     %edi,%ecx
  14:	mov    %ecx,%edi
  16:	rol    $0x7,%edi
  19:	test   %ecx,%ecx
  1b:	je     35 <g+0x35>
  1d:	mov    %edi,%edx
  1f:	xor    %ecx,%ecx
  21:	nopl   0x0(%rax)
  28:	lea    -0x1(%rdx),%esi
  2b:	add    $0x1,%ecx
  2e:	and    %esi,%edx
  30:	jne    28 <g+0x28>
  32:	imul   %ecx,%ecx
  35:	mov    %edi,%eax
  37:	shr    $0xd,%eax
  3a:	xor    %edi,%eax
  3c:	xor    %ecx,%eax
  3e:	ret
```

1. Write an equivalent Python function `g(x: int) -> int` in a ```python block. Return the value as an unsigned 32-bit integer. It will be run on hidden inputs and must match the compiled code exactly.
2. What does the C function return for:
   - `g(1)`
   - `g(240)`


When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"q1": <int>, "q2": <int>}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.