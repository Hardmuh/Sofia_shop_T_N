from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import Profile
from catalog.models import Category, Product
from orders.models import Order

from .forms import (
    CategoryForm,
    OrderStatusForm,
    ProductForm,
    ProductImageFormSet,
)


@staff_member_required
def index(request):
    context = {
        "product_count": Product.objects.count(),
        "category_count": Category.objects.count(),
        "order_count": Order.objects.count(),
        "user_count": Profile.objects.count(),
        "latest_orders": Order.objects.select_related("user")[:8],
    }
    return render(request, "dashboard/index.html", context)


@staff_member_required
def product_list(request):
    products = Product.objects.select_related("category")
    return render(request, "dashboard/product_list.html", {"products": products})


@staff_member_required
@transaction.atomic
def product_create(request):
    product = Product()
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    formset = ProductImageFormSet(
        request.POST or None,
        request.FILES or None,
        instance=product,
    )

    if request.method == "POST" and form.is_valid() and formset.is_valid():
        product = form.save()
        formset.instance = product
        formset.save()
        messages.success(request, "Товар создан.")
        return redirect("dashboard:product_list")

    return render(
        request,
        "dashboard/product_form.html",
        {"form": form, "formset": formset, "title": "Новый товар"},
    )


@staff_member_required
@transaction.atomic
def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    formset = ProductImageFormSet(
        request.POST or None,
        request.FILES or None,
        instance=product,
    )

    if request.method == "POST" and form.is_valid() and formset.is_valid():
        form.save()
        formset.save()
        messages.success(request, "Товар обновлён.")
        return redirect("dashboard:product_list")

    return render(
        request,
        "dashboard/product_form.html",
        {"form": form, "formset": formset, "title": "Редактирование товара"},
    )


@staff_member_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        product.delete()
        messages.success(request, "Товар удалён.")
        return redirect("dashboard:product_list")
    return render(
        request,
        "dashboard/confirm_delete.html",
        {"object": product, "back_url": "dashboard:product_list"},
    )


@staff_member_required
def category_list(request):
    categories = Category.objects.all()
    return render(request, "dashboard/category_list.html", {"categories": categories})


@staff_member_required
def category_create(request):
    form = CategoryForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Категория создана.")
        return redirect("dashboard:category_list")
    return render(
        request,
        "dashboard/simple_form.html",
        {"form": form, "title": "Новая категория"},
    )


@staff_member_required
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    form = CategoryForm(request.POST or None, request.FILES or None, instance=category)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Категория обновлена.")
        return redirect("dashboard:category_list")
    return render(
        request,
        "dashboard/simple_form.html",
        {"form": form, "title": "Редактирование категории"},
    )


@staff_member_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        category.delete()
        messages.success(request, "Категория удалена.")
        return redirect("dashboard:category_list")
    return render(
        request,
        "dashboard/confirm_delete.html",
        {"object": category, "back_url": "dashboard:category_list"},
    )


@staff_member_required
def order_list(request):
    orders = Order.objects.select_related("user")
    return render(request, "dashboard/order_list.html", {"orders": orders})


@staff_member_required
def order_update(request, pk):
    order = get_object_or_404(Order.objects.prefetch_related("items__product"), pk=pk)
    form = OrderStatusForm(request.POST or None, instance=order)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Статус заказа обновлён.")
        return redirect("dashboard:order_list")
    return render(
        request,
        "dashboard/order_form.html",
        {"order": order, "form": form},
    )
