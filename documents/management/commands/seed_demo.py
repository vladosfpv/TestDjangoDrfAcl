from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth.hashers import make_password

from users.models import User
from documents.models import Document, DocumentPermission


class Command(BaseCommand):
    help = "Seed demo data: users, documents, ACL"

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete existing demo data first")

    @transaction.atomic
    def handle(self, *args, **opts):
        if opts["reset"]:
            demo_emails = ["admin@test.com", "user1@test.com", "user2@test.com"]
            User.objects.filter(email__in=demo_emails).delete()
            Document.objects.filter(title__startswith="Demo:").delete()

        def upsert_user(email, first, last, middle, role, raw_password):
            u, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "middle_name": middle,
                    "role": role,
                    "is_active": True,
                    "password_hash": make_password(raw_password),
                }
            )
            if not created:
                u.first_name = first
                u.last_name = last
                u.middle_name = middle
                u.role = role
                u.is_active = True
                u.password_hash = make_password(raw_password)
                u.save()
            return u

        admin = upsert_user("admin@test.com", "Admin", "Test", "Testovich",  User.ROLE_ADMIN, "admin12345")
        user1 = upsert_user("user1@test.com", "Ivan", "Petrov", "Ivanovich", User.ROLE_USER, "user12345")
        user2 = upsert_user("user2@test.com", "Maria", "Sidorova", "Dmitrievna", User.ROLE_USER, "user12345")

        doc1, _ = Document.objects.get_or_create(
            title="Demo: Public doc",
            owner=admin,
            defaults={"content": "Hello! This is a demo document."}
        )
        doc2, _ = Document.objects.get_or_create(
            title="Demo: Private doc",
            owner=admin,
            defaults={"content": "Only selected users can access this."}
        )

        DocumentPermission.objects.update_or_create(
            document=doc1, user=user1,
            defaults={"can_read": True, "can_update": True, "can_delete": False}
        )
        DocumentPermission.objects.update_or_create(
            document=doc1, user=user2,
            defaults={"can_read": True, "can_update": False, "can_delete": False}
        )
        DocumentPermission.objects.update_or_create(
            document=doc2, user=user2,
            defaults={"can_read": True, "can_update": True, "can_delete": True}
        )

        self.stdout.write(self.style.SUCCESS("Demo data created."))
        self.stdout.write("Logins:")
        self.stdout.write("  admin@test.com / admin12345")
        self.stdout.write("  user1@test.com / user12345")
        self.stdout.write("  user2@test.com / user12345")