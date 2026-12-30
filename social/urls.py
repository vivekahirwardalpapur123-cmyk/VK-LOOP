from django.urls import path
from . import views

urlpatterns = [

    # Home
    path('', views.home, name='home'),

    # Post features
    path('like/<int:post_id>/', views.like_post, name='like_post'),
    path('comment/<int:post_id>/', views.add_comment, name='add_comment'),

    # Profile features
    path('profile/', views.profile, name='profile'),
    path('user/<int:user_id>/', views.user_profile, name='user_profile'),
    path('follow/<int:user_id>/', views.follow_user, name='follow_user'),

    # Story features
    path('story/add/', views.add_story, name='add_story'),

    # Reel features
    path('reel/add/', views.add_reel, name='add_reel'),
    path('reel/<int:reel_id>/like/', views.like_reel, name='like_reel'),
    path('reel/<int:reel_id>/comment/', views.add_reel_comment, name='add_reel_comment'),
    path('reel/<int:reel_id>/share/', views.share_reel, name='share_reel'),
    path('reel/<int:reel_id>/download/', views.download_reel, name='download_reel'),
    path('reel/<int:reel_id>/save/', views.save_reel, name='save_reel'),

    # Saved Reels
    path('saved-reels/', views.saved_reels, name='saved_reels'),

    # Settings and Privacy
    path('settings/', views.settings_view, name='settings'),

    # Authentication
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Professional Features Center
    path('features/', views.feature_center, name='feature_center'),

]