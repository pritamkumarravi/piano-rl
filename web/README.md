# Piano RL — Vercel demo

The public gallery includes 32 saved, held-out SFT outputs, corresponding base-model outputs, Web Audio synthesis, a piano roll, and MIDI download. Audio is a synthesized preview of note events, not a recorded piano performance.

## Preview

From this directory: `python3 -m http.server 3000 --directory public`.
Open http://localhost:3000. This serves the gallery; use `npx vercel dev` for the server endpoint.

## Deploy

From this directory run `npx vercel deploy --prod` and complete Vercel login when prompted. Framework: Other. Output directory: public. No frontend secrets are needed for the saved gallery.

## Optional live sampling

Add two server-only environment variables in the Vercel project settings, then redeploy:

- `TINKER_API_KEY`: your Tinker key.
- `DEMO_ACCESS_TOKEN`: a randomly generated access token; share only with people authorized to spend sampling credits.

Enter the **demo access token**, never the Tinker key, in the page's Live sampling access field. The app does not persist it. The public gallery works without either variable. Live inference calls the checkpoint in `api/config.json` at temperature 0 with a 256-token cap. The access token is required before any provider request. For a fully public live service, add durable rate limiting and a provider spending limit before distributing access.

Live endpoint integration is implemented but not yet verified end-to-end: the local direct request was rejected by the provider edge with HTTP 403. The established Python Tinker evaluation route remains available in ../scripts/evaluate.py.

Playback parses only a bounded subset: numeric `note("...").s("piano")` with optional `.rev()`. It never evaluates model JavaScript. Saved playback events match the actual Strudel execution results for all 32 examples. Unsupported live output is displayed as text without playback. Live output is not automatically scored.

## Results and limits

Base: 0/32 exact matches, SFT: 32/32. Eight cases each for sequence, reverse, transpose and MIDI reconstruction. Training: 256 synthetic examples, 32 LoRA updates, 2 epochs. This is an IID templated pipeline check; it does not establish general musical creativity, subjective quality or RL improvement. No RL has been run.

Production demo: https://web-tau-five-62.vercel.app
