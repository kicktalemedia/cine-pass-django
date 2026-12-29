"""KHALTI PAYMENT DEMO INTEGRATION.
Sandbox-only example. It does not create or confirm movie bookings.
"""
import uuid
import requests
from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

DEMO_AMOUNT_PAISE = 1000  # NPR 10.00; Khalti API amounts are in paisa.

@require_GET
def khalti_demo_checkout_page(request):
    return render(request, "khalti_demo/checkout.html")

@require_POST
def khalti_demo_checkout(request):
    # KHALTI PAYMENT DEMO INTEGRATION: fixed NPR 10 sandbox transaction only.
    secret_key = getattr(settings, "KHALTI_SECRET_KEY", "")
    if not secret_key:
        return HttpResponse("Set KHALTI_SECRET_KEY in the environment to enable the demo.", status=503)
    order_id = f"CINE-DEMO-{uuid.uuid4().hex[:12].upper()}"
    payload = {
        "return_url": request.build_absolute_uri(reverse("khalti_demo_callback")),
        "website_url": f"{request.scheme}://{request.get_host()}",
        "amount": DEMO_AMOUNT_PAISE,
        "purchase_order_id": order_id,
        "purchase_order_name": "Cine Pass Khalti Payment Demo",
        "customer_info": {
            "name": request.user.get_full_name() or "Demo Customer",
            "email": request.user.email or "demo@example.com",
        },
    }
    try:
        response = requests.post(
            f"{settings.KHALTI_BASE_URL}/epayment/initiate/",
            json=payload,
            headers={"Authorization": f"Key {secret_key}", "Content-Type": "application/json"},
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError):
        return HttpResponse("Could not start Khalti sandbox payment. Check server logs and credentials.", status=502)
    if not data.get("payment_url") or not data.get("pidx"):
        return HttpResponse("Khalti did not return a valid payment session.", status=502)
    request.session[f"khalti_demo_{data['pidx']}"] = {
        "amount": DEMO_AMOUNT_PAISE,
        "order_id": order_id,
    }
    return redirect(data["payment_url"])

@require_GET
def khalti_demo_callback(request):
    # KHALTI PAYMENT DEMO INTEGRATION: verify server-to-server; never trust redirect alone.
    pidx = request.GET.get("pidx")
    if not pidx:
        return render(request, "khalti_demo/result.html", {
            "success": False, "message": "Missing Khalti payment reference."
        })
    session_key = f"khalti_demo_{pidx}"
    expected = request.session.get(session_key)
    if not expected:
        return render(request, "khalti_demo/result.html", {
            "success": False, "message": "Demo payment session not found or expired."
        })
    try:
        response = requests.post(
            f"{settings.KHALTI_BASE_URL}/epayment/lookup/",
            json={"pidx": pidx},
            headers={
                "Authorization": f"Key {settings.KHALTI_SECRET_KEY}",
                "Content-Type": "application/json",
            },
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError):
        return render(request, "khalti_demo/result.html", {
            "success": False, "message": "Could not verify payment with Khalti. Please retry."
        }, status=502)
    success = (
        data.get("status") == "Completed"
        and data.get("pidx") == pidx
        and data.get("total_amount") == expected["amount"]
    )
    if success:
        request.session.pop(session_key, None)
    return render(request, "khalti_demo/result.html", {
        "success": success,
        "message": (
            "Sandbox payment verified. This was a demo transaction; no movie booking was created."
            if success else "Payment was not completed or the returned amount/reference did not match."
        ),
        "order_id": expected["order_id"],
        "amount_rupees": expected["amount"] / 100,
        "transaction_status": data.get("status", "Unknown"),
        "pidx": pidx,
    })
