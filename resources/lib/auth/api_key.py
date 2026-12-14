"""
    Přístupový klíč k Stream Cinema API.

    Klíč není v kódu doplňku (repozitář je veřejný). Uživatel ho zadá v Nastavení → Zdroj:
    buď společný token od správce serveru, nebo svůj osobní kód (k…) ze stránky
    /stremio/configure – ten jde zrušit jednotlivě a dá se napsat i ovladačem.
"""
from threading import Lock

from resources.lib.const import SETTINGS, LANG
from resources.lib.kodilogging import logger
from resources.lib.storage.settings import settings

_lock = Lock()
_prompted = False   # v jednom běhu se ptát nejvýš jednou (vlákna renderu volají API souběžně)


def api_key():
    """Aktuální klíč z nastavení ('' = nezadán)."""
    try:
        return (settings[SETTINGS.API_KEY] or '').strip()
    except Exception:
        return ''


def ensure_api_key():
    """Vrátí klíč; když chybí, jednou za běh si o něj řekne dialogem."""
    global _prompted
    key = api_key()
    if key:
        return key
    with _lock:
        key = api_key()
        if key or _prompted:
            return key
        _prompted = True
        return _prompt()


def invalid_api_key():
    """Server klíč odmítl (401): upozornit a nabídnout zadání nového (jednou za běh)."""
    global _prompted
    from resources.lib.gui.info_dialog import InfoDialog, InfoDialogType
    from resources.lib.utils.kodiutils import get_string
    InfoDialog(get_string(LANG.API_KEY_INVALID), icon=InfoDialogType.ERROR, time=6000).notify()
    with _lock:
        if _prompted:
            return
        _prompted = True
        _prompt()


def _prompt():
    try:
        from resources.lib.utils.kodiutils import get_string, show_input
        value = (show_input(get_string(LANG.API_KEY_PROMPT)) or '').strip()
    except Exception as e:
        logger.error('API klíč: dialog selhal: %s' % e)
        return ''
    if value:
        settings[SETTINGS.API_KEY] = value
    return value
