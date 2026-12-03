# Cassettes

Recorded model responses for the `ai-mapping` experiment, one `<provider>__<model>.jsonl` per model.
Each line holds the response text, token counts and latency, keyed by a hash of the provider, model,
settings, trial and prompt. The prompt text and any key are never stored.

Replay them offline: `uv run bridge-island experiment ai-mapping --provider replay`.
Record new ones with a live provider; see `docs/experiments.md`, section 5.
A cassette is not edited by hand: if the prompt code changes, its hashes stop matching and the
requests are skipped with a warning until it is recorded again.

## Recorded live runs

Recorded between 30 November and 3 December 2026 through the OpenAI-compatible endpoint of an
Azure AI Foundry resource (`OPENAI_BASE_URL`), so the provider field reads `openai`. Calls include
repair rounds.

| Cassette | Model and version | Deployment | Calls |
| --- | --- | --- | --- |
| `openai__Mistral-Large-3.jsonl` | Mistral-Large-3, version 1 | Global Standard | 4,866 |
| `openai__gpt-5-mini.jsonl` | gpt-5-mini, version 2025-08-07 | Global Standard, called by model name | 2,611 |
| `openai__DeepSeek-V4-Flash.jsonl` | DeepSeek-V4-Flash, version 2026-04-23 | Global Standard | 4,230 |
| `openai__gpt-5.2.jsonl` | gpt-5.2, version 2025-12-11 | Global Standard, called by model name | 2,524 |

gpt-5-mini rejects temperature 0; its runs recorded at the temperature-0 setting used its default
temperature of 1. The OpenAI-compatible path sends no output-token cap; the `max_tokens` value in
each key is the setting of the Anthropic path. The runs cover the plain and obfuscated variants
(seed 1), the perturbed variant with 100 cases per example (seed 1) at temperatures 0 and 1, a
confirmation set (seed 2, temperature 1) and, for the first three models, ten more temperature-1
samples on the first ten perturbed cases. A repeated prompt shares its key, so it has one recorded
answer.
