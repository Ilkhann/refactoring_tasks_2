import timeit

# Настройка окружения для бенчмарка
setup_code = """
from http_system import (
    HttpRequestBuilder, send_http, BaseRequestExecutor, 
    LogMiddleware, AuthMiddleware, CompressMiddleware
)

# Подготовка объекта запроса через Builder
req = HttpRequestBuilder("https://api.example.com").with_method("GET").with_auth("secret").build()

# 1. Подготовка цепочки декораторов (собирается один раз)
chain = LogMiddleware(AuthMiddleware(CompressMiddleware(BaseRequestExecutor())))

# 2. Исходная реализация с флагами (копируем логику для честного теста)
def execute_legacy(req, flags):
    res = send_http(req)
    if flags & 0x01: res = f"Logged[{res}]"
    if flags & 0x02: res = f"Auth[{res}]"
    if flags & 0x10: res = f"Compressed[{res}]"
    return res
"""

# Тестируем Декоратор
test_decorator = "chain.handle(req)"

# Тестируем Легаси (флаги: 0x01 | 0x02 | 0x10 = 19)
test_legacy = "execute_legacy(req, 19)"

if __name__ == "__main__":
    n = 1_000_000
    time_legacy = timeit.timeit(test_legacy, setup=setup_code, number=n)
    time_decorator = timeit.timeit(test_decorator, setup=setup_code, number=n)

    print(f"Benchmark results ({n} iterations):")
    print(f"Legacy (Bitwise flags): {time_legacy:.4f} seconds")
    print(f"Decorator chain:      {time_decorator:.4f} seconds")
    print(f"Difference: Декоратор медленнее на {time_decorator / time_legacy:.2f}x")