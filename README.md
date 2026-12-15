# Piano LLM SFT pilot

Initial Qwen3.5-4B LoRA warm-up on small procedural Strudel tasks.

- 256 training, 32 validation, 32 test examples; seed 42.
- Four families: ordered pitches, reverse, transpose, serialized MIDI-event reconstruction.
- One cycle = four beats; numeric MIDI pitches; piano instrument.
- Source pitch tuples are disjoint. Shared task templates make this an IID pipeline pilot, not an OOD research benchmark.
- All 320 reference programs are executed against the installed Strudel runtime and checked against independently calculated note events.
- Training is capped at 32 updates: two epochs, batch 16, LoRA rank 16, learning rate 2e-4.
- No RL or Harbor rollout training in this pilot.

## Commands

```sh
python3 scripts/build_data.py
python3 scripts/validate_data.py
.venv/bin/python scripts/train_sft.py
.venv/bin/python scripts/train_sft.py --launch
```

The dry run builds/tokenizes data without launching paid training. Training uses the existing TINKER_API_KEY environment variable; never place keys in source files.

The Node executor accepts a restricted expression grammar. It is a pilot validation tool, not a general-purpose secure sandbox. Use Harbor isolation for unrestricted agent programs.

## Reproducibility

Python dependencies are pinned in `requirements.lock`; Node dependencies in `package-lock.json`.
The official Qwen text tokenizer is pinned to revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a` and loaded via its `tokenizer.json` backend, using the cookbook Qwen3.5 non-thinking renderer. This avoids importing unrelated Transformers model implementations. The tokenizer is downloaded through Hugging Face on first use; set `HF_HUB_OFFLINE=1` after caching it.

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.lock
npm ci
.venv/bin/python scripts/evaluate.py --name baseline --limit 16
```

Training artifacts and checkpoint paths are written under `runs/qwen35-4b-sft-pilot/`. Use the final `sampler_path` in `checkpoints.jsonl` for evaluation:

```sh
.venv/bin/python scripts/evaluate.py --name after-sft --checkpoint 'tinker://.../sampler_weights/final' --limit 16
```

## Completed pilot

Training: 32 updates, 83,376 sequence tokens, estimated training-token charge $0.061448112 (not a billing receipt; excludes sampling and storage).

On all 32 held-out IID prompts, the starting model scored 0/32 and the SFT checkpoint 32/32 under the restricted expression execution/event checker. All four families scored 8/8 after SFT. All base outputs failed the restricted evaluator, so this comparison mixes format compliance with task correctness. This small templated pilot does not establish compositional OOD generalization, expressive piano performance, or aesthetic quality.

W&B: https://forge.coreweave.com/wandb/pritamcodesai-aisect-university-jharkhand/piano-rl/runs/m086k8tv

W&B tracking is enabled in the training configuration for future runs. This pilot was backfilled from local metrics without rerunning training. The synthetic test prompts and paired model generations are included in `web/public/examples.json`. Full evaluation outputs and summaries are in `results/`.

## Demo

Hosted demo: https://web-tau-five-62.vercel.app

See `web/README.md` for local preview and Vercel deployment instructions. Server credentials are not included.
