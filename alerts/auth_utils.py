from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages


def restaurant_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("alerts:dashboard")
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "alerts/login.html")


def restaurant_logout(request):
    logout(request)
    return redirect("alerts:login")


@login_required
def dashboard(request):
    return render(request, "alerts/dashboard.html")