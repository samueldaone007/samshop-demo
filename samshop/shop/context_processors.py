from .cart import get_cart


def cart_context(request):
    """Makes the cart available on every template without passing it manually."""
    if request.path.startswith('/admin'):
        return {}
    try:
        cart = get_cart(request)
        return {"nav_cart": cart}
    except Exception:
        return {}
