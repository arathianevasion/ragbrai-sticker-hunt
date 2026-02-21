"""
Trophy/achievement awarding service for RAGBRAI Sticker Hunt.
Call check_and_award_trophies(user) after any action that might trigger a trophy.
"""
from django.utils.text import slugify
from .models import Trophy, UserTrophy


TROPHY_DEFINITIONS = [
    {
        'slug': 'first-find',
        'name': 'First Find',
        'emoji': '🏆',
        'description': 'Upload your very first sticker!',
        'check': lambda user: user.stickers.count() >= 1,
    },
    {
        'slug': 'sticker-collector',
        'name': 'Sticker Collector',
        'emoji': '🎯',
        'description': 'Upload 10 stickers.',
        'check': lambda user: user.stickers.count() >= 10,
    },
    {
        'slug': 'sticker-legend',
        'name': 'Sticker Legend',
        'emoji': '🌟',
        'description': 'Upload 25 stickers.',
        'check': lambda user: user.stickers.count() >= 25,
    },
    {
        'slug': 'community-voice',
        'name': 'Community Voice',
        'emoji': '👍',
        'description': 'Cast your first vote.',
        'check': lambda user: user.votes.count() >= 1,
    },
    {
        'slug': 'fan-favorite',
        'name': 'Fan Favorite',
        'emoji': '👑',
        'description': 'Have a sticker with 10 or more votes.',
        'check': lambda user: any(s.vote_count() >= 10 for s in user.stickers.all()),
    },
    {
        'slug': 'route-explorer',
        'name': 'Route Explorer',
        'emoji': '🗺️',
        'description': 'Upload stickers from at least 5 different RAGBRAI towns.',
        'check': lambda user: user.stickers.values('location').distinct().count() >= 5,
    },
    {
        'slug': 'social-butterfly',
        'name': 'Social Butterfly',
        'emoji': '🦋',
        'description': 'Have a sticker shared to both Facebook and Instagram.',
        'check': lambda user: user.stickers.filter(posted_to_facebook=True, posted_to_instagram=True).exists(),
    },
]


def ensure_trophies_exist():
    """Create all trophy definitions in the database if they don't exist."""
    for defn in TROPHY_DEFINITIONS:
        Trophy.objects.get_or_create(
            slug=defn['slug'],
            defaults={
                'name': defn['name'],
                'emoji': defn['emoji'],
                'description': defn['description'],
            }
        )


def check_and_award_trophies(user):
    """
    Check all trophy conditions for the given user and award any newly earned trophies.
    Returns a list of newly awarded Trophy objects.
    """
    ensure_trophies_exist()
    newly_awarded = []

    for defn in TROPHY_DEFINITIONS:
        trophy = Trophy.objects.filter(slug=defn['slug']).first()
        if not trophy:
            continue

        already_has = UserTrophy.objects.filter(user=user, trophy=trophy).exists()
        if already_has:
            continue

        try:
            earned = defn['check'](user)
        except Exception:
            earned = False

        if earned:
            UserTrophy.objects.create(user=user, trophy=trophy)
            newly_awarded.append(trophy)

    return newly_awarded
