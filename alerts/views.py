import json
from django.http import JsonResponse
from .models import Alert, WaiterCall
from django.shortcuts import render, redirect

# Create your views here.
# NOTE: For this project use FBV's (Function Based Views) not CBV's (Class Based Views) until the entire team is comfortable in working in the latter 

def index(request):
    if request.method == "POST":
        alert_id = request.POST.get("alert_id")

        alert = Alert.objects.get(id=alert_id)
        order = alert.order_item
        order.status = "SERVED"
        order.save()
        return redirect("/alerts/")

    alerts = Alert.objects.all().order_by("-created_at")
    return render(request, "alerts/index.html", {"alerts": alerts})


def index(request):

    if request.method == "POST":
        alert_id = request.POST.get("alert_id")
        alert = WaiterCall.objects.get(id=alert_id)
        alert.is_resolved = True
        alert.save()

    alerts = WaiterCall.objects.filter(is_resolved=False).order_by("-created_at")
    return render(request, "alerts/index.html", {"alerts": alerts})


def call_waiter(request):
    if request.method == "POST":
        data = json.loads(request.body)
        table_number = data.get("table_number")

        if table_number:
            WaiterCall.objects.create(table_number=table_number)
            return JsonResponse({"success": True})

    return JsonResponse({"success": False}, status=400)