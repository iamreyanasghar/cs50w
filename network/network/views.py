from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.contrib import messages
from django.urls import reverse
from django.contrib.auth.models import User
import json

from .models import User, Post, Follow, Like

from django.views.decorators.csrf import ensure_csrf_cookie


@ensure_csrf_cookie
def index(request):
    posts = Post.objects.all().order_by("-id")

    if request.user.is_authenticated:
        liked_post_ids = set(
            Like.objects.filter(liker=request.user).values_list("liked_id", flat=True)
        )
    else:
        liked_post_ids = set()

    paginator = Paginator(posts, 10)
    pg_no = request.GET.get("page")
    pg_obj = paginator.get_page(pg_no)

    return render(
        request,
        "network/index.html",
        {"posts": posts, "liked_post_ids": liked_post_ids, "pg_obj": pg_obj},
    )


def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(
                request,
                "network/login.html",
                {"message": "Invalid username and/or password."},
            )
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(
                request, "network/register.html", {"message": "Passwords must match."}
            )

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(
                request, "network/register.html", {"message": "Username already taken."}
            )
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")


@login_required
def new_post(request):
    if request.method == "POST":

        # collect data
        post = request.POST["new_post"]
        user = request.user

        # verify if user enter all required data
        if post:
            post = Post(content=post, user=user)

            post.save()
            messages.success(request, "Post posted successfully!")
            return redirect("index")

        else:
            messages.error(
                request, "Missing Required Fields! Please fill in all required fields."
            )

    return render(request, "network/new_post.html")


@login_required
def edit_post(request, id):
    post = get_object_or_404(Post, id=id)

    # Block unauthorized users from opening or submitting via URL
    if post.user != request.user:
        messages.error(request, "You are not authorized to edit this post.")
        return HttpResponseRedirect(reverse("index"))

    if request.method == "POST":
        new = request.POST.get("new_post", "").strip()

        if new:
            post.content = new
            post.save()
            messages.success(request, "Post edited successfully!")
            return HttpResponseRedirect(reverse("index"))
        else:
            messages.error(request, "Post content cannot be empty.")

    return render(request, "network/edit_post.html", {"post": post})


def profile(request, id):
    user = User.objects.get(id=id)
    posts = Post.objects.filter(user=user).order_by("id").reverse()

    following = Follow.objects.filter(follower=user)
    followers = Follow.objects.filter(followed=user)

    # let user is not following
    current_user = Follow.objects.filter(followed=user)
    if current_user:
        is_following = True

    else:
        is_following = False

    paginator = Paginator(posts, 10)
    pg_no = request.GET.get("page")
    pg_obj = paginator.get_page(pg_no)

    return render(
        request,
        "network/profile.html",
        {
            "posts": posts,
            "following": following,
            "followers": followers,
            "user_profile": user,
            "isFollowing": is_following,
            "current": current_user,
            "pg_obj": pg_obj,
        },
    )


def follow(request, id):
    user_to_follow = get_object_or_404(User, id=id)
    current_user = request.user

    print(
        f"id: {id}, current_user: {current_user.id}, user_to_follow: {user_to_follow.id}"
    )

    follow_relation = Follow(follower=current_user, followed=user_to_follow)

    follow_relation.save()

    return redirect("profile", id=id)


def unfollow(request, id):
    user_to_unfollow = get_object_or_404(User, id=id)
    current_user = request.user

    Follow.objects.filter(
        follower__id=current_user.id, followed__id=user_to_unfollow.id
    ).delete()

    return redirect("profile", id=id)


@login_required
def following(request, id):
    user = User.objects.get(id=id)
    following = Follow.objects.filter(follower=user)

    ids = list(following.values_list("followed", flat=True))

    # negative sign does the work of arranging in descending order instead of default ascending
    posts = Post.objects.filter(user__in=ids).order_by("-id")

    paginator = Paginator(posts, 10)
    pg_no = request.GET.get("page")
    pg_obj = paginator.get_page(pg_no)

    return render(request, "network/following.html", {"posts": posts, "pg_obj": pg_obj})


@login_required
def like(request, id):
    if request.method == "POST":
        post = get_object_or_404(Post, id=id)
        Like.objects.get_or_create(liker=request.user, liked=post)
        return JsonResponse(
            {
                "message": "Post liked successfully!",
                "likes_count": post.likes_received.count(),
            },
            status=200,
        )
    return JsonResponse({"error": "POST request required."}, status=400)


@login_required
def unlike(request, id):
    if request.method == "POST":
        post = get_object_or_404(Post, id=id)
        Like.objects.filter(liker=request.user, liked=post).delete()
        return JsonResponse(
            {
                "message": "Post unliked successfully!",
                "likes_count": post.likes_received.count(),
            },
            status=200,
        )
    return JsonResponse({"error": "POST request required."}, status=400)
