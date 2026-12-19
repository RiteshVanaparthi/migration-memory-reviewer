from __future__ import annotations

import asyncio
import logging

from band import Agent, LogSettings

from .band_agents import MigrationAnalystAdapter


async def main() -> None:
    LogSettings().for_application().configure()
    agent = Agent.from_config("migration_analyst", adapter=MigrationAnalystAdapter())
    await agent.run()


if __name__ == "__main__":
    asyncio.run(main())
