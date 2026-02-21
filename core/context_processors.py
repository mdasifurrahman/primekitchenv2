from django.conf import settings
from .models import MenuItem, SiteSettings

def cart_summary(request):
    cart = request.session.get(settings.CART_SESSION_KEY, {})
    item_ids = [int(k) for k in cart.keys()] if cart else []
    items = {i.id: i for i in MenuItem.objects.filter(id__in=item_ids)}
    total_qty = 0
    total_amt = 0
    for k, qty in cart.items():
        iid = int(k)
        mi = items.get(iid)
        if mi:
            total_qty += int(qty)
            total_amt += int(qty) * int(mi.price)

    site = SiteSettings.objects.first()
    return {
        "cart_total_qty": total_qty,
        "cart_total_amount": total_amt,
        "site_settings": site,
    }
