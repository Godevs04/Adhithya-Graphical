"""
Create a Fernet key for graphical credentials:  python manage.py generate_encryption_key [--write]

Without --write the key is only printed. With --write it is added to the
local .env file (created from .env.example if needed). An existing key is
never overwritten, because that would make every stored credential unreadable.
"""

from pathlib import Path

from cryptography.fernet import Fernet
from django.conf import settings
from django.core.management.base import BaseCommand
from django.core.management.utils import get_random_secret_key

VAR = "GRAPHICAL_PASSWORD_ENCRYPTION_KEY"


class Command(BaseCommand):
    help = "Generate a Fernet key for GRAPHICAL_PASSWORD_ENCRYPTION_KEY (and optionally write .env)."

    def add_arguments(self, parser):
        parser.add_argument("--write", action="store_true", help="Write the key (and a SECRET_KEY) into .env")

    def handle(self, *args, **options):
        key = Fernet.generate_key().decode()
        if not options["write"]:
            self.stdout.write(f"{VAR}={key}")
            return

        base = Path(settings.BASE_DIR)
        env_path = base / ".env"
        if not env_path.exists():
            example = base / ".env.example"
            env_path.write_text(example.read_text(encoding="utf-8") if example.exists() else "", encoding="utf-8")

        lines = env_path.read_text(encoding="utf-8").splitlines()
        existing = {
            line.split("=", 1)[0]: line.split("=", 1)[1] for line in lines if "=" in line and not line.startswith("#")
        }
        if existing.get(VAR):
            self.stdout.write(
                self.style.WARNING(
                    f"{VAR} already set in .env – not changed (changing it would break stored credentials)."
                )
            )
            return

        updated, seen = [], set()
        for line in lines:
            name = line.split("=", 1)[0] if "=" in line and not line.startswith("#") else None
            if name == VAR:
                line = f"{VAR}={key}"
            elif name == "DJANGO_SECRET_KEY" and not existing.get(name):
                line = f"DJANGO_SECRET_KEY={get_random_secret_key()}"
            if name:
                seen.add(name)
            updated.append(line)
        if VAR not in seen:
            updated.append(f"{VAR}={key}")
        env_path.write_text("\n".join(updated) + "\n", encoding="utf-8")
        self.stdout.write(self.style.SUCCESS(f"Key written to {env_path}. Keep this file private and never commit it."))
