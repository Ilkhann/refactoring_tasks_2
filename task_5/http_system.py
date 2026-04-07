# http_system.py

class HttpRequest:
    def __init__(self, url, method='GET', headers=None, body=None,
                 timeout=30, retries=3, auth_token=None,
                 proxy=None, ssl_verify=True, follow_redirects=True,
                 cache_ttl=0, compression=None):
        self.url = url
        self.method = method
        self.headers = headers or {}
        self.body = body
        self.timeout = timeout
        self.retries = retries
        self.auth_token = auth_token
        self.proxy = proxy
        self.ssl_verify = ssl_verify
        self.follow_redirects = follow_redirects
        self.cache_ttl = cache_ttl
        self.compression = compression

# Заглушки для имитации работы сети
def send_http(req): return f"Response from {req.url}"
def log_middleware(res): return f"Logged[{res}]"
def auth_middleware(res): return f"Auth[{res}]"
def cache_middleware(res): return f"Cached[{res}]"
def retry_middleware(res): return f"Retry[{res}]"
def compress_middleware(res): return f"Compressed[{res}]"

def execute_request(req, middleware_flags):
    result = send_http(req)
    if middleware_flags & 0x01: result = log_middleware(result)
    if middleware_flags & 0x02: result = auth_middleware(result)
    if middleware_flags & 0x04: result = cache_middleware(result)
    if middleware_flags & 0x08: result = retry_middleware(result)
    if middleware_flags & 0x10: result = compress_middleware(result)
    return result