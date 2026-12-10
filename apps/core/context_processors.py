from django.conf import settings
from django.utils import translation
from .models import SchoolSetting, Notification


def global_school_context(request):
    """
    Context processor to provide global school settings, language info, and user notifications to all templates.
    """
    # 1. Determine active language with explicit user preference priority:
    # Query param (?lang=en/ur) -> Session -> Cookie -> Strict Default ('en')
    req_lang = request.GET.get('lang')
    if req_lang in ('en', 'ur'):
        current_lang = req_lang
        request.session[settings.LANGUAGE_COOKIE_NAME] = req_lang
        request.session['django_language'] = req_lang
    else:
        current_lang = (
            request.session.get('django_language')
            or request.session.get(settings.LANGUAGE_COOKIE_NAME)
            or request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME)
            or request.COOKIES.get('django_language')
            or 'en'
        )

    current_lang = 'ur' if current_lang and str(current_lang).lower().startswith('ur') else 'en'
    is_urdu = (current_lang == 'ur')
    dir_code = 'rtl' if is_urdu else 'ltr'

    # Synchronize Django's active translation
    translation.activate(current_lang)
    request.LANGUAGE_CODE = current_lang

    context = {
        'school_settings': SchoolSetting.get_settings(),
        'unread_notifications_count': 0,
        'recent_notifications': [],
        'CURRENT_LANGUAGE': current_lang,
        'IS_URDU': is_urdu,
        'DIR': dir_code,
    }

    if request.user.is_authenticated:
        # User specific or broadcast notifications
        notifs = Notification.objects.filter(models_q_filter(request.user))
        context['unread_notifications_count'] = notifs.filter(is_read=False).count()
        context['recent_notifications'] = notifs[:5]
        context['user_role'] = request.user.role if hasattr(request.user, 'role') else 'STAFF'

    return context


def models_q_filter(user):
    from django.db.models import Q
    return Q(user=user) | Q(user__isnull=True)
