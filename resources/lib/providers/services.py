"""
    Poskytovatelé streamů („služby“) pro levý panel v okně výběru streamu.

    Každá služba ví, které streamy jsou její a jestli je uživatel přihlášený.
    Hellspy účet nepotřebuje, je „přihlášený“, dokud je v nastavení zapnutý.
"""

from resources.lib.const import SETTINGS, LANG, ICON_PATH
from resources.lib.providers import fastshare, hellspy
from resources.lib.storage.settings import settings
from resources.lib.utils.kodiutils import get_string, get_icon

WEBSHARE = 'webshare'
FASTSHARE = 'fastshare'
HELLSPY = 'hellspy'

ORDER = [WEBSHARE, FASTSHARE, HELLSPY]


def service_of(stream):
    if fastshare.is_fastshare(stream):
        return FASTSHARE
    if hellspy.is_hellspy(stream):
        return HELLSPY
    return WEBSHARE


def label(key):
    return get_string({
        WEBSHARE: LANG.WEBSHARE_CZ,
        FASTSHARE: LANG.FASTSHARE,
        HELLSPY: LANG.HELLSPY,
    }[key])


def icon(key):
    return get_icon(ICON_PATH.PROVIDER.format(key))


def logo(key):
    """Široké logo pro levý panel Služby."""
    return get_icon(ICON_PATH.PROVIDER.format('logo/' + key))


def is_logged_in(key):
    if key == WEBSHARE:
        return bool(settings[SETTINGS.PROVIDER_LOGGED_IN])
    if key == FASTSHARE:
        return fastshare.has_credentials()
    if key == HELLSPY:
        return hellspy.is_enabled()
    return False


def group(stream_list):
    groups = dict((k, []) for k in ORDER)
    for s in stream_list:
        groups[service_of(s)].append(s)
    return groups


def visible_services(stream_list):
    """
    Služby do levého panelu: přihlášení poskytovatelé (i s 0 streamy).
    Když žádný přihlášený nemá streamy, ukážou se ty, které streamy mají,
    aby šlo přehrávat a doplněk se o přihlášení zeptal až při přehrání.
    Vrací seznam (klíč, streamy).
    """
    groups = group(stream_list)
    logged = [k for k in ORDER if is_logged_in(k)]
    if not any(groups[k] for k in logged):
        # vypnutý Hellspy se neukazuje nikdy
        logged = [k for k in ORDER if groups[k] and (k != HELLSPY or hellspy.is_enabled())]
    return [(k, groups[k]) for k in logged]


def usable_streams(stream_list):
    """Streamy přihlášených služeb (pro automatický výběr), jinak všechny."""
    result = []
    for _, streams in visible_services(stream_list):
        result.extend(streams)
    return result or stream_list
