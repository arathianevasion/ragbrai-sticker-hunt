"""
Social media posting service for RAGBRAI Sticker Hunt.
Handles posting to Facebook and Instagram via the Meta Graph API.

Setup steps are documented in SOCIAL_MEDIA_SETUP.md
"""
import os
import requests
import logging

logger = logging.getLogger(__name__)

FACEBOOK_PAGE_ID = os.environ.get('FACEBOOK_PAGE_ID', '')
FACEBOOK_PAGE_ACCESS_TOKEN = os.environ.get('FACEBOOK_PAGE_ACCESS_TOKEN', '')
INSTAGRAM_BUSINESS_ACCOUNT_ID = os.environ.get('INSTAGRAM_BUSINESS_ACCOUNT_ID', '')
META_API_VERSION = 'v19.0'
META_BASE_URL = f'https://graph.facebook.com/{META_API_VERSION}'


def post_sticker_to_facebook(sticker, image_url: str) -> dict:
    """
    Post a sticker image to the Facebook Page with a caption tagging the uploader.
    Returns dict with success status and post_id or error message.
    """
    if not FACEBOOK_PAGE_ACCESS_TOKEN or not FACEBOOK_PAGE_ID:
        logger.warning("Facebook credentials not configured. Skipping FB post.")
        return {'success': False, 'error': 'Facebook credentials not configured'}

    profile = getattr(sticker.uploader, 'profile', None)
    fb_handle = profile.facebook_handle if profile else ''
    tag = f" - found by {fb_handle}" if fb_handle else f" - found by {sticker.uploader.get_full_name() or sticker.uploader.username}"

    caption = (
        f"🚴 RAGBRAI Sticker Hunt! 🏷️\n\n"
        f"{sticker.title}{tag}\n"
        f"📍 {sticker.get_location_display()}"
        + (f" - {sticker.location_detail}" if sticker.location_detail else '') +
        f"\n\n{sticker.description}\n\n"
        f"#RAGBRAI #StickerHunt #Cycling #Iowa"
    )

    try:
        url = f"{META_BASE_URL}/{FACEBOOK_PAGE_ID}/photos"
        payload = {
            'url': image_url,
            'caption': caption,
            'access_token': FACEBOOK_PAGE_ACCESS_TOKEN,
        }
        response = requests.post(url, data=payload, timeout=30)
        data = response.json()

        if response.status_code == 200 and 'id' in data:
            logger.info(f"Posted sticker {sticker.id} to Facebook. Post ID: {data['id']}")
            return {'success': True, 'post_id': data['id']}
        else:
            logger.error(f"Facebook post failed: {data}")
            return {'success': False, 'error': str(data.get('error', 'Unknown error'))}

    except Exception as e:
        logger.exception(f"Exception posting to Facebook: {e}")
        return {'success': False, 'error': str(e)}


def post_sticker_to_instagram(sticker, image_url: str) -> dict:
    """
    Post a sticker image to Instagram Business account via Meta Graph API.
    Returns dict with success status and post_id or error message.
    
    Note: Instagram requires a publicly accessible image URL.
    """
    if not FACEBOOK_PAGE_ACCESS_TOKEN or not INSTAGRAM_BUSINESS_ACCOUNT_ID:
        logger.warning("Instagram credentials not configured. Skipping IG post.")
        return {'success': False, 'error': 'Instagram credentials not configured'}

    profile = getattr(sticker.uploader, 'profile', None)
    ig_handle = profile.instagram_handle if profile else ''
    if ig_handle and not ig_handle.startswith('@'):
        ig_handle = f"@{ig_handle}"
    tag = f" {ig_handle}" if ig_handle else f" by {sticker.uploader.get_full_name() or sticker.uploader.username}"

    caption = (
        f"🚴 RAGBRAI Sticker Hunt! 🏷️\n\n"
        f"{sticker.title}{tag}\n"
        f"📍 {sticker.get_location_display()}"
        + (f" - {sticker.location_detail}" if sticker.location_detail else '') +
        f"\n\n{sticker.description}\n\n"
        f"#RAGBRAI #StickerHunt #Cycling #Iowa #RAGBRAI2025"
    )

    try:
        # Step 1: Create media container
        container_url = f"{META_BASE_URL}/{INSTAGRAM_BUSINESS_ACCOUNT_ID}/media"
        container_payload = {
            'image_url': image_url,
            'caption': caption,
            'access_token': FACEBOOK_PAGE_ACCESS_TOKEN,
        }
        container_response = requests.post(container_url, data=container_payload, timeout=30)
        container_data = container_response.json()

        if 'id' not in container_data:
            logger.error(f"Instagram container creation failed: {container_data}")
            return {'success': False, 'error': str(container_data.get('error', 'Container creation failed'))}

        creation_id = container_data['id']

        # Step 2: Publish the container
        publish_url = f"{META_BASE_URL}/{INSTAGRAM_BUSINESS_ACCOUNT_ID}/media_publish"
        publish_payload = {
            'creation_id': creation_id,
            'access_token': FACEBOOK_PAGE_ACCESS_TOKEN,
        }
        publish_response = requests.post(publish_url, data=publish_payload, timeout=30)
        publish_data = publish_response.json()

        if 'id' in publish_data:
            logger.info(f"Posted sticker {sticker.id} to Instagram. Post ID: {publish_data['id']}")
            return {'success': True, 'post_id': publish_data['id']}
        else:
            logger.error(f"Instagram publish failed: {publish_data}")
            return {'success': False, 'error': str(publish_data.get('error', 'Publish failed'))}

    except Exception as e:
        logger.exception(f"Exception posting to Instagram: {e}")
        return {'success': False, 'error': str(e)}


def post_sticker_to_social_media(sticker, request=None):
    """
    Post a sticker to both Facebook and Instagram.
    Updates the sticker model with post IDs on success.
    """
    if request:
        image_url = request.build_absolute_uri(sticker.image.url)
    else:
        site_url = os.environ.get('SITE_URL', 'http://localhost:8000')
        image_url = f"{site_url}{sticker.image.url}"

    fb_result = post_sticker_to_facebook(sticker, image_url)
    if fb_result['success']:
        sticker.posted_to_facebook = True
        sticker.facebook_post_id = fb_result.get('post_id', '')

    ig_result = post_sticker_to_instagram(sticker, image_url)
    if ig_result['success']:
        sticker.posted_to_instagram = True
        sticker.instagram_post_id = ig_result.get('post_id', '')

    sticker.save(update_fields=['posted_to_facebook', 'facebook_post_id',
                                'posted_to_instagram', 'instagram_post_id'])

    return {'facebook': fb_result, 'instagram': ig_result}
