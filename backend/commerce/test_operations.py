from django.test import TestCase
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from .models import Expense
class OperationsTests(TestCase):
    def test_permissions(self):
        u=get_user_model().objects.create_user(username="staff",is_staff=True)
        self.client.force_login(u)
        self.assertEqual(self.client.get("/office/manage/expenses/").status_code,403)
        u.user_permissions.add(Permission.objects.get(codename="view_expense"))
        self.assertEqual(self.client.get("/office/manage/expenses/").status_code,200)
        self.assertEqual(self.client.post("/office/manage/expenses/add/",{"description":"test","amount":100}).status_code,403)
        u.user_permissions.add(Permission.objects.get(codename="add_expense"))
        self.assertEqual(self.client.post("/office/manage/expenses/add/",{"description":"test","amount":100}).status_code,302)
        self.assertEqual(Expense.objects.count(),1)
