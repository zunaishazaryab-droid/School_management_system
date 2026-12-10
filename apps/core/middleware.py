"""
GEN'X VISION SCHOOL SYSTEM - Urdu Auto-Translate Middleware
Automatically translates HTML responses into Urdu when the active language is Urdu ('ur').
Leaves English ('en') responses completely untouched.
"""

import logging
from bs4 import BeautifulSoup, Comment
from django.conf import settings
from .translation_dict import translate_phrase, MASTER_TRANSLATIONS

logger = logging.getLogger(__name__)

EXCLUDED_TAGS = {'script', 'style', 'code', 'pre', 'textarea'}


class UrduAutoTranslateMiddleware:
    """
    Middleware that intercepts HTML responses when Urdu language is active,
    translating UI text nodes, placeholders, titles, and form labels to Urdu.
    Leaves English ('en') responses completely untouched.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Only process successful HTML responses
        content_type = response.get('Content-Type', '')
        if response.status_code != 200 or 'text/html' not in content_type:
            return response

        # Check if active language is Urdu (strictly check session and cookie first)
        lang = (
            request.session.get('django_language')
            or request.session.get(settings.LANGUAGE_COOKIE_NAME)
            or request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME)
            or request.COOKIES.get('django_language')
            or getattr(request, 'LANGUAGE_CODE', 'en')
        )

        if not (lang and str(lang).lower().startswith('ur')):
            # English or other language: return completely unmodified
            return response

        # Do not translate binary or streaming responses
        if getattr(response, 'streaming', False):
            return response

        try:
            html = response.content.decode('utf-8')
            soup = BeautifulSoup(html, 'html.parser')

            # 1. Translate attributes: placeholder, title, aria-label
            for el in soup.find_all(True):
                if el.name in EXCLUDED_TAGS:
                    continue

                # Placeholders
                if el.get('placeholder'):
                    el['placeholder'] = translate_phrase(el['placeholder'])

                # Tooltip titles
                if el.get('title'):
                    el['title'] = translate_phrase(el['title'])

                # Aria labels
                if el.get('aria-label'):
                    el['aria-label'] = translate_phrase(el['aria-label'])

                # Input buttons (submit, button)
                if el.name == 'input' and el.get('type') in ('submit', 'button') and el.get('value'):
                    el['value'] = translate_phrase(el['value'])

            # 2. Translate visible text nodes (NEVER translate HTML comments!)
            for text_node in soup.find_all(string=True):
                if isinstance(text_node, Comment):
                    continue

                parent = text_node.parent
                if not parent or parent.name in EXCLUDED_TAGS:
                    continue

                raw_text = str(text_node)
                stripped = raw_text.strip()
                if not stripped:
                    continue

                translated = translate_phrase(raw_text)
                if translated != raw_text:
                    text_node.replace_with(translated)

            # Re-serialize modified HTML
            new_content = str(soup).encode('utf-8')
            response.content = new_content
            response['Content-Length'] = len(new_content)

        except Exception as e:
            logger.warning(f"UrduAutoTranslateMiddleware translation error: {e}", exc_info=True)

        return response
