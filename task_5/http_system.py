# http_system.py
from abc import ABC, abstractmethod

# ==========================================
# ЧАСТЬ 1: BUILDER ДЛЯ HTTP ЗАПРОСОВ
# ==========================================

class HttpRequest:
    """Объект запроса, создаваемый только через Builder"""
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

class HttpRequestBuilder:
    """Builder с fluent interface и валидацией"""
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

    def with_compression(self, compression_type):
        self._config['compression'] = compression_type
        return self

    def build(self) -> HttpRequest:
        # ВАЛИДАЦИЯ на этапе сборки
        if self._config['method'] in ['POST', 'PUT', 'PATCH'] and not self._config['body']:
            raise ValueError(f"Body is required for method {self._config['method']}")
        if not self._config['url'].startswith(('http://', 'https://')):
            raise ValueError("URL must start with http:// or https://")
            
        return HttpRequest(**self._config)


# ==========================================
# ЧАСТЬ 2: ЗАГЛУШКА ДЛЯ СЕТИ
# ==========================================

def send_http(req: HttpRequest) -> str:
    """Имитация реальной отправки HTTP-запроса"""
    return f"Response from {req.url}"


# ==========================================
# ЧАСТЬ 3: DECORATOR И NULL OBJECT ДЛЯ MIDDLEWARE
# ==========================================

class Handler(ABC):
    """Базовый интерфейс для обработки запросов"""
    @abstractmethod
    def handle(self, req: HttpRequest) -> str:
        pass

class BaseRequestExecutor(Handler):
    """
    Паттерн Null Object. 
    Базовое выполнение запроса, стоит в самом конце цепочки.
    Избавляет нас от необходимости писать проверки вида 'if next is not None'.
    """
    def handle(self, req: HttpRequest) -> str:
        return send_http(req)

class MiddlewareDecorator(Handler):
    """Базовый класс декоратора для Middleware"""
    def __init__(self, next_handler: Handler):
        self._next = next_handler # Ссылка на следующий слой (оборачиваем его)

    def handle(self, req: HttpRequest) -> str:
        # По умолчанию просто передаем управление дальше
        return self._next.handle(req)

# Конкретные декораторы (замена битовым флагам)

class LogMiddleware(MiddlewareDecorator):
    def handle(self, req: HttpRequest) -> str:
        # Логика до или после следующего обработчика
        result = super().handle(req)
        return f"Logged[{result}]"

class AuthMiddleware(MiddlewareDecorator):
    def handle(self, req: HttpRequest) -> str:
        if not getattr(req, 'auth_token', None):
            return "401 Unauthorized"
        result = super().handle(req)
        return f"Auth[{result}]"

class CacheMiddleware(MiddlewareDecorator):
    def handle(self, req: HttpRequest) -> str:
        result = super().handle(req)
        return f"Cached[{result}]"

class RetryMiddleware(MiddlewareDecorator):
    def handle(self, req: HttpRequest) -> str:
        result = super().handle(req)
        return f"Retry[{result}]"

class CompressMiddleware(MiddlewareDecorator):
    def handle(self, req: HttpRequest) -> str:
        result = super().handle(req)
        return f"Compressed[{result}]"


# ==========================================
# ПРИМЕР ИСПОЛЬЗОВАНИЯ (ДЛЯ ПРОВЕРКИ)
# ==========================================
if __name__ == "__main__":
    # 1. Строим запрос с помощью Builder
    try:
        request = (HttpRequestBuilder("https://api.github.com/data")
                   .with_method("POST")
                   .with_body("{'key': 'value'}")
                   .with_auth("secret-token")
                   .build())
    except ValueError as e:
        print(f"Validation error: {e}")
        exit()

    # 2. Динамически собираем цепочку Middleware (Паттерн Decorator)
    # Порядок выполнения: Log -> Auth -> Compress -> BaseExecutor -> send_http
    executor_chain = LogMiddleware(
        AuthMiddleware(
            CompressMiddleware(
                BaseRequestExecutor()
            )
        )
    )

    # 3. Выполняем
    final_result = executor_chain.handle(request)
    print("Execution Result:", final_result)