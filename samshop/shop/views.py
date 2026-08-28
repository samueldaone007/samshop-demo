from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .cart import get_cart
from .models import Category, Product, Variant, CartItem, Order, OrderItem


def product_list(request):
    products = Product.objects.filter(is_active=True).prefetch_related("variants")
    categories = Category.objects.all()

    cat_slug = request.GET.get("category")
    if cat_slug and cat_slug != "all":
        products = products.filter(category__slug=cat_slug)

    return render(request, "shop/product_list.html", {
        "products": products,
        "categories": categories,
        "active_category": cat_slug or "all",
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    return render(request, "shop/product_detail.html", {"product": product})


@require_POST
def add_to_cart(request, variant_id):
    variant = get_object_or_404(Variant, id=variant_id)
    cart = get_cart(request)

    quantity = int(request.POST.get("quantity", 1))

    item, created = CartItem.objects.get_or_create(cart=cart, variant=variant)
    if not created:
        item.quantity += quantity
    else:
        item.quantity = quantity
    item.save()

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({
            "ok": True,
            "cart_count": cart.item_count,
            "cart_total": str(cart.total),
        })

    messages.success(request, f"Added {variant.product.name} ({variant.size}) to your receipt.")
    return redirect("shop:cart_view")


@require_POST
def remove_from_cart(request, item_id):
    cart = get_cart(request)
    item = get_object_or_404(CartItem, id=item_id, cart=cart)
    item.delete()

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "cart_count": cart.item_count, "cart_total": str(cart.total)})

    return redirect("shop:cart_view")


def cart_view(request):
    cart = get_cart(request)
    return render(request, "shop/cart.html", {"cart": cart})


def cart_drawer_partial(request):
    cart = get_cart(request)
    return render(request, "shop/_cart_drawer_items.html", {"cart": cart})


@login_required
def checkout(request):
    cart = get_cart(request)
    if cart.item_count == 0:
        messages.info(request, "Your receipt is empty — pick something off tonight's stock first.")
        return redirect("shop:product_list")

    if request.method == "POST":
        order = Order.objects.create(
            user=request.user,
            email=request.user.email or request.POST.get("email", ""),
            total=cart.total,
        )
        for item in cart.items.select_related("variant__product"):
            OrderItem.objects.create(
                order=order,
                product_name=item.variant.product.name,
                sku=item.variant.product.sku,
                size=item.variant.size,
                quantity=item.quantity,
                price=item.variant.product.price,
            )
            item.variant.stock = max(0, item.variant.stock - item.quantity)
            item.variant.save()
        cart.items.all().delete()
        return redirect("shop:order_confirmation", reference=order.reference)

    return render(request, "shop/checkout.html", {"cart": cart})


def order_confirmation(request, reference):
    order = get_object_or_404(Order, reference=reference)
    return render(request, "shop/order_confirmation.html", {"order": order})


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to SamsHop — you're tabbed in.")
            return redirect("shop:product_list")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})
