"""
    Hellspy.to resolver.

    Hellspy nepotřebuje účet. Stream z SCC má `provider="hellspy"` a stabilní
    `download_url` (https://api.hellspy.to/gw/video/<id>/<hash>/download), která
    přesměruje (302) na podepsaný, časově omezený odkaz na CDN. Před přehráním
    si přesměrování zjistíme sami, abychom poznali smazaný soubor (404) nebo
    omezení počtu požadavků (429), a Kodi předáme rovnou odkaz z CDN.
"""

from resources.lib.const import SETTINGS
from resources.lib.kodilogging import logger
from resources.lib.storage.settings import settings
from resources.lib.utils.url import Url
from resources.lib.wrappers.http import Http

USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0 Safari/537.36'

# Výsledky resolve() kromě URL
MISSING = 'missing'
RATE_LIMITED = 'rate_limited'


def is_hellspy(stream):
    return (stream.get('provider') or '').lower() == 'hellspy'


def is_enabled():
    value = settings[SETTINGS.HELLSPY_ENABLED]
    return value is None or bool(value)


def _with_headers(url):
    return '{0}|{1}'.format(url, Url.encode({'User-Agent': USER_AGENT}))


def resolve(download_url):
    """Vrátí (url, None) nebo (None, MISSING / RATE_LIMITED)."""
    if not download_url:
        return None, MISSING
    try:
        r = Http.get(download_url, headers={'User-Agent': USER_AGENT}, allow_redirects=False, stream=True)
        status = r.status_code
        location = r.headers.get('location') or r.headers.get('Location')
        r.close()
    except Exception as e:
        logger.warning('Hellspy check failed: %s' % e)
        return _with_headers(download_url), None  # síť – nech to zkusit přehrávač
    if status == 429:
        return None, RATE_LIMITED
    if status in (404, 410):
        return None, MISSING
    if 300 <= status < 400 and location:
        if location.startswith('/'):
            location = 'https://api.hellspy.to' + location
        return _with_headers(location), None
    if status >= 400:
        return None, MISSING
    return _with_headers(download_url), None
