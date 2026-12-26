from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.admin.models import LogEntry
class AuditTests(TestCase):
    def test_audit_and_health(self):
        U=get_user_model()
        self.assertEqual(self.client.get("/healthz/").status_code,200)
        self.client.force_login(U.objects.create_user(username="staff",is_staff=True))
        self.assertEqual(self.client.get("/office/audit/").status_code,403)
        self.client.force_login(U.objects.create_superuser(username="manager",password="test"))
        self.assertEqual(self.client.post("/office/manage/expenses/add/",{"description":"test","amount":100}).status_code,302)
        self.assertEqual(LogEntry.objects.count(),1)
        self.assertEqual(self.client.get("/office/audit/").status_code,200)
