from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse

from .models import Transaction

def index(request):
    return render(request, 'tracker/index.html')


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(
                request,
                "tracker/login.html",
                {"message": "Invalid username and/or password."},
            )
    return render(request, "tracker/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        display_name = request.POST.get("display_name")
        password = request.POST.get("password")
        confirmation = request.POST.get("confirmation")

        if password != confirmation:
            return render(
                request, "tracker/register.html", {"message": "Passwords must match."}
            )

        try:
            user = User.objects.create_user(
                username=username, password=password, first_name=display_name
            )
            user.save()
        except IntegrityError:
            return render(
                request, "tracker/register.html", {"message": "Username already taken."}
            )

        login(request, user)
        return HttpResponseRedirect(reverse("index"))

    return render(request, "tracker/register.html")


@login_required
def add_view(request):
    if request.method == "POST":
        username = request.user
        title = request.POST.get("title")
        transaction_type = request.POST.get("type")
        category = request.POST.get("category")
        description = request.POST.get("description")
        amount = request.POST.get("amount")

        transaction = Transaction(
            user=username,
            title=title,
            transaction_type=transaction_type,
            category=category,
            amount=amount
        )

        if description:
            transaction.description = description

        transaction.save()
        return HttpResponseRedirect(reverse("index"))

    return render(request, "tracker/add.html")


@login_required
def profile(request):
    return render(request, "tracker/profile.html", {
            request.user: "user"
        })
