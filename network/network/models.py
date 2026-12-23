from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    pass


class Post(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="author")
    date = models.DateTimeField(auto_now_add=True)
    content = models.CharField(max_length=140)

    def __str__(self):
        return f"Post {self.id} made by {self.user} on {self.date.strftime('%d %b %Y %H:%M:%S')}"


class Follow(models.Model):
    follower = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="user_who_is_following"
    )
    followed = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="user_who_is_followed"
    )

    class Meta:
        unique_together = ("follower", "followed")

    def __str__(self):
        return f"The user {self.follower} followed {self.followed}"


class Like(models.Model):
    liker = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="likes_given"
    )
    liked = models.ForeignKey(
        Post, on_delete=models.CASCADE, related_name="likes_received"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("liker", "liked")

    def __str__(self):
        return f"{self.liker.username} liked {self.liked.id}"
