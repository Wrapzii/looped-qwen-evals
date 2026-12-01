Below is the x86-64 disassembly (GCC, System V ABI, AT&T syntax) of a small C function compiled with -O2. The C source is not available.

C signature: `int ds(int a)`

```asm
0000000000000000 <ds>:
   0:	mov    %edi,%edx
   2:	test   %edi,%edi
   4:	js     58 <ds+0x58>
   6:	mov    $0x0,%r9d
   c:	je     51 <ds+0x51>
   e:	mov    $0x1,%r8d
  14:	xor    %r9d,%r9d
  17:	mov    $0xcccccccd,%r10d
  1d:	nopl   (%rax)
  20:	mov    %edx,%eax
  22:	mov    %edx,%ecx
  24:	imul   %r10,%rax
  28:	shr    $0x23,%rax
  2c:	lea    (%rax,%rax,4),%esi
  2f:	add    %esi,%esi
  31:	sub    %esi,%ecx
  33:	imul   %r8d,%ecx
  37:	neg    %r8d
  3a:	add    %ecx,%r9d
  3d:	mov    %edx,%ecx
  3f:	mov    %eax,%edx
  41:	cmp    $0x9,%ecx
  44:	ja     20 <ds+0x20>
  46:	mov    %r9d,%eax
  49:	neg    %eax
  4b:	test   %edi,%edi
  4d:	cmovs  %eax,%r9d
  51:	mov    %r9d,%eax
  54:	ret
  55:	nopl   (%rax)
  58:	neg    %edx
  5a:	jmp    e <ds+0xe>
```

1. Write an equivalent Python function `ds(a: int) -> int` in a ```python block. Return a signed int (results always fit). It will be run on hidden inputs and must match the compiled code exactly.
2. What does the C function return for:
   - `ds(918273)`
   - `ds(-4096)`


When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"q1": <int>, "q2": <int>}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.