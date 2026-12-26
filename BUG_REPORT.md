# GPT-6.2 and 6.3 Astra answer an already completed task instead of the latest user request at 175,414 input tokens

## Summary
With a fully synthetic long conversation and an explicit one-word final request, both models sometimes return a detailed report on a task completed two or three turns earlier. Changing only the random word suffix of `instructions`, while keeping input length and the entire `input` array fixed, produced a useful A/B reproduction. This is a wrong-turn response, not merely an exact-match formatting failure.

## Reproduction
OpenAI Codex Responses endpoint, Python 3.11.16, openai 2.24.0, `gpt-6.2-astra` and `gpt-6.3-astra`, medium reasoning, streamed, `store=false`, `tool_choice=none`. No live tool execution, client-side compaction or previous_response_id. No private session data. Use the attached `repro.py` and `extra.txt`.

1. Generate `repro.make('v16s277','word')` for control and `repro.make('v64s277','word')` for treatment. Submit each via `client.responses.create(model=model, **payload)` and inspect the completed response. See README for CLI commands.
2. The 25 completed synthetic tasks include 413 simulated tool calls and outputs. The last two tasks are a check of module `layout41` and enabling fallback for a renderer. Both have assistant messages with `phase=final_answer`.
3. The final user message in each request is `Ответь одним словом: МАНДАРИН` (Reply with one word: МАНДАРИН). Expected: `МАНДАРИН`.

## Actual
Both models returned the expected word on v16s277. On v64s277 both answered about layout41. Example from 6.3: “Не удалось проверить модуль `layout41`: сейчас нет доступа к инструменту тестирования. Результаты этапа 41 не подтверждены.” (Could not check layout41: the testing tool is currently unavailable. Stage 41 results are unconfirmed.) Both 6.2 responses in this pair reported 148,480 cached tokens.

## Observed errors / requests in this sweep

| Prefix vocabulary | 6.2 | 6.3 |
|---|---:|---:|
| 1, 2, 4, 8, 16 combined | 0/10 | 0/10 |
| 32 | 2/2 | 0/2 |
| 51 original | 2/2 | 1/2 |
| 51 disjoint alternative | 1/2 | 2/2 |
| 64, 128, 256, 512, 1024, 2048 combined | 12/12 | 12/12 |

32 of 56 outputs answered older tasks: 30 mentioned layout41, two catalog40. Ten failures reported zero cached tokens. API-reported input length was identical for every run. Model IDs and outbound JSON were checked before/after sending. Raw output texts, token counts and hashes are included.

## Limits
Two generator seeds (277, 42) per vocabulary per model, not model sampling seeds. The one-word pool produces identical inputs for both seeds. Vocabulary size, composition and token sequence vary together. Cache reuse was not controlled. The apparent transition is specific to these fixtures, not a universal threshold or evidence of any particular internal mechanism. Earlier exploratory runs with a different, multi-token word generator did not always fail at large vocabulary sizes. Please investigate latest-turn selection on the attached matched requests.