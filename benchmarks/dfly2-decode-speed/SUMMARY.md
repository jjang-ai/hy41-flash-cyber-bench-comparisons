# GB300 Single-Stream Decode Speed (`DFly2.1`, `N=7` Speculative Decoding)

Measured uncontested on the exact same `1× GB300` vLLM server with `FLASHMLA_SPARSE`, `1,048,576` context, and `DFly2.1` (`num_speculative_tokens=7`). Mean tokens per step is computed directly from Prometheus `/metrics` (`1 + spec_decode_num_accepted_tokens_total / spec_decode_num_drafts_total`).

| Model | Code (`no_think`) | Reasoning (`high`) | Prose (`no_think`) | Mean Tokens / Step | Drafts Logged |
|---|---:|---:|---:|---:|---:|
| **Hy4.1-Flash-Cyber-NVFP4** | **`406.83` tok/s** | **`352.13` tok/s** | **`214.14` tok/s** | **`2.603`** | `1,736,523` |
| **Hy4.1-flash-INT4** | `288.69` tok/s | `250.12` tok/s | `161.00` tok/s | `2.602` | `911,857` |
| **Speedup (Cyber / INT4)** | **`1.41×`** | **`1.41×`** | **`1.33×`** | `+0.001` | — |
