import json
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from alerts.models import Alert, Table, Waiter, TableAssignemnt


@login_required
def index(request):
    
    if request.method == "POST":
        alert_id = request.POST.get("alert_id")
        alert = Alert.objects.get(id=alert_id)
        order = alert.order_item
        order.status = "SERVED"
        order.save()
        return redirect("/alerts/")

    alerts = Alert.objects.all().order_by("-created_at")

    return render(request, "alerts/index.html", {
        "alerts": alerts
    })


def call_waiter(request):
    return JsonResponse({"success": False}, status=400)