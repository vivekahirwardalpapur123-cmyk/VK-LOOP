import os
import secrets

from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import F
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password, check_password
from django.utils import timezone
from django.http import FileResponse, Http404

from .models import (
    Post,
    Comment,
    Profile,
    Story,
    Reel,
    ReelComment,
    PrivacySettings,
    CommentReply,
    Conversation,
    Message,
    Notification,
    Community,
    CommunityMembership,
    CommunityPost,
    DailyChallenge,
    ChallengeParticipation,
    ReelCollaboration,
    VoicePost,
    MusicTrack,
    ContentDraft,
    CreatorProfile,
    MemoryBoxItem,
    UserInterest,
    MoodPreference,
    TranslationCache,
    MobileOTP,
    BlockedUser,
)


# ==========================================
# HOME PAGE
# ==========================================

def home(request):

    if request.method == "POST":

        if not request.user.is_authenticated:
            return redirect("login")

        content = request.POST.get("content", "").strip()

        if content:
            Post.objects.create(
                user=request.user,
                content=content
            )

        return redirect("home")

    posts = Post.objects.all().order_by("-created_at")

    stories = Story.objects.filter(
        expires_at__gt=timezone.now()
    ).order_by("-created_at")

    reels = Reel.objects.all().order_by("-created_at")

    profiles = []

    if request.user.is_authenticated:

        Profile.objects.get_or_create(user=request.user)

        for other_user in User.objects.exclude(
            id=request.user.id
        ):

            other_profile, created = Profile.objects.get_or_create(
                user=other_user
            )

            profiles.append({
                "user": other_user,
                "profile": other_profile,
                "is_following": other_profile.followers.filter(
                    id=request.user.id
                ).exists(),
                "follower_count": other_profile.followers.count(),
                "following_count": other_user.following.count(),
            })

    reel_items = []

    for reel in reels:

        reel_profile, created = Profile.objects.get_or_create(
            user=reel.user
        )

        is_following = False
        is_liked = False
        is_saved = False

        if request.user.is_authenticated:

            is_following = reel_profile.followers.filter(
                id=request.user.id
            ).exists()

            is_liked = reel.liked_by.filter(
                id=request.user.id
            ).exists()

            is_saved = reel.saved_by.filter(
                id=request.user.id
            ).exists()

        reel_items.append({
            "reel": reel,
            "profile": reel_profile,
            "is_following": is_following,
            "is_liked": is_liked,
            "is_saved": is_saved,
            "follower_count": reel_profile.followers.count(),
        })

    mood_sections = []

    for mood_value, mood_label in Reel.MOOD_CHOICES:

        mood_reels = [
            item for item in reel_items
            if item["reel"].mood == mood_value
        ]

        mood_sections.append({
            "value": mood_value,
            "label": mood_label,
            "reels": mood_reels,
        })

    return render(request, "social/home.html", {
        "posts": posts,
        "profiles": profiles,
        "stories": stories,
        "reels": reels,
        "reel_items": reel_items,
        "mood_sections": mood_sections,
        "mood_choices": Reel.MOOD_CHOICES,
    })


# ==========================================
# STORY FEATURES
# ==========================================

@login_required
def add_story(request):

    if request.method == "POST":

        image = request.FILES.get("image")
        text = request.POST.get("text", "").strip()

        if image or text:

            Story.objects.create(
                user=request.user,
                image=image,
                text=text
            )

    return redirect("home")


# ==========================================
# POST LIKE
# ==========================================

@login_required
def like_post(request, post_id):

    if request.method == "POST":

        post = get_object_or_404(Post, id=post_id)

        if post.liked_by.filter(id=request.user.id).exists():

            post.liked_by.remove(request.user)

            Post.objects.filter(id=post.id).update(
                likes=F("likes") - 1
            )

        else:

            post.liked_by.add(request.user)

            Post.objects.filter(id=post.id).update(
                likes=F("likes") + 1
            )

    return redirect("home")


# ==========================================
# POST COMMENT
# ==========================================

@login_required
def add_comment(request, post_id):

    if request.method == "POST":

        content = request.POST.get("comment", "").strip()

        if content:

            post = get_object_or_404(Post, id=post_id)

            Comment.objects.create(
                post=post,
                content=content
            )

    return redirect("home")


