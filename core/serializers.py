from rest_framework import serializers
from django.utils import timezone
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
import random
from django.contrib.auth.password_validation import validate_password

from .email_utils import send_verification_code_email, send_password_reset_code_email
from .models import (
    SiteSettings, MenuCategory, MenuItem, Service,
    Testimonial, ClientStat, Order, OrderItem,
    UserProfile, EmailVerificationCode, PasswordResetCode, MediaFile,
    Dealer, PaymentMethod, NewsletterSubscriber, ContactMessage, Feedback
)

User = get_user_model()

class RegisterSerializer(serializers.Serializer):
    """Register user and send a 6-digit email verification code via SMTP."""

    name = serializers.CharField(max_length=120)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=50, allow_blank=True, required=False)
    password = serializers.CharField(write_only=True, min_length=6)

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists() or User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def create(self, validated_data):
        email = validated_data["email"].lower().strip()
        name = validated_data["name"].strip()
        phone = (validated_data.get("phone") or "").strip()

        # Use email as username for simpler auth
        user = User.objects.create_user(
            username=email,
            email=email,
            password=validated_data["password"],
            first_name=name,
            is_active=False,
        )

        # Ensure profile exists (signal will create too, but we set fields here)
        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.full_name = name
        profile.phone = phone
        profile.email_verified = False
        profile.save(update_fields=["full_name", "phone", "email_verified"])

        code = f"{random.randint(0, 999999):06d}"
        EmailVerificationCode.objects.create(
            user=user,
            code=code,
            expires_at=timezone.now() + timezone.timedelta(minutes=10),
        )

        send_verification_code_email(email, code, minutes_valid=10)

        return user


class VerifyEmailSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(min_length=6, max_length=6)

    def validate(self, attrs):
        email = attrs["email"].lower().strip()
        code = attrs["code"].strip()
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist as exc:
            raise serializers.ValidationError({"email": "No account found for this email."}) from exc

        latest = EmailVerificationCode.objects.filter(user=user, code=code).order_by("-created_at").first()
        if not latest or not latest.is_valid():
            raise serializers.ValidationError({"code": "Invalid or expired verification code."})

        attrs["user"] = user
        attrs["code_obj"] = latest
        return attrs

    def save(self, **kwargs):
        user = self.validated_data["user"]
        code_obj = self.validated_data["code_obj"]
        code_obj.used_at = timezone.now()
        code_obj.save(update_fields=["used_at"])

        user.is_active = True
        user.save(update_fields=["is_active"])

        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.email_verified = True
        profile.save(update_fields=["email_verified"])

        # Issue JWT tokens
        refresh = RefreshToken.for_user(user)
        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }


class ResendVerificationSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate(self, attrs):
        email = attrs["email"].lower().strip()
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist as exc:
            raise serializers.ValidationError({"email": "No account found for this email."}) from exc

        profile, _ = UserProfile.objects.get_or_create(user=user)
        if profile.email_verified:
            raise serializers.ValidationError({"email": "Email is already verified."})

        attrs["user"] = user
        return attrs

    def save(self, **kwargs):
        user = self.validated_data["user"]
        code = f"{random.randint(0, 999999):06d}"
        EmailVerificationCode.objects.create(
            user=user,
            code=code,
            expires_at=timezone.now() + timezone.timedelta(minutes=10),
        )
        send_verification_code_email(user.email, code, minutes_valid=10)
        return {"detail": "Verification code sent."}


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs["email"].lower().strip()
        password = attrs["password"]
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist as exc:
            raise serializers.ValidationError({"email": "Invalid credentials."}) from exc

        if not user.check_password(password):
            raise serializers.ValidationError({"email": "Invalid credentials."})

        profile, _ = UserProfile.objects.get_or_create(user=user)
        if not profile.email_verified or not user.is_active:
            raise serializers.ValidationError({"email": "Email is not verified."})

        refresh = RefreshToken.for_user(user)
        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }


class UserProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = UserProfile
        fields = ["username", "email", "full_name", "phone", "email_verified", "role"]


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def save(self, **kwargs):
        # Always return success to avoid account enumeration
        email = self.validated_data["email"].lower().strip()
        user = User.objects.filter(email__iexact=email).first()
        if not user:
            return {"detail": "If the email exists, a reset code was sent."}

        code = f"{random.randint(0, 999999):06d}"
        PasswordResetCode.objects.create(
            user=user,
            code=code,
            expires_at=timezone.now() + timezone.timedelta(minutes=10),
        )
        send_password_reset_code_email(user.email, code, minutes_valid=10)
        return {"detail": "If the email exists, a reset code was sent."}


class PasswordResetConfirmSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(min_length=6, max_length=6)
    new_password = serializers.CharField(write_only=True, min_length=6)

    def validate(self, attrs):
        email = attrs["email"].lower().strip()
        code = attrs["code"].strip()
        user = User.objects.filter(email__iexact=email).first()
        if not user:
            raise serializers.ValidationError({"code": "Invalid or expired reset code."})

        code_obj = PasswordResetCode.objects.filter(user=user, code=code).order_by("-created_at").first()
        if not code_obj or not code_obj.is_valid():
            raise serializers.ValidationError({"code": "Invalid or expired reset code."})

        # Validate password with Django validators
        validate_password(attrs["new_password"], user=user)

        attrs["user"] = user
        attrs["code_obj"] = code_obj
        return attrs

    def save(self, **kwargs):
        user = self.validated_data["user"]
        code_obj = self.validated_data["code_obj"]
        new_password = self.validated_data["new_password"]

        user.set_password(new_password)
        user.save(update_fields=["password"])

        code_obj.used_at = timezone.now()
        code_obj.save(update_fields=["used_at"])

        return {"detail": "Password updated successfully."}

class SiteSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSettings
        fields = '__all__'

class MenuItemSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name')

    class Meta:
        model = MenuItem
        fields = ['id', 'name', 'description', 'price', 'emoji', 'category', 'category_name', 'is_active']

class MenuCategorySerializer(serializers.ModelSerializer):
    # This allows you to nest items inside the category API if needed
    items = MenuItemSerializer(many=True, read_only=True)

    class Meta:
        model = MenuCategory
        fields = ['id', 'name', 'slug', 'items']

class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = '__all__'

class ClientStatSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClientStat
        fields = '__all__'


class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ["full_name", "email", "phone", "event_type", "message"]

class FeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = ["name", "email", "rating", "feedback_type", "message"]

class NewsletterSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewsletterSubscriber
        fields = ["email"]


class OrderItemCreateSerializer(serializers.ModelSerializer):
    # We use this to receive items during checkout
    class Meta:
        model = OrderItem
        fields = ['item', 'quantity']


class CheckoutSerializer(serializers.ModelSerializer):
    # This allows the frontend to send a list of items inside the order request
    items = OrderItemCreateSerializer(many=True)

    class Meta:
        model = Order
        fields = ["full_name", "email", "phone", "address", "payment_method", "items"]

    def create(self, validated_data):
        items_data = validated_data.pop('items')
        # 1. Create the Order
        order = Order.objects.create(**validated_data, status="placed")

        # 2. Create the Order Items
        for item_data in items_data:
            menu_item = item_data['item']
            OrderItem.objects.create(
                order=order,
                item=menu_item,
                quantity=item_data['quantity'],
                unit_price=menu_item.price  # Capture current price
            )
        return order


class OrderItemDetailSerializer(serializers.ModelSerializer):
    item_name = serializers.ReadOnlyField(source='item.name')

    class Meta:
        model = OrderItem
        fields = ['item_name', 'quantity', 'unit_price', 'line_total']


class OrderHistorySerializer(serializers.ModelSerializer):
    items = OrderItemDetailSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'created_at', 'status', 'total_amount', 'items']


# --- Admin/CRUD serializers for full API ---


class DealerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dealer
        fields = "__all__"


class PaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = "__all__"


class TestimonialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Testimonial
        fields = "__all__"


class MediaFileSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = MediaFile
        fields = ["id", "file", "url", "created_at"]
        read_only_fields = ["id", "created_at", "url"]

    def get_url(self, obj):
        request = self.context.get("request")
        if not obj.file:
            return None
        if request is None:
            return obj.file.url
        return request.build_absolute_uri(obj.file.url)


class AdminUserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "is_active", "is_staff", "date_joined", "profile"]
        read_only_fields = ["id", "username", "email", "date_joined"]
