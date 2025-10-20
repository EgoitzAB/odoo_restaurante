from escpos.printer import Network
from escpos import exceptions as escpos_exceptions

class EscposNetworkPrinter:
    def __init__(self, host: str, port: int = 9100, timeout: int = 10, profile: str | None = None):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.profile = profile

    def __enter__(self):
        # profile se puede usar con perfiles de impresora si fuera necesario
        self.p = Network(self.host, port=self.port, timeout=self.timeout)
        return self.p

    def __exit__(self, exc_type, exc, tb):
        try:
            self.p.close()
        except Exception:
            pass

def safe_print(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except escpos_exceptions.EscposException:
        # no romper por pequeñas incompatibilidades ESC/POS
        return None
