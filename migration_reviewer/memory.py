from __future__ import annotations

from datetime import datetime, timezone
from hindsight_client import Hindsight

from .settings import Settings, require_hindsight


SEED_CASE_ID = "CASE-001"

SEED_CASE = (
    "Synthetic demo case CASE-001 (not a real production incident) for the orders service. "
    "In the scenario, the team dropped the orders.legacy_state column while API v1 workers were "
    "still running. Those workers continued reading legacy_state and began "
    "returning database errors; the release was rolled back. The verified fix "
    "was an expand-contract rollout: add the replacement field, write both "
    "fields, backfill, deploy readers that tolerate both shapes, wait until all "
    "old workers have drained, then remove the old field in a later release. "
    "Do not drop a field while an active application version still reads it."
)


def create_client(config: Settings) -> Hindsight:
    require_hindsight(config)
    return Hindsight(base_url=config.hindsight_api_url, api_key=config.hindsight_api_key)


def ensure_bank(client: Hindsight, bank_id: str) -> None:
    try:
        client.create_bank(bank_id=bank_id, name="Migration Review Demo")
    except Exception as exc:
        detail = str(exc).lower()
        if "already exists" in detail or "409" in detail or "conflict" in detail:
            return
        raise


def seed_demo_case(client: Hindsight, bank_id: str) -> None:
    ensure_bank(client, bank_id)
    client.retain(
        bank_id=bank_id,
        content=SEED_CASE,
        context="verified database migration incident and successful remediation",
        document_id=SEED_CASE_ID,
    )


async def recall_migration_history(client: Hindsight, bank_id: str, migration_diff: str) -> list[str]:
    response = await client.arecall(
        bank_id=bank_id,
        query=(
            "Find prior database schema migrations with compatibility failures, "
            "especially dropped or renamed columns while older application workers "
            f"were still live. Proposed change: {migration_diff}"
        ),
        budget="high",
        max_tokens=2500,
    )
    results = getattr(response, "results", None) or []
    evidence: list[str] = []
    seen: set[str] = set()
    for item in results:
        text = getattr(item, "text", None)
        if text:
            cleaned = str(text).strip()
            key = " ".join(cleaned.split()).casefold()
            if key and key not in seen:
                evidence.append(cleaned)
                seen.add(key)
    return evidence


async def retain_verified_outcome(
    client: Hindsight,
    bank_id: str,
    case_id: str,
    verified_result: str,
) -> None:
    timestamp = datetime.now(timezone.utc).isoformat()
    content = (
        f"Verified schema migration outcome {case_id} at {timestamp}. "
        f"Release engineer confirmed: {verified_result.strip()}"
    )
    await client.aretain(
        bank_id=bank_id,
        content=content,
        context="release-engineer-verified migration outcome",
        document_id=case_id,
    )
