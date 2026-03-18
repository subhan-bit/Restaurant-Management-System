from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from .models import Waiter, Table, TableAssignment
from orders.models import Order

def restaurant_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("alerts:index")
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "alerts/login.html")


def restaurant_logout(request):
    logout(request)
    return redirect("alerts:login")


@staff_member_required
def manager_dashboard(request):
    waiters = Waiter.objects.all()
    waiter_data = []

    for waiter in waiters:
        tables = Table.objects.filter(current_waiter=waiter)
        lifetime_tables = TableAssignment.objects.filter(waiter=waiter).values('table').distinct().count()
        table_numbers = [str(t.number) for t in tables]
        orders = Order.objects.filter(table__in=table_numbers)
        total_revenue = sum(
            sum(item.price * item.quantity for item in order.items.all())
            for order in orders
        )
        waiter_data.append({
            "username": waiter.user.username,
            "tables_count": tables.count(),
            "tables": table_numbers,
            "total_revenue": round(total_revenue, 2),
            "lifetime_tables": lifetime_tables,
        })

    return render(request, "alerts/manager.html", {
        "waiter_data": waiter_data
    })