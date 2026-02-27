from .models import Alert
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

# Create your views here.
# NOTE: For this project use FBV's (Function Based Views) not CBV's (Class Based Views) until the entire team is comfortable in working in the latter 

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
    return render(request, "alerts/index.html", {"alerts": alerts})
