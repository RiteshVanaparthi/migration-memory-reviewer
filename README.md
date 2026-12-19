# Migration Memory Reviewer

A small migration review workflow that uses **BAND** for visible agent handoffs and **Hindsight** for persistent history. The Migration Analyst reviews a proposed schema change; the History Scout retrieves earlier verified rollout outcomes. A release engineer remains the final decision maker.

The demo uses synthetic migration cases. It does not connect to GitHub, execute SQL, merge code, or deploy changes.

[Project page](https://riteshvanaparthi.github.io/migration-memory-reviewer/) · [Repository](https://github.com/RiteshVanaparthi/migration-memory-reviewer) · [Pages deployment status](https://github.com/RiteshVanaparthi/migration-memory-reviewer/actions/workflows/deploy-pages.yml)

The project page is a static overview of the demo. It does not host the BAND agents or expose a live review endpoint; run those services using the setup below.

## What the demo shows

1. A baseline review checks the migration without historical memory.
2. A memory-backed review asks the History Scout to recall similar migrations from Hindsight.
3. The Analyst uses the recalled evidence to produce an advisory review in the BAND room.
4. After a release engineer confirms an outcome, `outcome` stores it in Hindsight for a later review.

```mermaid
flowchart LR
    H[Release engineer] -->|review diff| A[Migration Analyst]
    A -->|BAND mention with diff| S[History Scout]
    S -->|Hindsight recall| M[(Migration history bank)]
    M -->|matching cases or explicit empty result| S
    S -->|evidence or unavailable status| A
    A -->|advisory review| H
    H -->|verified outcome| A
    A -->|BAND mention| S
    S -->|Hindsight retain| M
```

The synthetic seed case, `CASE-001`, describes an incident where `orders.legacy_state` was dropped while API v1 workers still read it. In the scenario, the failed rollout was rolled back; the verified fix was an expand-contract sequence followed by draining old workers before removing the field.

## Requirements

- Python 3.11, 3.12, or 3.13
- `uv`
- A BAND account, BAND Desktop, and two separate Band agents
- A Hindsight Cloud API key and a memory bank
- A Groq API key for migration-review text generation

The memory client uses Hindsight Cloud at `https://api.hindsight.ai` by default. The event brief includes the `MEMHACK1218` credit code; apply it in Hindsight billing if it is still available. The text model defaults to `qwen/qwen3.8-27b`, which is available for the configured Groq account at setup time; model availability can change, so override `GROQ_MODEL` if needed. The app does not need model function calling: agent routing and Hindsight calls are handled directly in Python.

## Setup

1. Copy `.env.example` to `.env` and set `HINDSIGHT_API_KEY`, `HINDSIGHT_BANK_ID`, and `GROQ_API_KEY`.
2. Copy `agent_config.yaml.example` to `agent_config.yaml`. Replace the two IDs and API keys with credentials for separate agents named **Migration Analyst** and **History Scout**.
3. Create one BAND room and add both agents plus your human release engineer. Use the agent identities from `agent_config.yaml`; the SDK routes each handoff by mention.
4. Install Python 3.11–3.13 and [`uv`](https://docs.astral.sh/uv/getting-started/installation/), install the locked dependencies, and seed Hindsight:

   ```powershell
   uv sync --locked
   uv run python -m migration_reviewer.seed
   ```

5. Start each agent in a separate terminal from this project directory:

   ```powershell
   uv run python -m migration_reviewer.scout
   ```

   ```powershell
   uv run python -m migration_reviewer.analyst
   ```

## Offline tests

The unit tests use mocked Hindsight and BAND clients and do not need API keys:

```powershell
uv run --locked python -m unittest discover -s tests -v
```

## BAND room commands

Send each command as a message mentioning **Migration Analyst**:

```text
baseline ALTER TABLE orders DROP COLUMN legacy_state; API v1 workers are still deployed during the rolling update.
```

This produces a generic review without Hindsight recall.

```text
review ALTER TABLE orders DROP COLUMN legacy_state; API v1 workers are still deployed during the rolling update.
```

The Analyst routes the migration to the History Scout. The Scout queries Hindsight and returns evidence to the Analyst, which then posts its review to the requesting human.

After you verify an outcome, record it explicitly:

```text
outcome CASE-002 Deferred the drop until API v1 workers drained; deployment completed without database errors.
```

Only this explicit command stores a new outcome. The agent never treats a proposed fix as verified.

## Review output

The reviewer returns a recommendation, risk level, explanation, historical evidence, a specific pre-release check, and a pending human decision. If Hindsight returns no result, the review says no relevant prior case was found. If Hindsight is unavailable, the response labels memory as unavailable and asks the model for a generic review without invented history.

## One-day demo script

1. Show the `CASE-001` seed memory in Hindsight.
2. Send the `baseline` command and point out the generic compatibility checks.
3. Send the identical migration using `review`; show the Analyst-to-Scout message, Hindsight recall, and the returned case evidence.
4. Ask the human release engineer to decide whether to defer the drop.
5. Record a verified result with `outcome CASE-002 ...`, then run another review and show the new history is available.

Keep the BAND execution events visible while recording. A three-minute walkthrough should show the case, the baseline, the memory-backed difference, and the human decision.

## Team split for three people

- **BAND owner:** Create the two remote agent identities and shared room, add both agents, then run the Analyst and Scout processes in separate terminals.
- **Memory owner:** Configure the Hindsight Cloud key and bank ID, run the seed command, and prepare the synthetic CASE-001 story. Keep credentials local.
- **Demo and submission owner:** Prepare the same diff for both review commands, capture the room and memory comparison, coordinate the video, and track the article/social checklist in `SUBMISSION_KIT.md`.

Use one shared integration checkpoint before recording: all three should see the baseline reply, the Analyst-to-Scout-to-Analyst handoff, the CASE-001 evidence, and a confirmed `outcome` retained in the bank. If live services are unavailable, describe the limitation and do not present screenshots or generated output as a live run.

## BAND design note

Use BAND Desktop during development as the event guide requests; the actual project demo is the two independently running room agents, not just Desktop activity. There are two independent processes and identities: Migration Analyst and History Scout. The analyst's review depends on the Scout's Hindsight response, so the room carries a real handoff rather than two agents posting unrelated updates. The demo ends at a human release decision. Explain each agent's role, the mention routing, the case flow, and what the room contributes.

## Submission reminders

- Keep the GitHub repository clean and include this setup guide.
- Every team member needs an English public article and social post; the team needs one public 2–5 minute YouTube demo.
- Aim for 1,200–1,500 article words to fit the conflicting ranges in the content guide. Keep “hackathon” out of the article title/body and social post.
- Use real code and honest claims. Add the Hindsight GitHub/docs/agent-memory links, a before-and-after example, a real limitation, and screenshots of the BAND room and memory flow.
- Put the project GitHub link in each LinkedIn post, the article URL in its first comment, and the Hindsight GitHub link in a comment. Share the article as a Reddit link post in one of the guide's listed communities and tag Code.in as requested.

## Security and limitations

- Never commit `.env` or `agent_config.yaml`; both are ignored by Git.
- Use synthetic migration history in the demo. Do not paste production secrets or customer data into the room.
- Hindsight API, BAND, and Groq calls require working account credentials and internet access.
- The Hindsight result is evidence for a human reviewer, not proof that a migration is safe.

See [SUBMISSION_KIT.md](SUBMISSION_KIT.md) for title options, a demo script, and the content checklist.
