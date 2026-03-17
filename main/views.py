from django.shortcuts import render

# Create your views here. This is the root page avoid creating functionality here other than routing to apps.
# NOTE: For this project use FBV's (Function Based Views) not CBV's (Class Based Views) until the entire team is comfortable in working in the latter.

def index(request):    
    return render(request, "main/index.html", )
