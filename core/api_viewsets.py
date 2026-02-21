from rest_framework import viewsets, mixins
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from . import models
from .serializers import (
    MenuCategorySerializer,
    MenuItemSerializer,
    ServiceSerializer,
    TestimonialSerializer,
    ClientStatSerializer,
    DealerSerializer,
    PaymentMethodSerializer,
    ContactMessageSerializer,
    FeedbackSerializer,
    NewsletterSerializer,
    OrderHistorySerializer,
    CheckoutSerializer,
    MediaFileSerializer,
    AdminUserSerializer,
)

from django.contrib.auth import get_user_model

User = get_user_model()


from .permissions import IsAdminOrManagerOrReadOnly, IsAdminOrManager


class MenuCategoryViewSet(viewsets.ModelViewSet):
    queryset = models.MenuCategory.objects.all()
    serializer_class = MenuCategorySerializer
    permission_classes = [IsAdminOrManagerOrReadOnly]


class MenuItemViewSet(viewsets.ModelViewSet):
    queryset = models.MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    permission_classes = [IsAdminOrManagerOrReadOnly]


class ServiceViewSet(viewsets.ModelViewSet):
    queryset = models.Service.objects.all()
    serializer_class = ServiceSerializer
    permission_classes = [IsAdminOrManagerOrReadOnly]


class TestimonialViewSet(viewsets.ModelViewSet):
    queryset = models.Testimonial.objects.all()
    serializer_class = TestimonialSerializer
    permission_classes = [IsAdminOrManagerOrReadOnly]


class ClientStatViewSet(viewsets.ModelViewSet):
    queryset = models.ClientStat.objects.all()
    serializer_class = ClientStatSerializer
    permission_classes = [IsAdminOrManagerOrReadOnly]


class DealerViewSet(viewsets.ModelViewSet):
    queryset = models.Dealer.objects.all()
    serializer_class = DealerSerializer
    permission_classes = [IsAdminOrManagerOrReadOnly]


class PaymentMethodViewSet(viewsets.ModelViewSet):
    queryset = models.PaymentMethod.objects.all()
    serializer_class = PaymentMethodSerializer
    permission_classes = [IsAdminOrManagerOrReadOnly]


class ContactMessageViewSet(viewsets.ReadOnlyModelViewSet, mixins.CreateModelMixin):
    """Allow public to create messages; admin can list."""

    queryset = models.ContactMessage.objects.all().order_by("-created_at")
    serializer_class = ContactMessageSerializer

    def get_permissions(self):
        if self.action == "create":
            return [AllowAny()]
        return [IsAdminOrManager()]


class FeedbackViewSet(viewsets.ReadOnlyModelViewSet, mixins.CreateModelMixin):
    queryset = models.Feedback.objects.all().order_by("-created_at")
    serializer_class = FeedbackSerializer

    def get_permissions(self):
        if self.action == "create":
            return [AllowAny()]
        return [IsAdminOrManager()]


class NewsletterSubscriberViewSet(viewsets.ReadOnlyModelViewSet, mixins.CreateModelMixin):
    queryset = models.NewsletterSubscriber.objects.all().order_by("-created_at")
    serializer_class = NewsletterSerializer

    def get_permissions(self):
        if self.action == "create":
            return [AllowAny()]
        return [IsAdminOrManager()]


class OrderViewSet(viewsets.ModelViewSet):
    """Checkout (create) is public; listing is admin-only unless authenticated user."""

    queryset = models.Order.objects.all().order_by("-created_at")

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return CheckoutSerializer
        return OrderHistorySerializer

    def get_permissions(self):
        if self.action == "create":
            return [AllowAny()]
        if self.request.user and (self.request.user.is_staff or self.request.user.is_superuser):
            return [IsAdminUser()]
        return [IsAuthenticated()]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user and user.is_staff:
            return qs
        if user and user.is_authenticated:
            return qs.filter(user=user)
        return qs.none()

    def perform_create(self, serializer):
        # attach user if logged in
        user = self.request.user if self.request.user.is_authenticated else None
        serializer.save(user=user)


class MediaFileViewSet(viewsets.ModelViewSet):
    queryset = models.MediaFile.objects.all().order_by("-created_at")
    serializer_class = MediaFileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return super().get_queryset()
        return super().get_queryset().filter(uploaded_by=user)

    def perform_create(self, serializer):
        serializer.save(uploaded_by=self.request.user)

    def destroy(self, request, *args, **kwargs):
        obj = self.get_object()
        # Delete file from storage
        if obj.file:
            obj.file.delete(save=False)
        return super().destroy(request, *args, **kwargs)


class AdminUserViewSet(viewsets.ModelViewSet):
    """Admin/Manager user management (list/update staff flags, view profile)."""

    queryset = User.objects.all().order_by("-date_joined")
    serializer_class = AdminUserSerializer
    permission_classes = [IsAdminOrManager]

