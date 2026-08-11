from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group


class Command(BaseCommand):
    help = "Create the standard staff role groups (Cashier, Manager). Safe to run multiple times."

    def handle(self, *args, **options):
        roles = ['Cashier', 'Manager']
        for role_name in roles:
            group, created = Group.objects.get_or_create(name=role_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created group: {role_name}"))
            else:
                self.stdout.write(f"Group already exists: {role_name}")

        self.stdout.write(self.style.SUCCESS(
            "\nDone. Assign users to these groups via /admin/auth/user/ → select user → Groups.\n"
            "Owners should just be Django superusers (createsuperuser) — no group needed."
        ))