import json
from django.http import JsonResponse
from alerts.models import Alert, Table, Waiter, WaiterCall, TableAssignment
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from orders.models import Order
from django.utils import timezone


@login_required
def index(request):
    try:
        waiter = Waiter.objects.get(user=request.user)
    except Waiter.DoesNotExist:
        waiter = None
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "claim":
            table_id = request.POST.get("table_id")
            table = Table.objects.get(id=table_id)
            if table.current_waiter is None:
                table.current_waiter = waiter
                table.save()
                if not TableAssignment.objects.filter(table=table, waiter=waiter, ended_at__isnull=True).exists():
                    TableAssignment.objects.create(table=table, waiter=waiter)

        elif action == "release":
            table_id = request.POST.get("table_id")
            table = Table.objects.get(id=table_id)
            if table.current_waiter == waiter:
                TableAssignment.objects.filter(
                    table=table, waiter=waiter, ended_at__isnull=True
                ).update(ended_at=timezone.now())
                table.current_waiter = None
                table.save()

        elif action == "help_request" and waiter:
            table_id = request.POST.get("table_id")
            table = get_object_or_404(Table, id=table_id)
            # Only allow the waiter who owns the table to request help for it
            if table.current_waiter == waiter:
                WaiterCall.objects.create(table_number=table.number)

        else:
            alert_type = request.POST.get("alert_type")
            alert_id = request.POST.get("alert_id")

            if alert_type == "order":
                alert = Alert.objects.get(id=alert_id)
                alert.order_item.status = "SERVED"
                alert.order_item.save()

            elif alert_type == "waiter":
                alert = WaiterCall.objects.get(id=alert_id)
                alert.is_resolved = True
                alert.save()

        return redirect("alerts:index")

    order_alerts = Alert.objects.all()
    waiter_alerts = WaiterCall.objects.filter(is_resolved=False)
    alerts = sorted(
        list(order_alerts) + list(waiter_alerts),
        key=lambda x: x.created_at,
        reverse=True
    )
    assigned_tables = Table.objects.filter(current_waiter__isnull=False).select_related('current_waiter__user')
    free_tables = Table.objects.filter(current_waiter__isnull=True)
    my_tables = Table.objects.filter(current_waiter=waiter) if waiter else []
    unpaid_orders = Order.objects.filter(paid=False).exclude(
        status__in=["CANCELLED"]
    ).prefetch_related('items__menu_item').order_by('created_at')

    return render(request, "alerts/index.html", {
        "alerts": alerts,
        "assigned_tables": assigned_tables,
        "free_tables": free_tables,
        "my_tables": my_tables,
        "waiter": waiter,
        "unpaid_orders": unpaid_orders,
    })

@login_required
def mark_order_paid(request, order_id):
    """
    Mark an order as paid.
    """
    if request.method == "POST":
        order = get_object_or_404(Order, id=order_id)
        order.paid = True
        order.save()
    return redirect("alerts:index")



@login_required(login_url="/")
def resolve_alert(request, alert_id):
    alert = get_object_or_404(Alert, id=alert_id)
    alert.save()

    return redirect("alerts:index")

def call_waiter(request):
    if request.method == "POST":
        data = json.loads(request.body)
        table_number = data.get("table_number")

        if table_number:
            WaiterCall.objects.create(table_number=int(table_number))
            return JsonResponse({"success": True})

    return JsonResponse({"success": False}, status=400)
