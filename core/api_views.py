from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import MenuItem, MenuCategory, Service, ClientStat
from .serializers import MenuItemSerializer, MenuCategorySerializer, ServiceSerializer, ClientStatSerializer

from rest_framework.generics import CreateAPIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from .serializers import ContactMessageSerializer, FeedbackSerializer, NewsletterSerializer, CheckoutSerializer

from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from .serializers import RegisterSerializer, OrderHistorySerializer
from .models import Order
from django.contrib.auth.models import User

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = RegisterSerializer

class MyOrdersListAPI(generics.ListAPIView):
    serializer_class = OrderHistorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Only return orders belonging to the person logged in
        return Order.objects.filter(user=self.request.user).order_by('-created_at')

class ContactCreateAPI(CreateAPIView):
    serializer_class = ContactMessageSerializer
    permission_classes = [AllowAny]

class FeedbackCreateAPI(CreateAPIView):
    serializer_class = FeedbackSerializer
    permission_classes = [AllowAny]

class NewsletterSubscribeAPI(CreateAPIView):
    serializer_class = NewsletterSerializer
    permission_classes = [AllowAny]

class CheckoutAPI(CreateAPIView):
    serializer_class = CheckoutSerializer
    # You can change this to [IsAuthenticated] later if you want
    # to force login before checkout
    permission_classes = [AllowAny]

class MenuItemListAPI(ListAPIView):
    queryset = MenuItem.objects.filter(is_active=True)
    serializer_class = MenuItemSerializer


class CategoryListAPI(ListAPIView):
    queryset = MenuCategory.objects.all()
    serializer_class = MenuCategorySerializer


class HomepageAPI(APIView):
    """
    Combines everything needed for the home screen in one request.
    Great for mobile apps to reduce network calls.
    """

    def get(self, request):
        services = Service.objects.filter(is_active=True)[:3]
        featured = MenuItem.objects.filter(is_active=True)[:6]
        stats = ClientStat.objects.filter(is_active=True)[:4]

        return Response({
            "services": ServiceSerializer(services, many=True).data,
            "featured_items": MenuItemSerializer(featured, many=True).data,
            "stats": ClientStatSerializer(stats, many=True).data,
        })