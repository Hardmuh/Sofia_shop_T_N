from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import redirect, render

from cart.cart import Cart

from .forms import CheckoutForm
from .models import OrderItem


@login_required
@transaction.atomic
def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.info(request, "Корзина пуста.")
        return redirect("catalog:product_list")

    initial = {
        "first_name": request.user.first_name,
        "last_name": request.user.last_name,
        "email": request.user.email,
        "phone": request.user.profile.phone,
        "address": request.user.profile.address,
    }
    form = CheckoutForm(request.POST or None, initial=initial)

    if request.method == "POST" and form.is_valid():
        order = form.save(commit=False)
        order.user = request.user
        order.save()

        for item in cart:
            OrderItem.objects.create(
                order=order,
                product=item["product"],
                price=item["price"],
                quantity=item["quantity"],
            )

        cart.clear()
        return redirect("orders:success", order_id=order.id)

    return render(request, "orders/checkout.html", {"form": form, "cart": cart})


@login_required
def success(request, order_id):
    order = request.user.orders.prefetch_related("items__product").get(id=order_id)
    return render(request, "orders/success.html", {"order": order})


@login_required
def history(request):
    orders = request.user.orders.prefetch_related("items__product")
    return render(request, "orders/history.html", {"orders": orders})
