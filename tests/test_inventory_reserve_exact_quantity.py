import pytest
from shopcore.inventory import InventoryManager, OutOfStockError
from shopcore.models import CartItem, Product
from shopcore.order_service import OrderService


def test_reserve_exact_quantity_success():
    inv = InventoryManager({"SKU1": 2})
    # Should not raise an exception when reserving the exact available quantity
    inv.reserve_stock("SKU1", 2)
    assert inv.get_stock("SKU1") == 0


def test_create_order_exact_quantity_success():
    inv = InventoryManager({"SKU1": 2})
    service = OrderService(inv)
    items = [CartItem(Product("SKU1", "Keyboard", 1500.0), 2)]
    order = service.create_order(items)
    # Verify order calculations are correct for the given items
    assert order.subtotal == 3000.0
    # After successful reservation, stock should be depleted
    assert inv.get_stock("SKU1") == 0


def test_reserve_exact_then_over_reserve_raises():
    inv = InventoryManager({"SKU1": 2})
    inv.reserve_stock("SKU1", 2)
    assert inv.get_stock("SKU1") == 0
    with pytest.raises(OutOfStockError):
        inv.reserve_stock("SKU1", 1)


def test_create_order_exact_quantity_then_fail():
    inv = InventoryManager({"SKU1": 2})
    service = OrderService(inv)
    items = [CartItem(Product("SKU1", "Keyboard", 1500.0), 2)]
    order = service.create_order(items)
    assert order.subtotal == 3000.0
    assert inv.get_stock("SKU1") == 0
    # Attempt to create another order with same SKU should fail
    with pytest.raises(OutOfStockError):
        service.create_order(items)