# ==========================================
# MY PROFILE
# ==========================================

@login_required
def profile(request):

    user_profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":

        user_profile.bio = request.POST.get(
            "bio", ""
        ).strip()

        if request.FILES.get("profile_image"):

            user_profile.profile_image = request.FILES[
                "profile_image"
            ]

        user_profile.save()

        return redirect("profile")

    posts = Post.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(request, "social/profile.html", {
        "profile": user_profile,
        "posts": posts,
        "follower_count": user_profile.followers.count(),
        "following_count": request.user.following.count(),
    })


# ==========================================
# OTHER USER PROFILE
# ==========================================

@login_required
def user_profile(request, user_id):

    target_user = get_object_or_404(User, id=user_id)

    if target_user == request.user:
        return redirect("profile")

    target_profile, created = Profile.objects.get_or_create(
        user=target_user
    )

    is_following = target_profile.followers.filter(
        id=request.user.id
    ).exists()

    posts = Post.objects.filter(
        user=target_user
    ).order_by("-created_at")

    return render(request, "social/user_profile.html", {
        "profile": target_profile,
        "target_user": target_user,
        "posts": posts,
        "is_following": is_following,
        "follower_count": target_profile.followers.count(),
        "following_count": target_user.following.count(),
    })


# ==========================================
# FOLLOW / UNFOLLOW
# ==========================================

@login_required
def follow_user(request, user_id):

    if request.method == "POST":

        target_user = get_object_or_404(User, id=user_id)

        if target_user != request.user:

            target_profile, created = Profile.objects.get_or_create(
                user=target_user
            )

            if target_profile.followers.filter(
                id=request.user.id
            ).exists():

                target_profile.followers.remove(request.user)

            else:

                target_profile.followers.add(request.user)

    return redirect("home")


# ==========================================
# USER REGISTRATION
# ==========================================

