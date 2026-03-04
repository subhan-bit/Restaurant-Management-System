import json
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required


@login_required
def index(request):
    
    if request.method == "POST":
        alert_id = request.POST.get("alert_id")
        alert_type = request.POST.get("alert_type")

        if alert_type == "order":
            alert = Alert.objects.get(id=alert_id)
            order = alert.order_item
            order.status = "SERVED"
            order.save()

        elif alert_type == "waiter":
            alert = WaiterCall.objects.get(id=alert_id)
            alert.is_resolved = True
            alert.save()

        return redirect("/alerts/")

    order_alerts = Alert.objects.all()
    waiter_alerts = WaiterCall.objects.filter(is_resolved=False)

    combined_alerts = sorted(
        list(order_alerts) + list(waiter_alerts),
        key=lambda x: x.created_at,
        reverse=True
    )

    return render(request, "alerts/index.html", {
        "alerts": combined_alerts
    })


def call_waiter(request):
    if request.method == "POST":
        data = json.loads(request.body)
        table_number = data.get("table_number")

        if table_number:
            WaiterCall.objects.create(table_number=table_number)
            return JsonResponse({"success": True})

    return JsonResponse({"success": False}, status=400)
