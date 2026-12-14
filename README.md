# Cedar Campus IT Desk | PSEB #183

A Python 3.10+ command-line chatbot for students and faculty at a fictional campus.
The help desk handles campus Wi-Fi, portal sign-in, and print queues. The system
prompt sets role, audience, permitted scope, off-topic refusal, tone, and guidance.
A local scope check handles clear off-topic requests; nuanced scope judgments
depend on the model. The demo is not for real credentials or student data.

## Run locally

No Python packages are needed. Set GEMINI_MODEL to a generateContent-capable
Gemini model enabled on your account. Set GEMINI_API_KEY in your shell for live
use. To enter the key without echoing it or putting it in shell history (Bash):

    read -rs -p "Gemini API key: " GEMINI_API_KEY; echo; export GEMINI_API_KEY
    export GEMINI_MODEL='your-enabled-model-id'
    python chatbot.py

In live mode, your question and up to six recent exchanges are sent to the
Gemini API over HTTPS. History is in memory only. Never type confidential details.
Use /exit to quit. Model access and billing are determined by your Gemini account.

## Design choices

- Temperature 0.2 keeps routine support instructions relatively consistent.
- Max output 384 tokens encourages short replies while leaving room for three
  steps or a clarifying question. A truncated or empty response is not displayed.
- Only successful turns are appended to the running context. Typical API
  failures (timeouts, rate limits, blocked output) produce a friendly fallback
  instead of exposing request details or retrying indefinitely.
- Key is read from the environment at runtime, sent in a request header rather
  than URL, and not printed, written to disk, or packaged.

## Offline validation

    python -m unittest -v

Tests use deterministic mock responses and a mocked HTTP transport. The initial offline tests used no key. A deployed app still needs private runtime credentials and an end-to-end provider check.

## Web demo
Install requirements and launch with `streamlit run app.py`. Configure
`GEMINI_API_KEY` and `GEMINI_MODEL` in the hosting service's private secrets,
never in a committed file. Only run a designated free-tier API project without
billing enabled. The app uses a per-process request limit (4/min, 30/day),
one session's history at a time, no prompt logging, and a fictional-only
disclosure. Treat the provider quota as the ultimate control; process-local
counters do not guarantee a quota across hosting restarts or replicas.
