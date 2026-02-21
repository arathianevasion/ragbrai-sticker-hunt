from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_POST
from .models import Sticker, Vote, Trophy, UserTrophy
from .forms import RegisterForm, StickerUploadForm, UserProfileForm
from .services import post_sticker_to_social_media
from .trophy_service import check_and_award_trophies


def home(request):
    recent_stickers = Sticker.objects.select_related('uploader').prefetch_related('votes')[:12]
    top_stickers = sorted(recent_stickers, key=lambda s: s.vote_count(), reverse=True)[:3]
    total_stickers = Sticker.objects.count()
    total_participants = User.objects.filter(stickers__isnull=False).distinct().count()
    context = {
        'recent_stickers': recent_stickers,
        'top_stickers': top_stickers,
        'total_stickers': total_stickers,
        'total_participants': total_participants,
    }
    return render(request, 'hunt/home.html', context)


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to RAGBRAI Sticker Hunt, {user.first_name}!")
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'hunt/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'hunt/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def upload_sticker(request):
    if request.method == 'POST':
        form = StickerUploadForm(request.POST, request.FILES)
        if form.is_valid():
            sticker = form.save(commit=False)
            sticker.uploader = request.user
            sticker.save()

            # Award trophies
            new_trophies = check_and_award_trophies(request.user)
            for trophy in new_trophies:
                messages.success(request, f"🏆 Trophy unlocked: {trophy.emoji} {trophy.name} - {trophy.description}")

            # Post to social media
            results = post_sticker_to_social_media(sticker, request)
            if results['facebook']['success']:
                messages.info(request, "Posted to Facebook!")
            if results['instagram']['success']:
                messages.info(request, "Posted to Instagram!")

            messages.success(request, "Sticker uploaded successfully!")
            return redirect('sticker_detail', pk=sticker.pk)
    else:
        form = StickerUploadForm()
    return render(request, 'hunt/upload.html', {'form': form})


def gallery(request):
    location = request.GET.get('location', '')
    sort = request.GET.get('sort', 'recent')

    stickers = Sticker.objects.select_related('uploader').prefetch_related('votes')
    if location:
        stickers = stickers.filter(location=location)

    stickers = list(stickers)
    if sort == 'votes':
        stickers.sort(key=lambda s: s.vote_count(), reverse=True)

    location_choices = Sticker.LOCATION_CHOICES
    context = {
        'stickers': stickers,
        'location_choices': location_choices,
        'current_location': location,
        'current_sort': sort,
    }
    return render(request, 'hunt/gallery.html', context)


def sticker_detail(request, pk):
    sticker = get_object_or_404(Sticker, pk=pk)
    user_voted = False
    if request.user.is_authenticated:
        user_voted = sticker.has_voted(request.user)
    context = {
        'sticker': sticker,
        'user_voted': user_voted,
        'vote_count': sticker.vote_count(),
    }
    return render(request, 'hunt/sticker_detail.html', context)


@login_required
@require_POST
def vote(request, pk):
    sticker = get_object_or_404(Sticker, pk=pk)
    if sticker.uploader == request.user:
        return JsonResponse({'error': "You can't vote for your own sticker."}, status=400)

    if sticker.has_voted(request.user):
        Vote.objects.filter(sticker=sticker, user=request.user).delete()
        voted = False
    else:
        Vote.objects.create(sticker=sticker, user=request.user)
        voted = True
        check_and_award_trophies(request.user)
        check_and_award_trophies(sticker.uploader)

    return JsonResponse({'voted': voted, 'vote_count': sticker.vote_count()})


def leaderboard(request):
    users = User.objects.filter(stickers__isnull=False).distinct()
    leaderboard_data = []
    for user in users:
        total_votes = sum(s.vote_count() for s in user.stickers.all())
        leaderboard_data.append({
            'user': user,
            'sticker_count': user.stickers.count(),
            'total_votes': total_votes,
            'trophy_count': UserTrophy.objects.filter(user=user).count(),
        })
    leaderboard_data.sort(key=lambda x: x['total_votes'], reverse=True)
    return render(request, 'hunt/leaderboard.html', {'leaderboard': leaderboard_data})


def trophies(request):
    all_trophies = Trophy.objects.all()
    trophy_data = []
    for trophy in all_trophies:
        winners = UserTrophy.objects.filter(trophy=trophy).select_related('user').order_by('awarded_at')
        trophy_data.append({'trophy': trophy, 'winners': winners})
    return render(request, 'hunt/trophies.html', {'trophy_data': trophy_data})


@login_required
def profile(request):
    profile_obj = request.user.profile
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile_obj)
        if form.is_valid():
            # Update User fields
            request.user.first_name = form.cleaned_data.get('first_name', '')
            request.user.last_name = form.cleaned_data.get('last_name', '')
            request.user.email = form.cleaned_data.get('email', '')
            request.user.save()
            form.save()
            messages.success(request, "Profile updated!")
            return redirect('profile')
    else:
        form = UserProfileForm(instance=profile_obj)

    user_stickers = request.user.stickers.all()
    user_trophies = UserTrophy.objects.filter(user=request.user).select_related('trophy')
    context = {
        'form': form,
        'user_stickers': user_stickers,
        'user_trophies': user_trophies,
    }
    return render(request, 'hunt/profile.html', context)
