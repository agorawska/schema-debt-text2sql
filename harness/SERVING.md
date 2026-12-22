# Serving of the self-deployed models

Hugging Face Inference Endpoints, North America, one replica (scaled to zero when idle), port 8000, private access.
Settings as shown by the endpoint pages on 2026-12-23; model revisions are the ones the endpoints pointed to.

| Model | Repository | Revision | Engine image | Instance | Endpoint created |
|---|---|---|---|---|---|
| ALIA | `BSC-LT/ALIA-40b-instruct-2606` | `70c037f` | `vllm/vllm-openai:v0.32.0` | 2x Nvidia A100 (160 GB) | 2026-12-01 |
| EuroLLM | `utter-project/EuroLLM-22B-Instruct-2512` | `e689d86` | `vllm/vllm-openai:v0.32.0` | 1x Nvidia RTX PRO 6000 Blackwell (96 GB) | 2026-12-09 |
| Bielik | `speakleash/Bielik-11B-v3.2-Instruct` | `78a0659` | `vllm/vllm-openai:v0.32.0` | Nvidia L40S, later 1x Nvidia A100 (80 GB) | 2026-12-10 |
| PLLuM | `CYFRAGOVPL/Llama-PLLuM-70B-chat-2512` | `8ee09f2` | `vllm/vllm-openai:latest` = v0.35.0 (custom container) | 4x Nvidia A100 (320 GB) | 2026-12-17 |

PLLuM launch arguments: `--model /repository --served-model-name pllum-70b CYFRAGOVPL/Llama-PLLuM-70B-chat-2512
--tensor-parallel-size 4 --max-model-len 32768`.

Bielik was billed for 322 minutes on the L40S and 11 minutes on the A100 in December 2026. The time of the switch was not
recorded; its last responses (2026-12-22, 18:08-18:21 UTC) belong to control queries only.

Longest conversation (prompt and response tokens, model's own tokenizer): ALIA 22,202; EuroLLM 29,009; Bielik 27,044;
PLLuM 16,432.

PLLuM needed a custom container because some files were missing from its Hugging Face repository. Its `--max-model-len` was
first set to 16384, which cut off the last response of one trial (M1_low, repetition 3, 2026-12-18; see
`analysis/results/repairs.csv`). It was then raised to 32768, and the trial was continued from that turn on 2026-12-21; it
failed before and after. No other logged response reached a length limit.

The other three endpoints used default settings, without custom launch arguments. No model revision or other setting was
changed during the study, apart from Bielik's instance.

Data type: the published weights of all four models are stored in bfloat16 (Hugging Face model metadata, checked on
2026-12-23), and no quantization or other data type was requested.

PLLuM's engine version is derived from Docker Hub, not from the endpoint's logs: on 2026-12-23 the `latest` tag pointed to the
same image as `v0.35.0` (linux/amd64 digest `sha256:2bc6605febd23ee04e059289f098f85346c403fb43c674df16279ed1aeb7d9ff`) and had
last been updated on 2026-12-09, before the endpoint was created.
