from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Alert, HelpRequest
from django.shortcuts import render, redirect
from orders.models import Order

# Create your views here.
# NOTE: For this project use FBV's (Function Based Views) not CBV's (Class Based Views) until the entire team is comfortable in working in the latter 

def index(request):
    if request.method == "POST":
        alert_id = request.POST.get("alert_id")

        alert = Alert.objects.get(id=alert_id)
        order = alert.order_item
        order.status = "SERVED"
        if not alert.help_requested or alert.resolved:
            order.status = "SERVED"
            order.save()
            alert.delete()  # Remove alert completely from the list
        else:
            # Help request is active, cannot serve yet
            pass  # Optionally, show a message to the user

        return redirect("/alerts/")
    
    alerts = Alert.objects.all().order_by("-created_at")
    return render(request, "alerts/index.html", {"alerts": alerts})

@login_required
def create_help_request(request, order_id):
    if request.method == "POST":
        order = get_object_or_404(Order, id=order_id)

        HelpRequest.objects.get_or_create(
            waiter=request.user,
            order_item=order
        )

        alert = Alert.objects.filter(order_item=order).first()
        if alert:
            alert.help_requested = True
            alert.save()

    return redirect("/alerts/")

@login_required
def resolve_alert(request, alert_id):
    if request.method == "POST":
        alert = get_object_or_404(Alert, id=alert_id)
        alert.resolved = True 
        alert.save()
    return redirect("/alerts/")  