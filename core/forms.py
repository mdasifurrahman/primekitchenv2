from django import forms
from .models import ContactMessage, Feedback, Order, NewsletterSubscriber

class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["full_name", "email", "phone", "event_type", "message"]

class FeedbackForm(forms.ModelForm):
    rating = forms.IntegerField(required=False, min_value=1, max_value=5)
    class Meta:
        model = Feedback
        fields = ["name", "email", "rating", "feedback_type", "message"]

class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["full_name", "email", "phone", "address", "payment_method"]

class NewsletterForm(forms.ModelForm):
    class Meta:
        model = NewsletterSubscriber
        fields = ["email"]
