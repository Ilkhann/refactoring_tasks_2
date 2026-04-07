from abc import ABC, abstractmethod

# --- 1. АБСТРАКТНОЕ СОСТОЯНИЕ ---
class State(ABC):
    @abstractmethod
    def insert_coin(self, machine, amount):
        pass

    @abstractmethod
    def select_product(self, machine, product_id):
        pass

    @abstractmethod
    def cancel(self, machine):
        pass

    @abstractmethod
    def refill(self, machine, amount):
        pass

# --- 2. КОНТЕКСТ (Сам автомат) ---
class VendingMachine:
    def __init__(self, products):
        self.balance = 0
        self.products = products
        # Начальное состояние
        self._state = IdleState() 

    def set_state(self, state: State):
        self._state = state

    # Делегирование работы текущему состоянию
    def insert_coin(self, amount):
        self._state.insert_coin(self, amount)

    def select_product(self, product_id):
        self._state.select_product(self, product_id)
        
    def cancel(self):
        self._state.cancel(self)
        
    def refill(self, amount):
        self._state.refill(self, amount)

# --- 3. КОНКРЕТНЫЕ СОСТОЯНИЯ ---

class IdleState(State):
    def insert_coin(self, machine, amount):
        machine.balance += amount
        print(f"Accepted {amount}. Balance: {machine.balance}")
        # Переход в новое состояние без условных операторов в контексте!
        machine.set_state(HasMoneyState())

    def select_product(self, machine, product_id):
        print("Please insert money first")

    def cancel(self, machine):
        print("Nothing to cancel")

    def refill(self, machine, amount):
        print("Machine refilled")
        # Логика пополнения запасов

class HasMoneyState(State):
    def insert_coin(self, machine, amount):
        machine.balance += amount
        print(f"Added {amount}. Balance: {machine.balance}")

    def select_product(self, machine, product_id):
        product = machine.products.get(product_id)
        if not product:
            print("Invalid product")
            return
            
        if product['stock'] == 0:
            machine.set_state(OutOfStockState())
            return
            
        if machine.balance < product['price']:
            print(f"Insufficient funds. Need {product['price']}")
            return

        # Переходим в состояние выдачи
        machine.set_state(DispensingState())
        machine.balance -= product['price']
        product['stock'] -= 1
        print(f"Dispensing {product['name']}")
        
        # Возвращаемся обратно
        if product['stock'] == 0:
            machine.set_state(OutOfStockState())
        else:
            machine.set_state(IdleState())

    def cancel(self, machine):
        print(f"Returning {machine.balance}")
        machine.balance = 0
        machine.set_state(IdleState())

    def refill(self, machine, amount):
        print("Cannot refill while processing transaction")

# Заглушки для остальных базовых состояний
class DispensingState(State):
    def insert_coin(self, machine, amount): print("Please wait, dispensing...")
    def select_product(self, machine, product_id): print("Already dispensing...")
    def cancel(self, machine): print("Cannot cancel now...")
    def refill(self, machine, amount): print("Busy...")

class OutOfStockState(State):
    def insert_coin(self, machine, amount): print("Out of stock. Returning coin.")
    def select_product(self, machine, product_id): print("Out of stock")
    def cancel(self, machine): print("Nothing to cancel")
    def refill(self, machine, amount):
        print("Refilled!")
        machine.set_state(IdleState())

# --- 4. НОВОЕ СОСТОЯНИЕ (Демонстрация OCP) ---
class MaintenanceMode(State):
    def insert_coin(self, machine, amount):
        print("Machine is under maintenance. Returning coin.")
        
    def select_product(self, machine, product_id):
        print("Machine is under maintenance.")
        
    def cancel(self, machine):
        print("Machine is under maintenance.")
        
    def refill(self, machine, amount):
        print("Maintenance complete. Ready to work.")
        machine.set_state(IdleState())