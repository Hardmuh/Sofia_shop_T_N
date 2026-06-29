from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import Product

from .cart import Cart
from .forms import CartAddProductForm


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id, is_active=True)
    form = CartAddProductForm(request.POST)

    if form.is_valid():
        quantity = form.cleaned_data["quantity"]
        if product.stock <= 0:
            messages.error(request, "Товара нет в наличии.")
        else:
            cart.add(
                product=product,
                quantity=quantity,
                override_quantity=form.cleaned_data["override"],
            )
            messages.success(request, f"«{product.name}» добавлен в корзину.")

    return redirect(request.POST.get("next") or "cart:detail")


@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect("cart:detail")


def cart_detail(request):
    cart = Cart(request)
    for item in cart:
        item["update_quantity_form"] = CartAddProductForm(
            initial={"quantity": item["quantity"], "override": True}
        )
    return render(request, "cart/detail.html", {"cart": cart})
