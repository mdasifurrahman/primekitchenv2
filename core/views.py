from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.conf import settings
from django.views.decorators.http import require_POST
from .models import (
    MenuCategory, MenuItem, Service, Testimonial, ClientStat,
    PaymentMethod, Order, OrderItem, SiteSettings
)
from .forms import ContactForm, FeedbackForm, CheckoutForm, NewsletterForm

def _get_cart(request):
    return request.session.get(settings.CART_SESSION_KEY, {})

def _save_cart(request, cart):
    request.session[settings.CART_SESSION_KEY] = cart
    request.session.modified = True

def home(request):
    services = Service.objects.filter(is_active=True)[:3]
    featured_items = MenuItem.objects.filter(is_active=True)[:6]
    testimonials = Testimonial.objects.filter(is_active=True)[:3]
    stats = ClientStat.objects.filter(is_active=True)[:4]
    categories = MenuCategory.objects.all()
    return render(request, "core/home.html", {
        "services": services,
        "featured_items": featured_items,
        "testimonials": testimonials,
        "stats": stats,
        "categories": categories,
    })

def services(request):
    return render(request, "core/services.html", {
        "services": Service.objects.filter(is_active=True),
    })

def menu(request):
    categories = MenuCategory.objects.all()
    items = MenuItem.objects.filter(is_active=True).select_related("category")
    return render(request, "core/menu.html", {"categories": categories, "items": items})

def about(request):
    return render(request, "core/about.html")

def clients(request):
    stats = ClientStat.objects.filter(is_active=True)
    testimonials = Testimonial.objects.filter(is_active=True)
    return render(request, "core/clients.html", {"stats": stats, "testimonials": testimonials})

def feedback(request):
    form = FeedbackForm()
    if request.method == "POST":
        form = FeedbackForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks! Your feedback has been submitted.")
            return redirect("feedback")
        messages.error(request, "Please fix the errors and try again.")
    return render(request, "core/feedback.html", {"form": form})

def contact(request):
    form = ContactForm()
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thanks! Your message has been sent.")
            return redirect("contact")
        messages.error(request, "Please fix the errors and try again.")
    return render(request, "core/contact.html", {"form": form})

@require_POST
def newsletter_subscribe(request):
    form = NewsletterForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, "Subscribed successfully!")
    else:
        messages.error(request, "That email is already subscribed or invalid.")
    return redirect(request.META.get("HTTP_REFERER", "/"))

def cart_view(request):
    cart = _get_cart(request)
    item_ids = [int(k) for k in cart.keys()] if cart else []
    items = MenuItem.objects.filter(id__in=item_ids, is_active=True)
    item_map = {i.id: i for i in items}
    lines = []
    total = 0
    for k, qty in cart.items():
        iid = int(k)
        mi = item_map.get(iid)
        if not mi:
            continue
        qty = int(qty)
        line_total = qty * int(mi.price)
        total += line_total
        lines.append({"item": mi, "qty": qty, "line_total": line_total})
    return render(request, "core/cart.html", {"lines": lines, "total": total})

def cart_add(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id, is_active=True)
    cart = _get_cart(request)
    cart[str(item.id)] = int(cart.get(str(item.id), 0)) + 1
    _save_cart(request, cart)
    messages.success(request, f"{item.name} added to cart.")
    return redirect(request.META.get("HTTP_REFERER", "/menu/"))

def cart_remove(request, item_id):
    cart = _get_cart(request)
    cart.pop(str(item_id), None)
    _save_cart(request, cart)
    messages.info(request, "Item removed.")
    return redirect("cart")

@require_POST
def cart_update(request, item_id):
    qty = int(request.POST.get("qty", 1))
    cart = _get_cart(request)
    if qty <= 0:
        cart.pop(str(item_id), None)
    else:
        cart[str(item_id)] = qty
    _save_cart(request, cart)
    return redirect("cart")

def checkout(request):
    cart = _get_cart(request)
    if not cart:
        messages.info(request, "Your cart is empty.")
        return redirect("menu")

    active_methods = PaymentMethod.objects.filter(is_active=True)
    form = CheckoutForm()
    form.fields["payment_method"].queryset = active_methods

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        form.fields["payment_method"].queryset = active_methods
        if form.is_valid():
            order = form.save(commit=False)
            order.status = "placed"
            order.save()

            item_ids = [int(k) for k in cart.keys()]
            items = {i.id: i for i in MenuItem.objects.filter(id__in=item_ids, is_active=True)}
            for k, qty in cart.items():
                iid = int(k)
                mi = items.get(iid)
                if not mi:
                    continue
                OrderItem.objects.create(
                    order=order,
                    item=mi,
                    quantity=int(qty),
                    unit_price=int(mi.price),
                )

            # clear cart
            request.session[settings.CART_SESSION_KEY] = {}
            request.session.modified = True

            messages.success(request, "Order placed successfully!")
            return redirect("order_thanks", order_id=order.id)
        messages.error(request, "Please fix the errors and try again.")

    return render(request, "core/checkout.html", {"form": form})

def order_thanks(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, "core/order_thanks.html", {"order": order})
