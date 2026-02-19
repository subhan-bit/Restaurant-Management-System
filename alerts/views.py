from .models import Alert
from django.shortcuts import render

# Create your views here.
# NOTE: For this project use FBV's (Function Based Views) not CBV's (Class Based Views) until the entire team is comfortable in working in the latter 

def index(request):
    alerts = Alert.objects.all().order_by("-created_at")
    return render(request, "alerts/index.html", {"alerts": alerts})