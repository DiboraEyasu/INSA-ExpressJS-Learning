
from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("houses/", views.product_list_view, name="houselist"),
    path("houses/<int:pk>/", views.house_detail, name="house_detail"),
    path("houses/<int:pk>/book/", views.book_house, name="book_house"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/submit-house/", views.submit_house, name="submit_house"),
    path("notifications/", views.notifications, name="notifications"),
    path("roommates/", views.roommate_hub, name="roommate_hub"),
    path("roommates/new/", views.create_roommate_post, name="create_roommate_post"),
    path("roommates/<int:pk>/connect/", views.connect_roommate, name="connect_roommate"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("admin-dashboard/houses/", views.admin_houses, name="admin_houses"),
    path("admin-dashboard/houses/<int:pk>/<str:action>/", views.admin_house_action, name="admin_house_action"),
    path("admin-dashboard/bookings/", views.admin_bookings, name="admin_bookings"),
]
