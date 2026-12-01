An old field cipher works on uppercase A-Z only. You captured these plaintext/ciphertext pairs (each message encrypted independently with the same key):

- `ATTACKATDAWN` -> `HVMHMHMVPPHF`
- `MEETMEBYTHEOAK` -> `AGXTRIGFQXOVDH`
- `SENDMOREFUELNOW` -> `KPXZXYQFNXBHYHU`

Work out how the cipher works and decrypt `RGAALPAXGWUWLJMYACF`. Also give the key as the list of per-position letter shifts (0-25) that repeats.

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"plaintext": "<A-Z string>", "shifts": [<int>, ...]}
```
