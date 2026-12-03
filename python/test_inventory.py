"""Unit tests for the generated warehouse inventory allocation model."""

from python.generated_inventory import InventoryAllocation


def test_initial_state_is_safe() -> None:
    inv = InventoryAllocation()
    assert inv.physical_stock == 0
    assert inv.allocated == 0
    assert inv.shipped == 0
    assert inv.total_received == 0
    assert inv.check_invariants() is True


def test_receive_allocate_and_ship_happy_path() -> None:
    inv = InventoryAllocation()
    inv.receive(20)
    assert inv.physical_stock == 20
    assert inv.total_received == 20
    assert inv.check_invariants() is True

    inv.allocate(10)
    assert inv.allocated == 10
    assert inv.check_invariants() is True

    inv.ship(6)
    assert inv.physical_stock == 14
    assert inv.allocated == 4
    assert inv.shipped == 6
    assert inv.total_received == 20
    assert inv.check_invariants() is True


def test_zero_or_invalid_operations_are_noop() -> None:
    inv = InventoryAllocation()
    inv.receive(0)
    inv.allocate(5)  # no stock yet
    inv.ship(1)      # nothing allocated yet
    inv.cancel(1)    # nothing allocated yet
    assert inv.physical_stock == 0
    assert inv.allocated == 0
    assert inv.shipped == 0
    assert inv.total_received == 0
    assert inv.check_invariants() is True


def test_partial_shipment_then_cancel_edge_case() -> None:
    """Edge case discovered by Lean 4:
    Allocate 10, ship 6 (4 remaining allocated).
    Canceling original order qty (10) must be rejected; canceling remaining 4 succeeds.
    """
    inv = InventoryAllocation()
    inv.receive(10)
    inv.allocate(10)
    inv.ship(6)
    assert inv.physical_stock == 4
    assert inv.allocated == 4
    assert inv.shipped == 6
    assert inv.check_invariants() is True

    # Attempt to cancel original order quantity (10 > remaining 4): must be rejected (no-op)
    inv.cancel(10)
    assert inv.allocated == 4
    assert inv.physical_stock == 4
    assert inv.shipped == 6
    assert inv.check_invariants() is True

    # Cancel the exact remaining allocated quantity (4): succeeds
    inv.cancel(4)
    assert inv.allocated == 0
    assert inv.physical_stock == 4
    assert inv.shipped == 6
    assert inv.check_invariants() is True
