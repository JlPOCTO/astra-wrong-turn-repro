# When Astra answers an earlier turn

The last user message asks for one word: **МАНДАРИН**. In 32 of 56 recorded responses, the model instead reported on a completed rendering task. All requests used the same synthetic chat history and 175,414 input tokens. Only the model and the random word suffix of `instructions` varied.

[Full report](BUG_REPORT.md) · [Request generator](repro.py) · [Recorded outputs](results/) · [Related Codex discussion](https://github.com/openai/codex/issues/18257)

![Errors out of two requests for each model and vocabulary. No errors at sizes 1–16; mixed results at 32 and 51; all wrong at 64–2048.](results.svg)

## Inspect the matched pair

| Prefix pool | GPT-6.2 Astra | GPT-6.3 Astra |
|---|---|---|
| 16 words | [МАНДАРИН](results/v16s277-word-6.2-a.json) | [МАНДАРИН](results/v16s277-word-6.3-a.json) |
| 64 words | [Report on layout41](results/v64s277-word-6.2-a.json) | [Report on layout41](results/v64s277-word-6.3-a.json) |

Both rows use generator seed 277. **This is a reproduction case, not a threshold or model ranking.** Pool size, word choice and sequence change together. Two seeds per pool are not enough to estimate a failure rate. The one-word pool yields identical inputs for both seeds. No real tools ran.

## Verify offline

From the repository root with Python 3.11 (no API calls):

```
python check.py
python repro.py v16s277 word 6.2 dry
python repro.py v64s277 word 6.2 dry
```
`check.py` verifies stored request hashes (SHA-256 of sorted JSON excluding model), fixture invariants and reported lengths. The four flags for each size are failures for (277,6.2), (277,6.3), (42,6.2), (42,6.3); then totals per model. The optional `python check.py dry` requires tiktoken (o200k_base) and checks tokenization offline. Size N takes the first N entries of a fixed list (original 51 followed by extra.txt); alt uses only first 51 from extra.txt. Extra entries sampled from CMUdict word forms, filtered to lowercase alphabetic single tokens preceded by a space. 26,780 draws with replacement. Fixture files are sufficient; no dictionary package needed.

Optional live: openai==2.24.0 and an authorized endpoint with access to these models and context length. SDK uses OPENAI_API_KEY and optional OPENAI_BASE_URL. Original run via OpenAI Codex; not assuming these models are available on every endpoint. Each non-dry command uses about 175k input tokens. Run from this directory, choose a fresh alphanumeric tag each time.

```
python repro.py v16s277 word 6.2 trial
python repro.py v64s277 word 6.2 trial
python repro.py v16s277 word 6.3 trial
python repro.py v64s277 word 6.3 trial
```
Live outputs are written to the current directory; the offline checker reads the archived results/ only. Exact match after stripping outer whitespace. No credentials or original chat required.