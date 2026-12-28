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

    # ==========================================
# VK LOOP - NEW FEATURES DATABASE MODELS
# ==========================================

# 1. Reel Comment Replies
class CommentReply(models.Model):
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        related_name="replies"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Reply by {self.user.username}"


# 2. Chat Conversations
class Conversation(models.Model):
    participants = models.ManyToManyField(
        User,
        related_name="conversations"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Conversation {self.id}"


# 3. Chat Messages
class Message(models.Model):
    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages"
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    content = models.TextField(blank=True)
    attachment = models.FileField(
        upload_to="chat_attachments/",
        blank=True,
        null=True
    )
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message by {self.sender.username}"


# 4. Notifications
class Notification(models.Model):
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="notifications"
    )
    sender = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    message = models.CharField(max_length=255)
    notification_type = models.CharField(
        max_length=50,
        default="general"
    )
    link = models.CharField(max_length=500, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message


# 5. Interest Communities
class Community(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="communities/",
        blank=True,
        null=True
    )
    creator = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="created_communities"
    )
    members = models.ManyToManyField(
        User,
        through="CommunityMembership",
        related_name="communities"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class CommunityMembership(models.Model):
    community = models.ForeignKey(
        Community,
        on_delete=models.CASCADE
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("community", "user")

    def __str__(self):
        return f"{self.user.username} - {self.community.name}"


# 6. Community Posts
class CommunityPost(models.Model):
    community = models.ForeignKey(
        Community,
        on_delete=models.CASCADE,
        related_name="community_posts"
    )
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.community.name


# 7. Daily Challenges
class DailyChallenge(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class ChallengeParticipation(models.Model):
    challenge = models.ForeignKey(
        DailyChallenge,
        on_delete=models.CASCADE,
        related_name="participants"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    completed = models.BooleanField(default=False)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("challenge", "user")

    def __str__(self):
        return f"{self.user.username} - {self.challenge.title}"


# 8. Reel Collaboration
class ReelCollaboration(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
    ]

    reel = models.ForeignKey(
        Reel,
        on_delete=models.CASCADE,
        related_name="collaborations"
    )
    invited_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Collaboration for Reel {self.reel.id}"


# 9. Voice Posts
class VoicePost(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    audio = models.FileField(upload_to="voice_posts/")
    caption = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Voice Post by {self.user.username}"


# 10. Music Library
class MusicTrack(models.Model):
    title = models.CharField(max_length=200)
    artist = models.CharField(max_length=150, blank=True)
    audio = models.FileField(
        upload_to="music/",
        blank=True,
        null=True
    )
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# 11. Content Creation Drafts
class ContentDraft(models.Model):
    CONTENT_TYPES = [
        ("post", "Post"),
        ("reel", "Reel"),
        ("story", "Story"),
        ("voice", "Voice"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    content_type = models.CharField(
        max_length=20,
        choices=CONTENT_TYPES
    )
    caption = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.content_type} draft - {self.user.username}"


# 12. Creator Profile / Dashboard
class CreatorProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="creator_profile"
    )
    creator_name = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    is_creator = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


# 13. Memory Box
class MemoryBoxItem(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="memory_items"
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="memory_box/",
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# 14. Privacy and Settings
class PrivacySettings(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="privacy_settings"
    )
    private_account = models.BooleanField(default=False)
    show_activity_status = models.BooleanField(default=True)
    allow_messages = models.BooleanField(default=True)
    allow_comments = models.BooleanField(default=True)
    allow_tags = models.BooleanField(default=True)
    allow_mentions = models.BooleanField(default=True)
    show_followers = models.BooleanField(default=True)
    show_following = models.BooleanField(default=True)
    allow_reel_downloads = models.BooleanField(default=True)
    allow_sharing = models.BooleanField(default=True)
    discoverable_by_phone = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=True)
    email_notifications = models.BooleanField(default=True)
    low_data_mode = models.BooleanField(default=False)
    language = models.CharField(max_length=30, default="English")
    theme = models.CharField(max_length=20, default="light")

    def __str__(self):
        return f"Settings - {self.user.username}"


# 15. User Interests
class UserInterest(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="interests"
    )
    interest = models.CharField(max_length=100)

    class Meta:
        unique_together = ("user", "interest")

    def __str__(self):
        return self.interest


# 16. Mood Preferences
class MoodPreference(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="mood_preference"
    )
    preferred_mood = models.CharField(
        max_length=50,
        default="happy"
    )
    mood_based_feed = models.BooleanField(default=True)

    def __str__(self):
        return self.user.username


# 17. Translation Support
class TranslationCache(models.Model):
    source_text = models.TextField()
    translated_text = models.TextField()
    source_language = models.CharField(max_length=30)
    target_language = models.CharField(max_length=30)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.source_language} to {self.target_language}"


# 18. Mobile OTP Verification
class MobileOTP(models.Model):
    phone_number = models.CharField(max_length=20)
    username = models.CharField(max_length=150, blank=True)
    password_hash = models.CharField(max_length=255, blank=True)
    otp_hash = models.CharField(max_length=255)
    expires_at = models.DateTimeField()
    attempts = models.PositiveIntegerField(default=0)
    resend_count = models.PositiveIntegerField(default=0)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return timezone.now() >= self.expires_at

    def __str__(self):
        return self.phone_number


# 19. User Blocking
class BlockedUser(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="blocked_users"
    )
    blocked_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="blocked_by_users"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "blocked_user")

    def __str__(self):
        return f"{self.user.username} blocked {self.blocked_user.username}"