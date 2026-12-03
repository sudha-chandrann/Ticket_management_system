from django.db import IntegrityError
from django.shortcuts import render
from django.urls import reverse
from .models import Ticket
from .forms import TicketForm
from django.views.decorators.http import require_http_methods
from .decorators import login_required_json
from django.db.models import Q
from django.http import JsonResponse ,HttpResponse
from django.core.paginator import EmptyPage, Paginator
from typing import Any
import json

# Create your views here.

ALLOWED_ORDERING = {"created_at", "-created_at", "updated_at", "-updated_at" , "title" ,"-title"}

def get_ticket_queryset():
    return Ticket.objects.select_related("created_by", "assigned_to")


def ticket_to_dict(ticket):
    return {
        "id": ticket.id,
        "title": ticket.title,
        "description": ticket.description,
        "status": ticket.status,
        "priority": ticket.priority,
        "created_by": ticket.created_by.username,
        "assigned_to": ticket.assigned_to_id,
        "created_at": ticket.created_at,
        "updated_at": ticket.updated_at,
    }


def ticket_to_form_data(ticket):
    return {
        "title": ticket.title,
        "description": ticket.description,
        "status": ticket.status,
        "priority": ticket.priority,
        "assigned_to": ticket.assigned_to_id,
    }

def form_errors(form):
    return {field: list(errors) for field, errors in form.errors.items()}

def parse_json_body(request) -> tuple[dict[str, Any] | None, JsonResponse | None]:
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return None, JsonResponse({"error": "Invalid JSON"}, status=400)

    if not isinstance(data, dict):
        return None, JsonResponse(
            {"error": "JSON body must be an object"},
            status=400
        )

    return data, None


def apply_filters(queryset, params):
    status_value = params.get("status")
    priority = params.get("priority")
    assigned_to = params.get("assigned_to")
    search = params.get("search")

    if status_value:
        queryset = queryset.filter(status=status_value)

    if priority:
        queryset = queryset.filter(priority=priority)

    if assigned_to and assigned_to.isdigit():
        queryset = queryset.filter(assigned_to_id=int(assigned_to))

    if search:
        queryset = queryset.filter(
            Q(title__icontains=search)
            | Q(description__icontains=search)
            | Q(created_by__username__icontains=search)
        )

    return queryset


def can_modify(user, ticket, action):
    return ticket.created_by_id == user.id or user.has_perm(f"ticktes.{action}_ticket")

def tickets_list(request):

    params = request.GET
    ordering = params.get("ordering", "-created_at")
    if ordering not in ALLOWED_ORDERING:
        return JsonResponse(
            {"error": "ordering must be one of: " + ", ".join(sorted(ALLOWED_ORDERING))},
            status=400,
        )

    tickets = apply_filters(get_ticket_queryset(), params)


    try:
        page_size = int(params.get("page_size", 10))
        page_number = int(params.get("page", 1))

    except ValueError:
        return JsonResponse(
            {"error": "page and page_size must be integers"},
            status=400
        )

    page_size = max(1, min(page_size, 100))

    paginator = Paginator(tickets, page_size)

    try:
        page = paginator.page(page_number)

    except EmptyPage:
        return JsonResponse(
            {"error": "That page does not exist"},
            status=404
        )

    return JsonResponse({
        "count": paginator.count,
        "total_pages": paginator.num_pages,
        "page": page.number,
        "page_size": page_size,
        "next_page": page.next_page_number() if page.has_next() else None,
        "previous_page": page.previous_page_number() if page.has_previous() else None,
        "results": [
            ticket_to_dict(ticket)
            for ticket in page.object_list
        ],
    })

def create_ticket(request):
    data, error_response = parse_json_body(request)
    if error_response is not None:
        return error_response

    if data is None:
        return JsonResponse({"error": "Invalid request body"}, status=400)

    data.setdefault("status", Ticket.Status.OPEN.value)
    data.setdefault("priority", Ticket.Priority.MEDIUM.value)
    
    form = TicketForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form_errors(form)}, status=400)

    ticket = form.save(commit=False)
    ticket.created_by = request.user
    ticket.save()

    response = JsonResponse(ticket_to_dict(ticket), status=201)
    response["Location"] = reverse("tickets:ticket-detail", args=[ticket.id])
    return response




@require_http_methods(["GET", "POST"])
@login_required_json
def tickets(request):
    if request.method == "GET":
        return tickets_list(request)
    return create_ticket(request)
    
    
@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
@login_required_json
def ticket_detail(request, book_id):
    try:
        ticket = Ticket.objects.select_related("created_by", "assigned_to").get(pk=book_id)
    except Ticket.DoesNotExist:
        return JsonResponse({"error": "Ticket not found"}, status=404)
    
    if request.method == "GET":
        return JsonResponse(ticket_to_dict(ticket))
    
    action = "delete" if request.method == "DELETE" else "change"
    
    if not can_modify(request.user, ticket, action):
        return JsonResponse(
            {"error": "You do not have permission to modify this ticket"},
            status=403,
        )
        
    if request.method == "DELETE":
        ticket.delete()
        return HttpResponse(status=204)

    data, error_response = parse_json_body(request)
    if error_response is not None:
        return error_response

    if data is None:
        return JsonResponse({"error": "Invalid request body"}, status=400)

    if request.method == "PATCH":
        merged = ticket_to_form_data(ticket)
        merged.update(data)
        data = merged
    else:
        data.setdefault("status", ticket.status)
        data.setdefault("priority", ticket.priority)
        
    form = TicketForm(data, instance=ticket)
    if not form.is_valid():
        return JsonResponse({"errors": form_errors(form)}, status=400)

    ticket = form.save()
    return JsonResponse(ticket_to_dict(ticket))

