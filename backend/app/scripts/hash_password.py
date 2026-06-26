"""CLI helper to generate a bcrypt hash for ADMIN_PASSWORD_HASH.

Usage:
    python -m app.scripts.hash_password "my-secure-password"
"""
from __future__ import annotations

import sys

from app.core.security import hash_password


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: python -m app.scripts.hash_password <password>", file=sys.stderr)
        raise SystemExit(1)
    print(hash_password(sys.argv[1]))


if __name__ == "__main__":
    main()
