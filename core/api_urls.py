from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .api_views import (
    HomepageAPI, MenuItemListAPI, CategoryListAPI,
    CheckoutAPI, ContactCreateAPI, FeedbackCreateAPI,
    NewsletterSubscribeAPI, MyOrdersListAPI
)

from .auth_api import (
    RegisterAPI, VerifyEmailAPI, ResendVerificationAPI, LoginAPI, MeAPI,
    PasswordResetRequestAPI, PasswordResetConfirmAPI,
)
from .api_viewsets import (
    MenuCategoryViewSet,
    MenuItemViewSet,
    ServiceViewSet,
    TestimonialViewSet,
    ClientStatViewSet,
    DealerViewSet,
    PaymentMethodViewSet,
    ContactMessageViewSet,
    FeedbackViewSet,
    NewsletterSubscriberViewSet,
    OrderViewSet,
    MediaFileViewSet,
    AdminUserViewSet,
)


router = DefaultRouter()
router.register(r"categories", MenuCategoryViewSet, basename="categories")
router.register(r"menu-items", MenuItemViewSet, basename="menu-items")
router.register(r"services", ServiceViewSet, basename="services")
router.register(r"testimonials", TestimonialViewSet, basename="testimonials")
router.register(r"stats", ClientStatViewSet, basename="stats")
router.register(r"dealers", DealerViewSet, basename="dealers")
router.register(r"payment-methods", PaymentMethodViewSet, basename="payment-methods")
router.register(r"contact-messages", ContactMessageViewSet, basename="contact-messages")
router.register(r"feedback", FeedbackViewSet, basename="feedback")
router.register(r"newsletter-subscribers", NewsletterSubscriberViewSet, basename="newsletter-subscribers")
router.register(r"orders", OrderViewSet, basename="orders")
router.register(r"media", MediaFileViewSet, basename="media")
router.register(r"admin/users", AdminUserViewSet, basename="admin-users")

urlpatterns = [
    # Data Fetching (GET)
    path('home/', HomepageAPI.as_view(), name='api_home'),
    path('menu/', MenuItemListAPI.as_view(), name='api_menu'),
    path('categories/', CategoryListAPI.as_view(), name='api_categories'),

    # Submissions (POST)
    path('checkout/', CheckoutAPI.as_view(), name='api_checkout'),
    path('contact/', ContactCreateAPI.as_view(), name='api_contact'),
    path('feedback/', FeedbackCreateAPI.as_view(), name='api_feedback'),
    path('newsletter/', NewsletterSubscribeAPI.as_view(), name='api_newsletter'),

    # --- Auth (email verification) ---
    path('auth/register/', RegisterAPI.as_view(), name='auth_register'),
    path('auth/verify/', VerifyEmailAPI.as_view(), name='auth_verify'),
    path('auth/resend-code/', ResendVerificationAPI.as_view(), name='auth_resend_code'),
    path('auth/login/', LoginAPI.as_view(), name='auth_login'),
    path('auth/me/', MeAPI.as_view(), name='auth_me'),

    # Password reset (email code)
    path('auth/password-reset/request/', PasswordResetRequestAPI.as_view(), name='auth_password_reset_request'),
    path('auth/password-reset/confirm/', PasswordResetConfirmAPI.as_view(), name='auth_password_reset_confirm'),

    # Legacy endpoint (kept)
    path('my-orders/', MyOrdersListAPI.as_view(), name='my_orders'),

    # Full CRUD API
    path('', include(router.urls)),
]