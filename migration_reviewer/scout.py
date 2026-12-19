from __future__ import annotations

import asyncio

from band import Agent, LogSettings

from .band_agents import HistoryScoutAdapter


async def main() -> None:
    LogSettings().for_application().configure()
    adapter = HistoryScoutAdapter()
    try:
        agent = Agent.from_config("history_scout", adapter=adapter)
        await agent.run()
    finally:
        await adapter.close()


if __name__ == "__main__":
    asyncio.run(main())
