"""Views for CMS pages, the contact form and newsletter signup."""

from __future__ import annotations

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ContactForm, NewsletterForm
from .models import Page


def page_detail(request, slug):
    page = get_object_or_404(Page, slug=slug, is_published=True)
    return render(request, "pages/page.html", {"page": page})


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            contact_message = form.save()
            send_mail(
                subject=f"[{settings.SITE_NAME} contact] {contact_message.subject}",
                message=(
                    f"From: {contact_message.name} <{contact_message.email}>\n\n"
                    f"{contact_message.message}"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.ORDER_NOTIFICATION_EMAIL],
                fail_silently=True,
            )
            messages.success(
                request, "Thanks for reaching out! We'll reply as soon as we can."
            )
            return redirect("pages:contact")
        messages.error(request, "Please correct the errors below.")
    else:
        form = ContactForm()
    return render(request, "pages/contact.html", {"form": form})


@require_POST
def newsletter_signup(request):
    form = NewsletterForm(request.POST)
    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest"
    if form.is_valid():
        email = form.cleaned_data["email"]
        from .models import NewsletterSubscriber

        _, created = NewsletterSubscriber.objects.get_or_create(email=email)
        message = (
            "You're subscribed! Watch your inbox for new arrivals."
            if created
            else "You're already on our list \u2014 thank you!"
        )
        if is_ajax:
            return JsonResponse({"ok": True, "message": message})
        messages.success(request, message)
    else:
        message = "Please enter a valid email address."
        if is_ajax:
            return JsonResponse({"ok": False, "message": message}, status=400)
        messages.error(request, message)
    return redirect(request.META.get("HTTP_REFERER", "core:home"))
