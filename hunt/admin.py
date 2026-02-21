from django.contrib import admin
from .models import UserProfile, Sticker, Vote, Trophy, UserTrophy


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'facebook_handle', 'instagram_handle']
    search_fields = ['user__username', 'facebook_handle', 'instagram_handle']


@admin.register(Sticker)
class StickerAdmin(admin.ModelAdmin):
    list_display = ['title', 'uploader', 'location', 'uploaded_at', 'posted_to_facebook', 'posted_to_instagram', 'vote_count']
    list_filter = ['location', 'posted_to_facebook', 'posted_to_instagram']
    search_fields = ['title', 'uploader__username', 'description']
    readonly_fields = ['uploaded_at', 'facebook_post_id', 'instagram_post_id']

    def vote_count(self, obj):
        return obj.vote_count()
    vote_count.short_description = 'Votes'


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ['user', 'sticker', 'voted_at']
    list_filter = ['voted_at']


@admin.register(Trophy)
class TrophyAdmin(admin.ModelAdmin):
    list_display = ['emoji', 'name', 'slug', 'description']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(UserTrophy)
class UserTrophyAdmin(admin.ModelAdmin):
    list_display = ['user', 'trophy', 'awarded_at']
    list_filter = ['trophy', 'awarded_at']
