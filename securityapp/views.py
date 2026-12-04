import hashlib
import logging

from django.contrib.auth.hashers import check_password, make_password
from django.db import connection
from django.shortcuts import redirect, render

from .models import DemoUser, Note

logger = logging.getLogger(__name__)


# Flaw 1: Broken Access Control
# Flaw 2: Cryptographic Failures
# Flaw 3: Injection
# Flaw 4: Identification and Authentication Failures
# Flaw 5: Security Logging and Monitoring Failures


def weak_password_hash(password):
    # Kept for the Flaw 2 comparison and migration demonstration
    return hashlib.md5(password.strip().encode()).hexdigest()


def ensure_demo_users():
    # Flaw 4: these predictable accounts are created automatically
    if not DemoUser.objects.filter(username="alice").exists():
        DemoUser.objects.create(
            username="alice",
            password=make_password("password123"),
            email="alice@example.com",
            full_name="alice user",
            is_admin=True,
            secret="AWS secret key = demo-admin-0001")
    if not DemoUser.objects.filter(username="bob").exists():
        DemoUser.objects.create(
            username="bob",
            password=make_password("password123"),
            email="bob@example.com",
            full_name="bob user",
            secret="Customer list is internal only")

    # Fix for Flaw 4: create the administrator through a one-time setup,
    # and don't ship accounts with known passwords


def home_view(request):
    ensure_demo_users()
    return render(request, "securityapp/index.html", {"error": request.GET.get("error")})


def register_view(request):
    if request.method != "POST":
        return redirect("home")
    username = request.POST.get("username", "").strip()
    password = request.POST.get("password", "").strip()
    email = request.POST.get("email", "").strip()
    full_name = request.POST.get("full_name", "").strip()
    if not all((username, password, email, full_name)):
        return render(request, "securityapp/index.html", {"error": "All fields are required."})
    if DemoUser.objects.filter(username=username).exists():
        return render(request, "securityapp/index.html", {"error": "That username already exists."})

    # Flaw 4: password validation is skipped, so weak passwords are accepted
    # Fix:
    # from django.core.exceptions import ValidationError
    # from django.contrib.auth.password_validation import validate_password
    # try:
    #     validate_password(password)
    # except ValidationError as error:
    #     return render(request, "securityapp/index.html", {
    #         "error": " ".join(error.messages)})

    # Flaw 2 fixed: Django stores a salted, slow password hash.
    user = DemoUser.objects.create(
        username=username,
        password=make_password(password),
        email=email,
        full_name=full_name,
        secret="No OTP configured for this account")

    request.session["user_id"] = user.id
    return redirect("dashboard")


def login_view(request):
    if request.method != "POST":
        return redirect("home")
    ensure_demo_users()
    username = request.POST.get("username", "").strip()
    password = request.POST.get("password", "").strip()

    # Fix for Flaw 3: the ORM treats the username as data, not SQL
    user = DemoUser.objects.filter(username=username).first()

    if user and check_password(password, user.password):
        request.session["user_id"] = user.id
        return redirect("dashboard")

    # Flaw 5: this warning is not sent to a monitored log service or alert
    logger.warning("Failed login for %s", username)
    # Fix: send failed-login events to a protected log service and monitor them
    # logger.warning("Failed login for %s from %s", username, request.META.get("REMOTE_ADDR"))
    return render(request, "securityapp/index.html", {"error": "Invalid username or password."})


def logout_view(request):
    request.session.flush()
    return redirect("home")


def current_user(request):
    return DemoUser.objects.filter(id=request.session.get("user_id")).first()


def dashboard_view(request):
    user = current_user(request)
    if not user:
        return redirect("home")
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        body = request.POST.get("body", "").strip()
        if title and body:
            Note.objects.create(title=title, body=body, created_by=user)
    notes = Note.objects.select_related("created_by").order_by("-created_at")[:10]
    return render(request, "securityapp/dashboard.html", {"user": user, "notes": notes})


def profile_view(request, user_id):
    user = current_user(request)
    if not user:
        return redirect("home")
    record = DemoUser.objects.filter(id=user_id).first()
    if not record:
        return redirect("dashboard")

    # Flaw 1: any logged-in user can view another user's profile
    # Fix:
    # if record.id != user.id and not user.is_admin:
    #     return redirect("dashboard")

    return render(request, "securityapp/profile.html", {"record": record})


def admin_view(request):
    user = current_user(request)
    if not user:
        return redirect("home")

    # Flaw 1: there is no server-side role check
    # Fix:
    # if not user.is_admin:
    #     return redirect("dashboard")

    users = DemoUser.objects.all().order_by("id")
    return render(request, "securityapp/admin_panel.html", {"users": users, "current_user": user})


def search_view(request):
    query = request.GET.get("q", "").strip()
    notes = []
    if query:
        # Flaw 3: the search term is concatenated into SQL
        sql = (
            "SELECT n.id, n.title, n.body, u.username "
            "FROM securityapp_note n JOIN securityapp_demouser u ON u.id = n.created_by_id "
            "WHERE n.title LIKE '%%%s%%' OR n.body LIKE '%%%s%%'"
            % (query, query))
        with connection.cursor() as cursor:
            cursor.execute(sql)
            notes = [
                {"id": row[0], "title": row[1], "body": row[2], "author": row[3]}
                for row in cursor.fetchall()]

        # Fix for Flaw 3: use the ORM so the search term is treated as data
        # notes = Note.objects.filter(title__icontains=query) | Note.objects.filter(body__icontains=query)

    return render(request, "securityapp/search_results.html", {"query": query, "notes": notes})

