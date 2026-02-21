from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    facebook_handle = models.CharField(max_length=100, blank=True, help_text="Facebook username for tagging")
    instagram_handle = models.CharField(max_length=100, blank=True, help_text="Instagram @handle for tagging")
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()


class Sticker(models.Model):
    LOCATION_CHOICES = [
        ('council_bluffs', 'Council Bluffs'),
        ('missouri_valley', 'Missouri Valley'),
        ('denison', 'Denison'),
        ('carroll', 'Carroll'),
        ('jefferson', 'Jefferson'),
        ('ames', 'Ames'),
        ('other', 'Other'),
    ]

    uploader = models.ForeignKey(User, on_delete=models.CASCADE, related_name='stickers')
    image = models.ImageField(upload_to='stickers/')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=50, choices=LOCATION_CHOICES, default='other')
    location_detail = models.CharField(max_length=255, blank=True, help_text="More specific location info")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    posted_to_facebook = models.BooleanField(default=False)
    posted_to_instagram = models.BooleanField(default=False)
    facebook_post_id = models.CharField(max_length=100, blank=True)
    instagram_post_id = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.title} by {self.uploader.username}"

    def vote_count(self):
        return self.votes.count()

    def has_voted(self, user):
        return self.votes.filter(user=user).exists()


class Vote(models.Model):
    sticker = models.ForeignKey(Sticker, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='votes')
    voted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('sticker', 'user')

    def __str__(self):
        return f"{self.user.username} voted for {self.sticker.title}"


class Trophy(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    emoji = models.CharField(max_length=10, default='🏆')
    description = models.TextField()
    awarded_to = models.ManyToManyField(User, through='UserTrophy', related_name='trophies')

    class Meta:
        verbose_name_plural = 'Trophies'

    def __str__(self):
        return f"{self.emoji} {self.name}"


class UserTrophy(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    trophy = models.ForeignKey(Trophy, on_delete=models.CASCADE)
    awarded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'trophy')

    def __str__(self):
        return f"{self.user.username} earned {self.trophy.name}"
