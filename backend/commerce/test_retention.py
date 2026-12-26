from datetime import timedelta
from uuid import uuid4
from django.test import TestCase
from django.utils import timezone
from django.contrib.auth import get_user_model
from .models import CartReminder,Notice
from .retention import scan_carts
class RetentionTests(TestCase):
    def test_opt_in_and_once(self):
        U=get_user_model()
        a=CartReminder.objects.create(user=U.objects.create_user(username="a"),key=uuid4(),enabled=True)
        b=CartReminder.objects.create(user=U.objects.create_user(username="b"),key=uuid4(),enabled=False)
        CartReminder.objects.update(updated=timezone.now()-timedelta(hours=25))
        self.assertEqual(scan_carts(),1)
        self.assertEqual(scan_carts(),0)
        self.assertEqual(Notice.objects.get().user_id,a.user_id)
