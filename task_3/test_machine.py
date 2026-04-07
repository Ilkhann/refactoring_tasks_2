# test_machine.py
from vending_machine import insert_coin, select_product, STATE_IDLE, STATE_HAS_MONEY

def test_insert_coin_transitions_to_has_money():
    # Подготавливаем тестовый словарь-автомат
    machine = {
        'state': STATE_IDLE,
        'balance': 0,
        'products': {'p1': {'name': 'Cola', 'price': 50, 'stock': 5}}
    }
    
    insert_coin(machine, 50)
    
    assert machine['balance'] == 50
    assert machine['state'] == STATE_HAS_MONEY