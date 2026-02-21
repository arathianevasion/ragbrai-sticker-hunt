from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('upload/', views.upload_sticker, name='upload_sticker'),
    path('gallery/', views.gallery, name='gallery'),
    path('sticker/<int:pk>/', views.sticker_detail, name='sticker_detail'),
    path('sticker/<int:pk>/vote/', views.vote, name='vote'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    path('trophies/', views.trophies, name='trophies'),
    path('profile/', views.profile, name='profile'),
]
