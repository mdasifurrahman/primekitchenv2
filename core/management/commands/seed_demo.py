from django.core.management.base import BaseCommand
from core.models import (
    SiteSettings, MenuCategory, MenuItem, Service, Testimonial, ClientStat, PaymentMethod
)

class Command(BaseCommand):
    help = "Seed demo data (safe to re-run)."

    def handle(self, *args, **kwargs):
        SiteSettings.objects.get_or_create(id=1, defaults={
            "site_name": "Prime Kitchen",
            "tagline": "Premium Food Catering & Delivery Service",
        })

        cats = [
            ("Breakfast", "breakfast"),
            ("Lunch", "lunch"),
            ("Dinner", "dinner"),
            ("Snacks", "snacks"),
        ]
        for name, slug in cats:
            MenuCategory.objects.get_or_create(name=name, slug=slug)

        def add_item(cat_slug, name, desc, price, emoji):
            cat = MenuCategory.objects.get(slug=cat_slug)
            MenuItem.objects.get_or_create(
                category=cat, name=name,
                defaults={"description": desc, "price": price, "emoji": emoji, "is_active": True}
            )

        add_item("lunch", "Chicken Biryani", "Aromatic basmati rice with tender chicken, herbs & spices", 450, "🍛")
        add_item("dinner", "Grilled Chicken", "Juicy grilled chicken with special marinade & sides", 550, "🍗")
        add_item("lunch", "Caesar Salad", "Fresh greens, croutons, parmesan & homemade dressing", 320, "🥗")
        add_item("dinner", "Gourmet Pizza", "Wood-fired pizza with premium toppings & cheese", 650, "🍕")
        add_item("lunch", "Pasta Alfredo", "Creamy alfredo sauce with fresh pasta & vegetables", 480, "🍝")
        add_item("snacks", "Chocolate Cake", "Rich chocolate layers with creamy frosting", 380, "🍰")

        services = [
            ("Corporate Lunch", "Daily office lunch delivery with customizable menus. Fresh, healthy, and on-time delivery for your team.", "fas fa-building"),
            ("Event Catering", "Complete catering solutions for weddings, parties, and special events. We handle everything from setup to cleanup.", "fas fa-glass-cheers"),
            ("Party Orders", "Birthday parties, anniversaries, and celebrations. Delicious food packages designed to impress your guests.", "fas fa-birthday-cake"),
        ]
        for title, desc, icon in services:
            Service.objects.get_or_create(title=title, defaults={"description": desc, "icon_class": icon, "is_active": True})

        tests = [
            ("Ahmed Rahman", "CEO, Tech Solutions Ltd.", "AR", "Outstanding service for our corporate events! The food quality is exceptional and delivery is always on time. Highly recommended for office catering."),
            ("Sara Khan", "Event Organizer", "SK", "They catered our wedding reception and everything was perfect! The presentation was beautiful and our guests couldn't stop praising the food."),
            ("Mehedi Hasan", "Restaurant Owner", "MH", "Best catering service in Dhaka! Their menu variety is impressive and the taste is consistently excellent. We order from them weekly."),
        ]
        for name, title, initials, quote in tests:
            Testimonial.objects.get_or_create(author_name=name, defaults={"author_title": title, "author_initials": initials, "quote": quote, "is_active": True})

        stats = [
            ("fas fa-users", "Happy Clients", "2500+", 2500, 1),
            ("fas fa-calendar-check", "Events Catered", "5000+", 5000, 2),
            ("fas fa-truck", "Deliveries Made", "15000+", 15000, 3),
            ("fas fa-star", "Customer Rating", "4.9/5", 4.9, 4),
        ]
        for icon, label, value_text, count, order in stats:
            ClientStat.objects.get_or_create(label=label, defaults={
                "icon_class": icon, "value_text": value_text, "count_for_animation": count, "order": order, "is_active": True
            })

        for pm in [("Cash on Delivery", "Pay in cash when your order arrives."),
                   ("bKash", "Send money to 01XXXXXXXXX and mention your order ID."),
                   ("Nagad", "Send money to 01XXXXXXXXX and mention your order ID.")]:
            PaymentMethod.objects.get_or_create(name=pm[0], defaults={"instructions": pm[1], "is_active": True})

        self.stdout.write(self.style.SUCCESS("Demo data created/updated."))
