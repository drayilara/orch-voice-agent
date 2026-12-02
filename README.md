# orch-voice-agent

> The realtime AI-patient voice agent behind [Plabosce](https://github.com/drayilara/plabosce-app) — a Python [LiveKit Agents](https://docs.livekit.io/agents/) worker that joins an exam-session room and role-plays the patient over live voice.

**Part of:** the Plabosce PLAB 2 / OSCE simulator — see [plabosce-app](https://github.com/drayilara/plabosce-app) for the full system.

This worker registers with LiveKit as `ORCH_VOICE_AGENT` and waits. When plabosce-app starts an exam station it dispatches this agent into a fresh room with the patient persona and chosen voice as job metadata. The agent then runs the voice loop for the duration of the station.

## Pipeline

```
caller audio ─▶ Silero VAD ─▶ AssemblyAI STT ─▶ OpenAI LLM ─▶ OpenAI TTS ─▶ caller
                (endpointing +     (transcribe)   (gpt-4.1-mini,   (gpt-4o-mini-tts,
                 turn detection)                    the patient)     selectable voice)
```

- **Turn-taking:** Silero VAD + a multilingual turn-detection model (`max_endpointing_delay` 2s)
- **STT:** AssemblyAI
- **LLM:** OpenAI `gpt-4.1-mini` — plays the patient, instructed by the station persona passed in metadata
- **TTS:** OpenAI `gpt-4o-mini-tts`, with the voice chosen per session

## Why a separate worker

Dispatching one stateless agent per room — seeded with that station's persona — keeps the app server free of long-lived audio connections and lets the agent fleet scale independently. The app mints the room token and triggers dispatch; the agent only needs provider keys.

## Run

```bash
pip install -r requirements.txt
python agent.py dev     # registers as ORCH_VOICE_AGENT and waits for dispatch
```

Environment: `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`, `OPENAI_API_KEY`, `ASSEMBLYAI_API_KEY`.

Deploys as a long-running worker (see `Dockerfile` / `render.yaml`).

## Contact

Sodiq Ayilara — [ayilarasodiq1@gmail.com](mailto:ayilarasodiq1@gmail.com) · [LinkedIn](https://linkedin.com/in/sodiq-ayilara-76b25b156)
