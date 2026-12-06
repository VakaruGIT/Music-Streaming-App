from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

DEMO_USERS = [
    # username, password, name, is_artist, is_superuser
    ("admin", "admin", "Admin", False, True),
    ("user", "userpassword", "Demo User", False, False),
    ("user2", "userpassword", "Demo User 2", False, False),
    ("artist", "artistpassword", "Demo Artist", True, False),
    ("artist2", "artistpassword", "Demo Artist 2", True, False),
]


class Command(BaseCommand):
    help = "Create local demo accounts (for development only)."

    def handle(self, *args, **options):
        User = get_user_model()
        for username, password, name, is_artist, is_superuser in DEMO_USERS:
            if User.objects.filter(username=username).exists():
                self.stdout.write(f"skip {username} (exists)")
                continue
            user = User(username=username, name=name, bio="", is_artist=is_artist,
                        is_superuser=is_superuser, is_staff=is_superuser)
            user.set_password(password)
            user.save()
            group, _ = Group.objects.get_or_create(name="Artist" if is_artist else "User")
            user.groups.add(group)
            self.stdout.write(self.style.SUCCESS(f"created {username}"))
