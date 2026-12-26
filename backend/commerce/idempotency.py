import hashlib,json
from django.contrib.auth import get_user_model
from .models import CheckoutRequest
def claim(user,key,counts,code):
    get_user_model().objects.select_for_update().get(pk=user.pk)
    fingerprint=hashlib.sha256(json.dumps([sorted((int(k),q) for k,q in counts.items()),code],separators=(",",":")).encode()).hexdigest()
    if key is None: return None,False
    row,_=CheckoutRequest.objects.get_or_create(customer=user,key=key,defaults={"fingerprint":fingerprint})
    return row,row.fingerprint!=fingerprint
