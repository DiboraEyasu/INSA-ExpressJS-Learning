
from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login, name="userlogin"),
    path("signup/", views.signup, name="usersignup"),
]
