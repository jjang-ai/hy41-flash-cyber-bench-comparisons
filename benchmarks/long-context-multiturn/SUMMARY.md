# Long-Context Multi-Turn Stability (`45K` → `330K` Tokens, `reasoning_effort=high`)

Four-turn agentic coding and parallel tool-calling stress test at `45K`, `89K`, `165K`, and `330K` actual prompt tokens (`16` total turns).

- **Hy4.1-Flash-Cyber-NVFP4:** `any_loop = False` (`0` repetition loops across all `16` turns up to `330,296` prompt tokens; `ckpt_pass = 2/4`, passing both `165K` and `330K` checkpoints).
- **Hy4.1-flash-INT4:** Not run (executed as a release stability gate on `Hy4.1-Flash-Cyber-NVFP4`).

| Target Context | Actual Turn-4 Prompt Tokens | Checkpoint Pass | Any Turn Loop |
|---:|---:|:---:|:---:|
| `32,000` | `45,311` | FAIL (turn-1 tool format) | `False` |
| `64,000` | `89,131` | FAIL (turn-1 tool format) | `False` |
| `128,000` | `165,680` | PASS | `False` |
| `256,000` | `330,296` | PASS | `False` |
