from django.contrib import admin
from .admin_site import prime_admin_site
from . import models

@admin.register(models.SiteSettings, site=prime_admin_site)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Branding", {"fields": ("site_name", "tagline")}),
        ("Contact", {"fields": ("phone_primary", "phone_secondary", "email_primary", "email_orders", "address", "working_hours")}),
        ("Footer", {"fields": ("footer_note",)}),
    )

@admin.register(models.MenuCategory, site=prime_admin_site)
class MenuCategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)

@admin.register(models.MenuItem, site=prime_admin_site)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "is_active", "updated_at")
    list_filter = ("category", "is_active")
    search_fields = ("name", "description")
    list_editable = ("is_active",)

@admin.register(models.Service, site=prime_admin_site)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "is_active")
    list_editable = ("is_active",)
    search_fields = ("title",)

@admin.register(models.Testimonial, site=prime_admin_site)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("author_name", "author_title", "is_active")
    list_editable = ("is_active",)
    search_fields = ("author_name", "quote")

@admin.register(models.ClientStat, site=prime_admin_site)
class ClientStatAdmin(admin.ModelAdmin):
    list_display = ("label", "value_text", "order", "is_active")
    list_editable = ("order", "is_active")
    ordering = ("order",)

@admin.register(models.Dealer, site=prime_admin_site)
class DealerAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "email", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "phone", "email")

@admin.register(models.PaymentMethod, site=prime_admin_site)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active")
    list_editable = ("is_active",)

class OrderItemInline(admin.TabularInline):
    model = models.OrderItem
    extra = 0
    autocomplete_fields = ("item",)

@admin.register(models.Order, site=prime_admin_site)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "status", "payment_method", "created_at")
    list_filter = ("status", "payment_method")
    search_fields = ("full_name", "email", "phone")
    inlines = [OrderItemInline]

@admin.register(models.NewsletterSubscriber, site=prime_admin_site)
class NewsletterAdmin(admin.ModelAdmin):
    list_display = ("email", "created_at")
    search_fields = ("email",)

@admin.register(models.ContactMessage, site=prime_admin_site)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "event_type", "created_at")
    search_fields = ("full_name", "email", "message")

@admin.register(models.Feedback, site=prime_admin_site)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "rating", "feedback_type", "created_at")
    list_filter = ("rating", "feedback_type")
    search_fields = ("name", "email", "message")


@admin.register(models.UserProfile, site=prime_admin_site)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "full_name", "phone", "role", "email_verified")
    search_fields = ("user__username", "user__email", "full_name", "phone")
    list_filter = ("role", "email_verified")


@admin.register(models.EmailVerificationCode, site=prime_admin_site)
class EmailVerificationCodeAdmin(admin.ModelAdmin):
    list_display = ("user", "code", "created_at", "expires_at", "used_at")
    list_filter = ("used_at",)
    search_fields = ("user__username", "user__email", "code")


@admin.register(models.PasswordResetCode, site=prime_admin_site)
class PasswordResetCodeAdmin(admin.ModelAdmin):
    list_display = ("user", "code", "created_at", "expires_at", "used_at")
    list_filter = ("used_at",)
    search_fields = ("user__username", "user__email", "code")


@admin.register(models.MediaFile, site=prime_admin_site)
class MediaFileAdmin(admin.ModelAdmin):
    list_display = ("id", "file", "uploaded_by", "created_at")
    search_fields = ("file", "uploaded_by__username", "uploaded_by__email")
