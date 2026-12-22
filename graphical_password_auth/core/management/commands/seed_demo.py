"""
Create demonstration data:  python manage.py seed_demo [--with-activity] [--reset]

* 12 authentication images (from sample_images/manifest.json)
* 1 administrator and 4 synthetic demo users with graphical passwords
* optional simulated login activity for the dashboards (--with-activity)

All people and passwords here are synthetic and for local demonstration only.
The demo click points are documented in README.md (development use only).
"""

import json
import random
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from authentication import services as auth_services
from authentication.models import GraphicalCredential
from gallery.models import AuthenticationImage
from security.models import AccountLockout, LoginAttempt, SecurityAuditLog

User = get_user_model()
SAMPLE_DIR = Path(settings.BASE_DIR) / "sample_images"

ADMIN = {
    "username": "admin",
    "email": "admin@graphipass.local",
    "full_name": "System Administrator",
    "password": "Admin@Demo2025",
}

# Demo click points, as fractions of the image width/height.
CANAL_POINTS = [(0.477, 0.138), (0.336, 0.588), (0.350, 0.800), (0.510, 0.610), (0.900, 0.475)]
CASTLE_POINTS = [(0.314, 0.300), (0.533, 0.413), (0.640, 0.538), (0.754, 0.631), (0.125, 0.506)]

DEMO_USERS = [
    {
        "username": "asha.demo",
        "email": "asha.demo@example.com",
        "full_name": "Asha Raman",
        "mobile_number": "+919800000001",
        "image": "Canal Houses",
        "points": CANAL_POINTS,
    },
    {
        "username": "rahul.demo",
        "email": "rahul.demo@example.com",
        "full_name": "Rahul Menon",
        "mobile_number": "",
        "image": "Hilltop Castle",
        "points": CASTLE_POINTS,
    },
    {
        "username": "priya.demo",
        "email": "priya.demo@example.com",
        "full_name": "Priya Nair",
        "mobile_number": "+919800000003",
        "image": "Canal Houses",
        "points": CANAL_POINTS,
    },
    {
        "username": "lockout.demo",
        "email": "lockout.demo@example.com",
        "full_name": "Lockout Test Account",
        "mobile_number": "",
        "image": "Hilltop Castle",
        "points": CASTLE_POINTS,
    },
]
DEMO_RECOVERY_PASSWORD = "Recover@Demo2025"


class Command(BaseCommand):
    help = "Create demonstration images, users and (optionally) simulated login activity."

    def add_arguments(self, parser):
        parser.add_argument("--with-activity", action="store_true", help="Also simulate 14 days of login activity.")
        parser.add_argument("--reset", action="store_true", help="Delete demo users and logs before seeding.")

    def handle(self, *args, **options):
        if options["reset"]:
            self._reset()
        images = self._seed_images()
        self._seed_admin()
        users = self._seed_users(images)
        if options["with_activity"]:
            self._simulate_activity(users)
        self.stdout.write(self.style.SUCCESS("Demo data ready. See README.md for demo sign-in details."))

    # ------------------------------------------------------------------
    def _reset(self):
        names = [u["username"] for u in DEMO_USERS]
        LoginAttempt.objects.all().delete()
        SecurityAuditLog.objects.all().delete()
        User.objects.filter(username__in=names).delete()
        self.stdout.write("Removed demo users and all login/audit logs.")

    def _seed_images(self):
        manifest = json.loads((SAMPLE_DIR / "manifest.json").read_text(encoding="utf-8"))
        images = {}
        for entry in manifest:
            image = AuthenticationImage.objects.filter(title=entry["title"]).first()
            if image is None:
                image = AuthenticationImage(
                    title=entry["title"],
                    category=entry["category"],
                    description=entry["description"],
                    alt_text=entry["alt_text"],
                    attribution=entry["attribution"],
                    is_active=True,
                )
                with open(SAMPLE_DIR / entry["file"], "rb") as handle:
                    image.image.save(entry["file"], File(handle), save=False)
                image.save()
                self.stdout.write(f"  + image {image.title}")
            images[image.title] = image
        return images

    def _seed_admin(self):
        admin = User.objects.filter(username=ADMIN["username"]).first()
        if admin is None:
            User.objects.create_superuser(
                username=ADMIN["username"],
                email=ADMIN["email"],
                password=ADMIN["password"],
                full_name=ADMIN["full_name"],
            )
            self.stdout.write("  + administrator 'admin'")

    @transaction.atomic
    def _seed_users(self, images):
        users = []
        for data in DEMO_USERS:
            user = User.objects.filter(username=data["username"]).first()
            if user is None:
                user = User(
                    username=data["username"],
                    email=data["email"],
                    full_name=data["full_name"],
                    mobile_number=data["mobile_number"],
                    email_verified=True,
                )
                user.set_password(DEMO_RECOVERY_PASSWORD)
                user.save()
                self.stdout.write(f"  + user {user.username}")
            image = images[data["image"]]
            if not GraphicalCredential.objects.filter(user=user).exists():
                auth_services.enroll_graphical_password(user, image.pk, data["points"], data["points"])
            AccountLockout.objects.get_or_create(user=user)
            users.append((user, image, data["points"]))
        return users

    def _simulate_activity(self, users):
        """
        Run REAL verification calls (through the same service the login page
        uses) with realistic noise, then spread their timestamps over the last
        14 days so the charts have history. Labelled as simulated data in docs.
        """
        rnd = random.Random(2025)
        now = timezone.now()
        created_ids = []
        for user, image, points in users:
            if user.username == "lockout.demo":
                continue
            for _ in range(rnd.randint(8, 14)):
                kind = rnd.random()
                if kind < 0.70:  # correct attempt with natural hand jitter
                    attempt = [
                        (min(1, max(0, x + rnd.uniform(-0.012, 0.012))), min(1, max(0, y + rnd.uniform(-0.012, 0.012))))
                        for x, y in points
                    ]
                elif kind < 0.85:  # right points, wrong order
                    attempt = list(reversed(points))
                else:  # forgotten points
                    attempt = [(rnd.random(), rnd.random()) for _ in points]
                duration = rnd.randint(6000, 19000)
                before = LoginAttempt.objects.order_by("-id").values_list("id", flat=True).first() or 0
                auth_services.attempt_graphical_login(user.username, image.pk, attempt, completion_time_ms=duration)
                created_ids += list(LoginAttempt.objects.filter(id__gt=before).values_list("id", flat=True))
        # A few attempts with unknown usernames.
        for name in ["guest", "test123", "administrator"]:
            before = LoginAttempt.objects.order_by("-id").values_list("id", flat=True).first() or 0
            auth_services.attempt_graphical_login(name, 1, [(0.5, 0.5)] * 5, completion_time_ms=rnd.randint(4000, 9000))
            created_ids += list(LoginAttempt.objects.filter(id__gt=before).values_list("id", flat=True))

        # Spread the simulated records over the past 14 days (oldest first).
        created_ids.sort()
        for index, attempt_id in enumerate(created_ids):
            days_ago = 13 - int(14 * index / max(1, len(created_ids)))
            stamp = now - timedelta(days=days_ago, hours=rnd.randint(0, 9), minutes=rnd.randint(0, 59))
            LoginAttempt.objects.filter(id=attempt_id).update(timestamp=min(stamp, now))
        # Clear counters so demo accounts start unlocked.
        AccountLockout.objects.update(failed_attempt_count=0, is_locked=False, locked_at=None, lockout_until=None)
        self.stdout.write(f"  + {len(created_ids)} simulated login records over 14 days")
