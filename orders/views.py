from django.shortcuts import render, redirect
from django.contrib import messages
from django.forms import ModelForm
from .models import Order

# Create your views here.
# NOTE: For this project use FBV's (Function Based Views) not CBV's (Class Based Views) until the entire team is comfortable in working in the latter.


class OrderForm(ModelForm):
    class Meta:
        model = Order
        fields = ['menu_item', 'name', 'table']


def create(request):
    # retrieve menu_item_id from URL 
    menu_item_id = request.GET.get('menu_item_id')
    initial = {}
    if menu_item_id:
        initial['menu_item'] = menu_item_id
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Order created successfully!')
            return redirect('index')
    else:
        form = OrderForm(initial=initial)
    return render(request, 'orders/order_form.html', {'form': form})

def checkout(request):
    return render(request, "orders/checkout.html")
