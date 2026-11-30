from resources.lib.const import SETTINGS, PROVIDER
from resources.lib.providers.webshare import Webshare
from resources.lib.storage.settings import settings

select_providers = {
    PROVIDER.WEBSHARE: Webshare
}


def get_provider():
    # Hlavní (účtový) poskytovatel je vždy Webshare. Volba „Poskytovatel“ v nastavení
    # jen přepíná, čí přihlášení se zobrazuje; Fastshare/Hellspy řeší stream_picker.
    return select_providers[PROVIDER.WEBSHARE]


provider = get_provider()
