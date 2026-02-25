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
        if request.user.is_authenticated:
            order.status = "SERVED"
            order.save()

        return redirect("/")
    
    alerts = Alert.objects.all().order_by("-created_at")
    return render(request, "alerts/index.html", {"alerts": alerts})

@login_required(login_url='/')
def create_help_request(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    help_request, created = HelpRequest.objects.get_or_create(
        waiter=request.user,
        order_item=order
    )

    return redirect("/alerts/")

@login_required
def resolve_alert(request, alert_id):
    if request.method == "POST":
        alert = get_object_or_404(Alert, id=alert_id)
        alert.resolved = True 
        alert.save()
    return redirect("/alerts/")  