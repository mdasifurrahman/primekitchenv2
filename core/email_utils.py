from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string


def _send_html_email(subject: str, to_email: str, template_html: str, template_txt: str, context: dict):
    text_body = render_to_string(template_txt, context)
    html_body = render_to_string(template_html, context)
    msg = EmailMultiAlternatives(subject, text_body, settings.DEFAULT_FROM_EMAIL, [to_email])
    msg.attach_alternative(html_body, "text/html")
    msg.send(fail_silently=False)


def send_verification_code_email(to_email: str, code: str, minutes_valid: int = 10):
    _send_html_email(
        subject="Your Prime Kitchen verification code",
        to_email=to_email,
        template_html="core/emails/verification_code.html",
        template_txt="core/emails/verification_code.txt",
        context={"code": code, "minutes_valid": minutes_valid},
    )


def send_password_reset_code_email(to_email: str, code: str, minutes_valid: int = 10):
    _send_html_email(
        subject="Prime Kitchen password reset code",
        to_email=to_email,
        template_html="core/emails/password_reset_code.html",
        template_txt="core/emails/password_reset_code.txt",
        context={"code": code, "minutes_valid": minutes_valid},
    )
