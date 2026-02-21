from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("services/", views.services, name="services"),
    path("menu/", views.menu, name="menu"),
    path("about/", views.about, name="about"),
    path("clients/", views.clients, name="clients"),
    path("feedback/", views.feedback, name="feedback"),
    path("contact/", views.contact, name="contact"),

    # Cart & checkout
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<int:item_id>/", views.cart_add, name="cart_add"),
    path("cart/remove/<int:item_id>/", views.cart_remove, name="cart_remove"),
    path("cart/update/<int:item_id>/", views.cart_update, name="cart_update"),
    path("checkout/", views.checkout, name="checkout"),
    path("order/thanks/<int:order_id>/", views.order_thanks, name="order_thanks"),

    # newsletter
    path("newsletter/subscribe/", views.newsletter_subscribe, name="newsletter_subscribe"),
]
