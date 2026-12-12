"""Narrow origin and redirect policy for remote MCP transports (Windows port)."""
import ipaddress
import urllib.error
import urllib.parse
import urllib.request


def origin(url: str) -> tuple[str, str, int]:
    try:
        p = urllib.parse.urlsplit(url)
        if p.scheme not in ("http", "https") or not p.hostname or p.username is not None or p.password is not None:
            raise ValueError
        return p.scheme, p.hostname.lower(), p.port or (443 if p.scheme == "https" else 80)
    except ValueError:
        raise ValueError("MCP address must be HTTP(S), without embedded credentials") from None


def require_same_origin(base: str, destination: str) -> None:
    if origin(base) != origin(destination):
        raise ValueError("MCP endpoint or redirect has an unexpected origin")


def require_secure(url: str, credential_bearing: bool) -> None:
    scheme, host, _ = origin(url)
    if scheme == "https" or not credential_bearing:
        return
    try:
        loopback = ipaddress.ip_address(host).is_loopback
    except ValueError:
        loopback = host == "localhost"
    if not loopback:
        raise ValueError("Credential-bearing MCP connections require HTTPS outside loopback")


class SameOriginRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, base: str):
        self.base = base

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        try:
            require_same_origin(self.base, newurl)
        except ValueError:
            raise urllib.error.URLError("MCP redirect has an unexpected origin") from None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def opener(url: str, credential_bearing: bool):
    require_secure(url, credential_bearing)
    return urllib.request.build_opener(SameOriginRedirect(url))
