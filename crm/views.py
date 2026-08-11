from django.shortcuts import render, redirect, get_object_or_404
from shared.permissions import role_required
from django.db.models import Q
from .models import Customer


@role_required('Manager')
def customer_list(request):
    query = request.GET.get('q', '').strip()
    customers = Customer.objects.all().order_by('name')
    if query:
        customers = customers.filter(
            Q(name__icontains=query) | Q(email__icontains=query) | Q(phone__icontains=query)
        )
    return render(request, 'crm/customer_list.html', {
        'customers': customers,
        'query': query,
    })


@role_required('Manager')
def customer_detail(request, customer_id):
    customer = get_object_or_404(Customer, id=customer_id)
    orders = customer.orders.order_by('-created_at')
    return render(request, 'crm/customer_detail.html', {
        'customer': customer,
        'orders': orders,
    })


@role_required('Manager')
def customer_create(request):
    if request.method == 'POST':
        Customer.objects.create(
            name=request.POST.get('name', '').strip(),
            email=request.POST.get('email', '').strip(),
            phone=request.POST.get('phone', '').strip(),
            notes=request.POST.get('notes', '').strip(),
        )
        return redirect('crm:customer_list')
    return render(request, 'crm/customer_form.html')