"""Helper to fetch-or-create the right Cart for the current request —
tied to the logged-in user if authenticated, otherwise to the session."""

from .models import Cart


def get_cart(request):
    if not request.session.session_key:
        request.session.create()

    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return cart

    cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key, user=None)
    return cart
