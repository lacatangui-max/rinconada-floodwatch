
"""Create demo accounts with synthetic data. Run: python src/seed.py"""

import getpass
import os

from data.database import connect, init_db
from data.user_repository import UserRepository
from viewmodels.security import hash_password

# (contact, role, full name, municipality, barangay): synthetic demo data.
ACCOUNTS = [
    ("resident@example.com", "resident", "Demo Resident", "Nabua", "Sample Barangay"),
    ("staff@example.com", "staff", "Demo Staff", "Nabua", "Sample Barangay"),
    ("admin@example.com", "admin", "Demo Admin", "Nabua", "Sample Barangay"),
]


def read_password() -> str:
    """Take the demo password from SEED_PASSWORD, or ask for it."""
    password = os.environ.get("SEED_PASSWORD") or getpass.getpass(
        "Demo password for all three accounts (min 8 characters): "
    )

    if len(password) < 8:
        raise SystemExit("The password must have at least 8 characters.")

    return password


def seed() -> None:
    """Add new demo accounts or update existing passwords."""

    password = read_password()

    storage_dir = os.environ.get("FLET_APP_STORAGE_DATA")

    if not storage_dir:
        raise SystemExit(
            "FLET_APP_STORAGE_DATA is not set. "
            "Please set it to the Flet storage directory."
        )

    db_path = os.path.join(storage_dir, "floodwatch.db")

    print(f"Using database: {db_path}")

    conn = connect(db_path)

    try:
        init_db(conn)
        users = UserRepository(conn)

        for contact, role, full_name, municipality, barangay in ACCOUNTS:
            salt, digest = hash_password(password)

            if users.username_exists(contact):
                users.update_password(contact, digest, salt)
                print(f"Updated password: {contact}")
            else:
                users.add(
                    contact,
                    digest,
                    salt,
                    role,
                    full_name,
                    municipality,
                    barangay,
                )
                print(f"Created {role}: {contact}")

    finally:
        conn.close()


if __name__ == "__main__":
    seed()
