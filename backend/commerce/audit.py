from django.contrib.admin.models import LogEntry,ADDITION,CHANGE
from django.contrib.contenttypes.models import ContentType
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import PermissionDenied
from django.db import connection,DatabaseError
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET
def record(user,obj,created=False,fields=()):
    LogEntry.objects.create(user=user,content_type=ContentType.objects.get_for_model(obj),object_id=str(obj.pk),object_repr=f"{obj._meta.model_name} #{obj.pk}",action_flag=ADDITION if created else CHANGE,change_message=", ".join(fields))
@staff_member_required
def audit(request):
    if not request.user.is_superuser: raise PermissionDenied
    return render(request,"commerce/audit.html",{"rows":LogEntry.objects.select_related("user","content_type").order_by("-action_time")[:200]})
@require_GET
def health(request):
    try:
        with connection.cursor() as cursor: cursor.execute("SELECT 1"); cursor.fetchone()
    except DatabaseError:
        return JsonResponse({"ready":False},status=503)
    return JsonResponse({"ready":True})
