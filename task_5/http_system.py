# http_system.py

# --- ИЗМЕНЕННАЯ ЧАСТЬ (ПАТТЕРН BUILDER) ---

class HttpRequest:
    # Теперь конструктор принимает только уже готовый набор данных
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

class HttpRequestBuilder:
    def __init__(self, url):
        self._config = {
            'url': url, 'method': 'GET', 'headers': {}, 'body': None,
            'timeout': 30, 'retries': 3, 'auth_token': None,
            'proxy': None, 'ssl_verify': True, 'follow_redirects': True,
            'cache_ttl': 0, 'compression': None
        }

    def with_method(self, method):
        self._config['method'] = method.upper()
        return self

    def with_body(self, body):
        self._config['body'] = body
        return self

    def with_auth(self, token):
        self._config['auth_token'] = token
        return self

    # (Остальные методы настройки для краткости опущены, но суть та же)

    def build(self):
        # ВАЛИДАЦИЯ на этапе сборки
        if self._config['method'] in ['POST', 'PUT', 'PATCH'] and not self._config['body']:
            raise ValueError(f"Body is required for method {self._config['method']}")
        if not self._config['url'].startswith(('http://', 'https://')):
            raise ValueError("URL must start with http:// or https://")
            
        return HttpRequest(**self._config)


# --- СТАРАЯ ЧАСТЬ (ОСТАЕТСЯ ДО ШАГА 3) ---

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