from __future__ import annotations

import json
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from migration_reviewer.band_agents import (
    PROTOCOL_PREFIX,
    MigrationAnalystAdapter,
    _generate_review,
)
from migration_reviewer.memory import recall_migration_history, retain_verified_outcome


class MemoryClientTests(unittest.IsolatedAsyncioTestCase):
    async def test_recall_returns_text_from_hindsight_results(self) -> None:
        client = SimpleNamespace(
            arecall=AsyncMock(
                return_value=SimpleNamespace(
                    results=[
                        SimpleNamespace(text="CASE-001: old workers still read the field"),
                        SimpleNamespace(text="  another matching outcome  "),
                        SimpleNamespace(text="CASE-001: old workers still read the field"),
                        SimpleNamespace(text=""),
                    ]
                )
            )
        )

        result = await recall_migration_history(client, "demo-bank", "DROP COLUMN state")

        self.assertEqual(
            result,
            ["CASE-001: old workers still read the field", "another matching outcome"],
        )
        client.arecall.assert_awaited_once()
        self.assertEqual(client.arecall.await_args.kwargs["bank_id"], "demo-bank")
        self.assertIn("DROP COLUMN state", client.arecall.await_args.kwargs["query"])

    async def test_recall_with_no_matches_returns_an_empty_list(self) -> None:
        client = SimpleNamespace(arecall=AsyncMock(return_value=SimpleNamespace(results=[])))

        result = await recall_migration_history(client, "demo-bank", "ADD COLUMN state")

        self.assertEqual(result, [])

    async def test_verified_outcome_is_retained_with_case_document_id(self) -> None:
        client = SimpleNamespace(aretain=AsyncMock())

        await retain_verified_outcome(
            client,
            "demo-bank",
            "CASE-002",
            "Release engineer confirmed old workers were drained.",
        )

        client.aretain.assert_awaited_once()
        arguments = client.aretain.await_args.kwargs
        self.assertEqual(arguments["bank_id"], "demo-bank")
        self.assertEqual(arguments["document_id"], "CASE-002")
        self.assertIn("Release engineer confirmed", arguments["content"])


class ReviewPromptTests(unittest.IsolatedAsyncioTestCase):
    async def test_baseline_says_memory_was_not_queried(self) -> None:
        with patch(
            "migration_reviewer.band_agents._complete_with_groq",
            return_value="Recommendation: REVIEWED",
        ) as generate:
            result = await _generate_review("ALTER TABLE orders DROP COLUMN old", [], baseline=True)

        self.assertEqual(result, "Recommendation: REVIEWED")
        self.assertIn("Memory not queried (baseline)", generate.call_args.args[1])
        self.assertNotIn("No relevant prior case found", generate.call_args.args[1])

    async def test_empty_recall_is_distinct_from_unavailable_memory(self) -> None:
        with patch(
            "migration_reviewer.band_agents._complete_with_groq",
            return_value="ok",
        ) as generate:
            await _generate_review("ALTER TABLE orders DROP COLUMN old", [])
            empty_recall_prompt = generate.call_args.args[1]
            await _generate_review("ALTER TABLE orders DROP COLUMN old", [], "Hindsight is down")
            unavailable_prompt = generate.call_args.args[1]

        self.assertIn("No relevant prior case found", empty_recall_prompt)
        self.assertIn("Memory unavailable: Hindsight is down", unavailable_prompt)


class BandHandoffTests(unittest.IsolatedAsyncioTestCase):
    async def test_review_command_mentions_scout_and_emits_room_event(self) -> None:
        class FakeTools:
            def __init__(self) -> None:
                self.messages: list[tuple[str, list[str]]] = []
                self.events: list[tuple[str, str, dict]] = []

            async def send_message(self, content: str, mentions: list[str]) -> None:
                self.messages.append((content, mentions))

            async def send_event(self, content: str, message_type: str, metadata: dict) -> None:
                self.events.append((content, message_type, metadata))

        with patch("migration_reviewer.band_agents.band_agent_id", return_value="scout-agent"):
            adapter = MigrationAnalystAdapter()
        tools = FakeTools()
        message = SimpleNamespace(
            content="@migration-analyst review ALTER TABLE orders DROP COLUMN old",
            sender_id="release-engineer",
        )

        await adapter.on_message(
            msg=message,
            tools=tools,
            history=[],
            participants_msg=None,
            contacts_msg=None,
            is_session_bootstrap=False,
            room_id="demo-room",
        )

        self.assertEqual(tools.events[0][1], "task")
        self.assertEqual(tools.messages[0][1], ["scout-agent"])
        payload = json.loads(tools.messages[0][0][len(PROTOCOL_PREFIX) :])
        self.assertEqual(payload["kind"], "review_request")
        self.assertEqual(payload["requester_id"], "release-engineer")
        self.assertIn("DROP COLUMN old", payload["migration_diff"])

    async def test_null_memory_error_does_not_mark_successful_recall_unavailable(self) -> None:
        class FakeTools:
            def __init__(self) -> None:
                self.messages: list[tuple[str, list[str]]] = []

            async def send_message(self, content: str, mentions: list[str]) -> None:
                self.messages.append((content, mentions))

        with patch("migration_reviewer.band_agents.band_agent_id", return_value="scout-agent"):
            adapter = MigrationAnalystAdapter()
        tools = FakeTools()

        with patch(
            "migration_reviewer.band_agents._generate_review",
            new_callable=AsyncMock,
            return_value="Recommendation: HOLD\nHistorical evidence: CASE-001",
        ) as generate:
            await adapter._finish_review(
                {
                    "requester_id": "release-engineer",
                    "migration_diff": "ALTER TABLE orders DROP COLUMN old",
                    "evidence": ["CASE-001: old workers still read the field"],
                    "memory_error": None,
                },
                tools,
            )

        self.assertIsNone(generate.await_args.args[2])
        self.assertIn("HINDSIGHT REVIEW", tools.messages[0][0])
        self.assertNotIn("memory unavailable", tools.messages[0][0].lower())


if __name__ == "__main__":
    unittest.main()
