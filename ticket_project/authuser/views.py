from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from tickets.views import parse_json_body

from tickets.decorators import login_required_json


def user_to_dict(user):
    return {"id": user.id, "username": user.username, "email": user.email}


@ensure_csrf_cookie
@require_GET
def csrf(request):
    return JsonResponse({"detail": "CSRF cookie set"})


@require_POST
def register(request):
    data, error_response = parse_json_body(request)
    if error_response is not None:
        return error_response

    if data is None:
        return JsonResponse({"error": "Invalid request body"}, status=400)
    
    
    username = data.get("username")
    email = data.get("email", "")
    password = data.get("password")
    errors = {}

    if not isinstance(username, str) or not username.strip():
        errors["username"] = ["This field is required."]
    elif len(username.strip()) > 150:
        errors["username"] = ["Ensure this field has no more than 150 characters."]
    elif User.objects.filter(username__iexact=username.strip()).exists():
        errors["username"] = ["A user with that username already exists."]

    if not isinstance(email, str):
        errors["email"] = ["Must be text."]

    if not isinstance(password, str) or not password:
        errors["password"] = ["This field is required."]
    else:
        try:
            validate_password(password)
        except ValidationError as exc:
            errors["password"] = list(exc.messages)

    if errors:
        return JsonResponse({"errors": errors}, status=400)

    try:
        assert username is not None
        user = User.objects.create_user(
            username=username.strip(), email=email, password=password
        )
    except IntegrityError:
        return JsonResponse({"errors": {"username": ["A user with that username already exists."]}}, status=400)
    return JsonResponse(user_to_dict(user), status=201)


@require_POST
def login_view(request):
    data, error_response = parse_json_body(request)
    if error_response is not None:
        return error_response

    if data is None:
        return JsonResponse({"error": "Invalid request body"}, status=400)

    username = data.get("username")
    password = data.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return JsonResponse({"error": "username and password are required"}, status=400)

    user = authenticate(request, username=username, password=password)
    if user is None:
        return JsonResponse({"error": "Invalid username or password"}, status=401)

    login(request, user)
    return JsonResponse(user_to_dict(user))


@require_POST
def logout_view(request):
    logout(request)
    return HttpResponse(status=204)


@require_GET
@login_required_json
def me(request):
    return JsonResponse(user_to_dict(request.user))