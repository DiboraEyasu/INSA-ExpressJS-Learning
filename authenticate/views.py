
from django.shortcuts import redirect, render


def login(request):
    return redirect("/accounts/login/")


def signup(request):
    return redirect("/accounts/signup/")
