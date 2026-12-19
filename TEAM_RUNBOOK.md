# One-day team runbook

The project code and content drafts are ready. The remaining work depends on your BAND, Hindsight, and Groq accounts and on capturing a real demo.

## First setup block

1. **BAND owner:** Register separate Migration Analyst and History Scout agents, copy their IDs and API keys into `agent_config.yaml`, create a room, and add both agents plus the human release engineer.
2. **Memory owner:** Copy `.env.example` to `.env`, add the Hindsight Cloud key and Groq key, run `uv sync --locked`, then run `uv run python -m migration_reviewer.seed` once.
3. **Demo owner:** Read `SUBMISSION_KIT.md`, choose a title, and prepare the identical sample migration for the baseline and memory-backed comparison.

## Integration checkpoint

Start the Scout and Analyst in separate terminals with `uv run python -m migration_reviewer.scout` and `uv run python -m migration_reviewer.analyst`. In the BAND room, check these steps in order:

1. Send `baseline <sample migration>` mentioning Migration Analyst. Confirm it labels memory as not queried.
2. Send the exact same diff with `review`. Confirm the visible Analyst-to-Scout handoff and the synthetic CASE-001 evidence.
3. After describing a verified synthetic result, send `outcome CASE-002 <result>`. Confirm the Scout reports a successful retain.
4. Review a similar diff once more and confirm the new outcome appears in Hindsight.

If the memory service is unavailable, confirm the review says so and does not invent prior history. If the model service is unavailable, do not claim that the live review succeeded.

## Final submission block

- Record a public 2–5 minute YouTube walkthrough only after the live flow works.
- Each member edits their own article and LinkedIn post so the contribution and claims match their actual work.
- Add the actual repository and article URLs, apply the requested tags, and submit the Reddit article link post according to the event guide.
- Keep time for an end-to-end run and final content review before the deadline.
