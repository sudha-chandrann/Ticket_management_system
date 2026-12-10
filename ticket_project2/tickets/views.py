from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import TicketForm
from .models import Ticket

User = get_user_model()

ORDERING_CHOICES = [
    ("-created_at", "Newest first"),
    ("created_at", "Oldest first"),
    ("-updated_at", "Recently updated"),
    ("updated_at", "Least recently updated"),
    ("title", "Title A to Z"),
    ("-title", "Title Z to A"),
]
ALLOWED_ORDERING = {value for value, _ in ORDERING_CHOICES}
DEFAULT_ORDERING = "-created_at"
DEFAULT_PAGE_SIZE = 10
MAX_PAGE_SIZE = 100
FILTER_KEYS = ("search", "status", "priority", "assigned_to")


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
    return ticket.created_by_id == user.id or user.has_perm(f"tickets.{action}_ticket")


# ---------- mixins ----------


class TicketQuerysetMixin:
    model = Ticket
    queryset = Ticket.objects.select_related("created_by", "assigned_to")


class TicketOwnerMixin:
    """Only the creator (or a user with the model permission) may continue."""

    permission_action = "change"  # or "delete"

    def get_object(self, queryset=None):
        ticket = super().get_object(queryset) # type: ignore
        if not can_modify(self.request.user, ticket, self.permission_action): # type: ignore
            raise PermissionDenied("You do not have permission to modify this ticket.")
        return ticket


class TicketSaveMixin(SuccessMessageMixin):
    """Create/update: flash a message, then show the saved ticket."""

    def get_success_url(self):
        return reverse("tickets:ticket-detail", args=[self.object.pk]) # type: ignore


# ---------- views ----------


class TicketListView(LoginRequiredMixin, TicketQuerysetMixin, ListView):
    context_object_name = "tickets"
    paginate_by = DEFAULT_PAGE_SIZE

    def get_queryset(self):
        return apply_filters(super().get_queryset(), self.request.GET)

    def get_ordering(self):
        ordering = self.request.GET.get("ordering", DEFAULT_ORDERING)
        return ordering if ordering in ALLOWED_ORDERING else DEFAULT_ORDERING

    def get_paginate_by(self, queryset):
        try:
            size = int(self.request.GET.get("page_size", self.paginate_by))
        except ValueError:
            size = self.paginate_by
        return max(1, min(size, MAX_PAGE_SIZE))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        params = self.request.GET
        query = params.copy()
        query.pop("page", None)
        context.update(
            filters={key: params.get(key, "") for key in FILTER_KEYS},
            has_filters=any(params.get(key) for key in FILTER_KEYS),
            querystring=query.urlencode(),
            ordering=self.get_ordering(),
            ordering_choices=ORDERING_CHOICES,
            status_choices=Ticket.Status.choices,
            priority_choices=Ticket.Priority.choices,
            assignees=User.objects.order_by("username"),
        )
        return context


class TicketDetailView(LoginRequiredMixin, TicketQuerysetMixin, DetailView):
    context_object_name = "ticket"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user, ticket = self.request.user, self.object # type: ignore
        context["can_edit"] = can_modify(user, ticket, "change")
        context["can_delete"] = can_modify(user, ticket, "delete")
        return context


class TicketCreateView(
    LoginRequiredMixin, TicketQuerysetMixin, TicketSaveMixin, CreateView
):
    form_class = TicketForm
    success_message = "Ticket created."

    def form_valid(self, form):
        form.instance.created_by = self.request.user # type: ignore
        return super().form_valid(form)


class TicketUpdateView(
    LoginRequiredMixin,
    TicketOwnerMixin,
    TicketQuerysetMixin,
    TicketSaveMixin,
    UpdateView,
):
    form_class = TicketForm
    permission_action = "change"
    success_message = "Ticket updated."


class TicketDeleteView(
    LoginRequiredMixin,
    TicketOwnerMixin,
    TicketQuerysetMixin,
    SuccessMessageMixin,
    DeleteView,
):
    permission_action = "delete"
    success_url = reverse_lazy("tickets:ticket-list")
    success_message = "Ticket deleted."
