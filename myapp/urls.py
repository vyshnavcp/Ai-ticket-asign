
from django.contrib import admin
from django.urls import path
from myapp import views
urlpatterns = [
    path("",views.login_view, name="login"),
    path( "logout/",  views.logout_view,  name="logout"),
    path( "dashboard/", views.dashboard,  name="dashboard"),
    path( "staff-tickets/", views.staff_tickets, name="staff_tickets"),
    path("inbox/",views.inbox,name="inbox" ),
    path( "email/<str:mail_id>/", views.email_detail, name="email_detail"),
    path("tickets/", views.ticket_list, name="ticket_list" ),
    path( "ticket/<int:ticket_id>/assign/", views.assign_ticket, name="assign_ticket"),
    path( "ticket/<int:ticket_id>/close/", views.close_ticket, name="close_ticket"),
    path( "staff/add/", views.add_staff, name="add_staff" ),
    path( "staff/list/", views.staff_list, name="staff_list"),
    path("staff/ticket/<int:ticket_id>/", views.staff_ticket_detail, name="staff_ticket_detail"),
    path("staff/ticket/<int:ticket_id>/close/", views.staff_close_ticket, name="staff_close_ticket"),

]
