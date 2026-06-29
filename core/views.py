from django.shortcuts import render

from catalog.models import Category, Product


def home(request):
    categories = Category.objects.filter(is_active=True)[:6]
    featured_products = (
        Product.objects.filter(is_active=True, is_featured=True)
        .select_related("category")[:8]
    )
    return render(
        request,
        "core/home.html",
        {
            "categories": categories,
            "featured_products": featured_products,
        },
    )


def about(request):
    return render(request, "core/about.html")
