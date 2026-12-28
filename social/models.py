from django.db import models
from django.contrib.auth.models import User
from datetime import timedelta
from django.utils import timezone


class Post(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    likes = models.PositiveIntegerField(default=0)
    liked_by = models.ManyToManyField(
        User,
        related_name="liked_posts",
        blank=True
    )

    def __str__(self):
        return self.content


class Comment(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="comments"
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.content


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )
    bio = models.TextField(blank=True)
    profile_image = models.ImageField(
        upload_to="profile_photos/",
        blank=True,
        null=True
    )
    followers = models.ManyToManyField(
        User,
        related_name="following",
        blank=True
    )

    def __str__(self):
        return self.user.username


def story_expiry():
    return timezone.now() + timedelta(hours=24)


class Story(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    image = models.ImageField(
        upload_to="stories/",
        blank=True,
        null=True
    )
    text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(
        default=story_expiry
    )

    def __str__(self):
        return self.user.username + " Story"


class Reel(models.Model):

    MOOD_CHOICES = [
        ("sad", "😢 Sad"),
        ("attitude", "😎 Attitude"),
        ("music", "🎵 Music"),
        ("happy", "😊 Happy"),
        ("funny", "😂 Funny"),
        ("love", "❤️ Love"),
        ("trending", "🔥 Trending"),
        ("dance", "💃 Dance"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    video = models.FileField(
        upload_to="reels/"
    )

    caption = models.TextField(blank=True)

    mood = models.CharField(
        max_length=20,
        choices=MOOD_CHOICES,
        default="trending"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    # Like
    likes = models.PositiveIntegerField(default=0)

    liked_by = models.ManyToManyField(
        User,
        related_name="liked_reels",
        blank=True
    )

    # Share
    shares = models.PositiveIntegerField(default=0)

    # Save
    saved_by = models.ManyToManyField(
        User,
        related_name="saved_reels",
        blank=True
    )

    def __str__(self):
        return self.user.username + " Reel"


class ReelComment(models.Model):
    reel = models.ForeignKey(
        Reel,
        on_delete=models.CASCADE,
        related_name="reel_comments"
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    content = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username + " - Reel Comment"