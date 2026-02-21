from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import uuid


class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    full_name = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    email_verified = models.BooleanField(default=False)

    ROLE_CHOICES = [
        ("admin", "Admin"),
        ("manager", "Manager"),
        ("staff", "Staff"),
        ("customer", "Customer"),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="customer")

    def __str__(self):
        return self.full_name or self.user.get_username()


class EmailVerificationCode(models.Model):
    """Stores short-lived email verification codes for registration."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="email_codes")
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["user", "code"]) ]

    def is_valid(self):
        return self.used_at is None and self.expires_at > timezone.now()


class PasswordResetCode(models.Model):
    """Stores short-lived password reset codes."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="password_reset_codes")
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        indexes = [models.Index(fields=["user", "code"])]

    def is_valid(self):
        return self.used_at is None and self.expires_at > timezone.now()


class MediaFile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file = models.FileField(upload_to="uploads/%Y/%m/%d/")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file.name

class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class SiteSettings(models.Model):
    site_name = models.CharField(max_length=120, default="Prime Kitchen")
    tagline = models.CharField(max_length=200, blank=True, default="Premium Food Catering & Delivery Service")
    phone_primary = models.CharField(max_length=50, blank=True, default="+880 1711-222333")
    phone_secondary = models.CharField(max_length=50, blank=True, default="+880 1911-444555")
    email_primary = models.EmailField(blank=True, default="info@deliciouscatering.bd")
    email_orders = models.EmailField(blank=True, default="orders@deliciouscatering.bd")
    address = models.TextField(blank=True, default="Dhanmondi, Dhaka-1205\nBangladesh")
    working_hours = models.CharField(max_length=120, blank=True, default="Everyday: 8:00 AM - 11:00 PM")
    footer_note = models.CharField(max_length=200, blank=True, default="© 2026 Prime Kitchen. All Rights Reserved. | A Product of Prime Tech")

    def __str__(self):
        return "Site Settings"

    class Meta:
        verbose_name_plural = "Site settings"

class MenuCategory(models.Model):
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=60, unique=True)

    def __str__(self):
        return self.name

class MenuItem(TimestampedModel):
    category = models.ForeignKey(MenuCategory, on_delete=models.PROTECT, related_name="items")
    name = models.CharField(max_length=120)
    description = models.CharField(max_length=240, blank=True)
    price = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    emoji = models.CharField(max_length=8, blank=True, default="🍽️")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Service(models.Model):
    title = models.CharField(max_length=120)
    description = models.TextField()
    icon_class = models.CharField(max_length=80, default="fas fa-star")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class Testimonial(models.Model):
    author_name = models.CharField(max_length=120)
    author_title = models.CharField(max_length=120, blank=True)
    author_initials = models.CharField(max_length=4, blank=True)
    quote = models.TextField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.author_name}"

class ClientStat(models.Model):
    icon_class = models.CharField(max_length=80, default="fas fa-users")
    label = models.CharField(max_length=120)
    value_text = models.CharField(max_length=20, help_text="Displayed value e.g. 2500+ or 4.9/5")
    count_for_animation = models.FloatField(null=True, blank=True, help_text="Used for animation target (optional).")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.label

class Dealer(models.Model):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=60, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class PaymentMethod(models.Model):
    name = models.CharField(max_length=80)
    instructions = models.TextField(blank=True, help_text="What the customer should do (Bkash number etc.)")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Order(TimestampedModel):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("placed", "Placed"),
        ("paid", "Paid"),
        ("cancelled", "Cancelled"),
    ]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    full_name = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    address = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="placed")
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Order #{self.id} ({self.status})"

    @property
    def total_amount(self):
        return sum(i.line_total for i in self.items.all())

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    item = models.ForeignKey(MenuItem, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    unit_price = models.PositiveIntegerField()

    @property
    def line_total(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f"{self.item} x {self.quantity}"

class NewsletterSubscriber(TimestampedModel):
    email = models.EmailField(unique=True)

    def __str__(self):
        return self.email

class ContactMessage(TimestampedModel):
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True)
    event_type = models.CharField(max_length=60, blank=True)
    message = models.TextField()

    def __str__(self):
        return f"{self.full_name} ({self.email})"

class Feedback(TimestampedModel):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], null=True, blank=True)
    feedback_type = models.CharField(max_length=40, blank=True)
    message = models.TextField()

    def __str__(self):
        return f"{self.name} ({self.rating or '-'}/5)"
