from __future__ import annotations

from .memory import create_client, seed_demo_case
from .settings import settings


def main() -> None:
    config = settings()
    with create_client(config) as client:
        seed_demo_case(client, config.hindsight_bank_id)
        print(f"Seeded {config.hindsight_bank_id} with synthetic demo case CASE-001.")


if __name__ == "__main__":
    main()
