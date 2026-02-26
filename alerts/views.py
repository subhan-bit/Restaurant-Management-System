from .models import Alert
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

def unpaid_tables(request):
    """
    Stub page for the user story:
    'As a waiter, I want to see which tables have received their orders but have yet to pay'
    """
    return render(request, "alerts/unpaid_tables.html")