def register(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        if username and password:

            if User.objects.filter(username=username).exists():

                messages.error(
                    request,
                    "Username already exists"
                )

            else:

                user = User.objects.create_user(
                    username=username,
                    password=password
                )

                Profile.objects.get_or_create(user=user)

                login(request, user)

                return redirect("home")

    return render(request, "social/register.html")


# ==========================================
# USER LOGIN
# ==========================================

def user_login(request):

    if request.method == "POST":

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            login(request, form.get_user())

            return redirect("home")

    else:

        form = AuthenticationForm()

    return render(request, "social/login.html", {
        "form": form
    })


# ==========================================
# USER LOGOUT
# ==========================================

def user_logout(request):

    logout(request)

    return redirect("home")


# ==========================================
# REEL UPLOAD
# ==========================================

@login_required
def add_reel(request):

    if request.method == "POST":

        video = request.FILES.get("video")

        caption = request.POST.get(
            "caption", ""
        ).strip()

        mood = request.POST.get(
            "mood", "trending"
        )

        valid_moods = dict(Reel.MOOD_CHOICES)

        if mood not in valid_moods:

            messages.error(
                request,
                "Invalid Reel Mood."
            )

            return redirect("home")

        if video:

            Reel.objects.create(
                user=request.user,
                video=video,
                caption=caption,
                mood=mood
            )

            messages.success(
                request,
                "Reel uploaded successfully!"
            )

    return redirect("home")


# ==========================================
# REEL LIKE / UNLIKE
# ==========================================

@login_required
def like_reel(request, reel_id):

    if request.method == "POST":

        reel = get_object_or_404(Reel, id=reel_id)

        if reel.liked_by.filter(
            id=request.user.id
        ).exists():

            reel.liked_by.remove(request.user)

            Reel.objects.filter(id=reel.id).update(
                likes=F("likes") - 1
            )

        else:

            reel.liked_by.add(request.user)

            Reel.objects.filter(id=reel.id).update(
                likes=F("likes") + 1
            )

    return redirect("home")


# ==========================================
# REEL COMMENT
# ==========================================

@login_required
def add_reel_comment(request, reel_id):

    if request.method == "POST":

        reel = get_object_or_404(Reel, id=reel_id)

        content = request.POST.get(
            "comment", ""
        ).strip()

        if content:

            ReelComment.objects.create(
                reel=reel,
                user=request.user,
                content=content
            )

    return redirect("home")


# ==========================================
# REEL SHARE
# ==========================================

@login_required
def share_reel(request, reel_id):

    if request.method == "POST":

        reel = get_object_or_404(Reel, id=reel_id)

        Reel.objects.filter(id=reel.id).update(
            shares=F("shares") + 1
        )

        share_url = request.build_absolute_uri(
            reel.video.url
        )

        messages.success(
            request,
            "Reel share link: " + share_url
        )

    return redirect("home")


# ==========================================
# REEL DOWNLOAD
# ==========================================

@login_required
def download_reel(request, reel_id):

    reel = get_object_or_404(Reel, id=reel_id)

    try:

        video_file = reel.video.open("rb")

    except (ValueError, OSError):

        raise Http404("Reel video not found")

    filename = os.path.basename(reel.video.name)

    return FileResponse(
        video_file,
        as_attachment=True,
        filename=filename
    )


# ==========================================
# REEL SAVE / UNSAVE
# ==========================================

@login_required
def save_reel(request, reel_id):

    if request.method == "POST":

        reel = get_object_or_404(Reel, id=reel_id)

        if reel.saved_by.filter(
            id=request.user.id
        ).exists():

            reel.saved_by.remove(request.user)

            messages.info(
                request,
                "Reel removed from saved list."
            )

        else:

            reel.saved_by.add(request.user)

            messages.success(
                request,
                "Reel saved successfully."
            )

    return redirect("home")


# ==========================================
# SAVED REELS PAGE
# ==========================================

@login_required
def saved_reels(request):

    reels = Reel.objects.filter(
        saved_by=request.user
    ).order_by("-created_at")

    return render(request, "social/saved_reels.html", {
        "reels": reels,
    })


# ==========================================
# VK LOOP SETTINGS AND PRIVACY
# ==========================================

@login_required
def settings_view(request):

    user_settings, created = PrivacySettings.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":

        checkbox_fields = [
            "private_account",
            "show_activity_status",
            "allow_messages",
            "allow_comments",
            "allow_tags",
            "allow_mentions",
            "show_followers",
            "show_following",
            "allow_reel_downloads",
            "allow_sharing",
            "discoverable_by_phone",
            "push_notifications",
            "email_notifications",
            "low_data_mode",
        ]

        for field in checkbox_fields:

            setattr(
                user_settings,
                field,
                field in request.POST
            )

        language = request.POST.get(
            "language", "English"
        )

        theme = request.POST.get(
            "theme", "light"
        )

        if language in ["English", "Hindi"]:

            user_settings.language = language

        if theme in ["light", "dark", "system"]:

            user_settings.theme = theme

        user_settings.save()

        messages.success(
            request,
            "Your VK LOOP settings have been saved successfully!"
        )

        return redirect("settings")

    return render(
        request,
        "social/settings.html",
        {
            "settings": user_settings,
        }
    )


# ==========================================
# VK LOOP PROFESSIONAL FEATURES CENTER
# ==========================================

@login_required
def feature_center(request):

    features = [
        ("comment-replies", "💬", "Comment Replies"),
        ("chat", "✉️", "Chat & Messages"),
        ("notifications", "🔔", "Notifications"),
        ("communities", "👥", "Communities"),
        ("community-posts", "📝", "Community Posts"),
        ("challenges", "🏆", "Daily Challenges"),
        ("collaborations", "🎬", "Reel Collaborations"),
        ("voice-posts", "🎙️", "Voice Posts"),
        ("music", "🎵", "Music Library"),
        ("drafts", "📁", "Content Drafts"),
        ("creator", "🌟", "Creator Dashboard"),
        ("memory", "💝", "Memory Box"),
        ("privacy", "🔒", "Privacy Center"),
        ("interests", "❤️", "User Interests"),
        ("mood", "🎭", "Mood Preferences"),
        ("translation", "🌐", "Translation"),
        ("otp", "📱", "Mobile Verification"),
        ("blocking", "🚫", "Blocked Users"),
        ("community-members", "🤝", "Community Membership"),
        ("comment-management", "🗨️", "Comment Management"),
    ]

    selected = request.GET.get("feature", "")

    selected_feature = next(
        (
            item for item in features
            if item[0] == selected
        ),
        None
    )

    return render(
        request,
        "social/feature_center.html",
        {
            "features": features,
            "selected_feature": selected_feature,
        }
    )