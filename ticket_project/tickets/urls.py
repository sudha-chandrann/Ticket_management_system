from django.urls import path

from . import views

app_name = "tickets"

urlpatterns = [
    path("api/tickets/", views.tickets, name="ticket-list"),
    path("api/tickets/<int:pk>/", views.ticket_detail, name="ticket-detail"),
]