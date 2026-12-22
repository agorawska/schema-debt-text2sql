# Bielik chat-template check (2026-12-22)

Question: did the endpoint's chat template open a reasoning block (stray `</think>` in 70 of 72 first diagnostic
responses)?

- Template: `tools/bielik_v3.2_chat_template.jinja` in https://github.com/speakleash/bielik-tools (public copy; the
  file in the model repository is gated and was not compared).
- The harness sends no `reasoning_effort`, so the template uses `none`: the generation prompt ends with a closed
  `<think></think>` pair.
- Rendered prompt length minus logged `prompt_tokens`, 32 first-repetition trials, tokenizer of Bielik-11B-v2.3
  (the v3.2 tokenizer is gated): constant difference of 4 tokens with the default settings. This is the difference
  expected if `<think>` and `</think>` are single tokens in v3.2 (3 tokens each in v2.3).
- Alternatives do not fit: without the built-in system prompt 1,039 tokens off, plain ChatML 1,041-1,044, `low`
  158, `high` 168.
- With reasoning disabled, the developers' vLLM reasoning parser returns the whole output as content, so it would
  not have removed the text before the tag.

Conclusion: the endpoint used the published template with default settings; the model produced the reasoning text
itself. The template adds a built-in system prompt (about 1,000 tokens, including the current date) before the
study's system prompt.

Bound: of the 35 rejected first responses, 28 have exactly one SQL block after the tag; 10 of these trials
succeeded and 18 failed (at most 31 + 18 = 49 of 72).
