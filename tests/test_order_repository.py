import pytest

from model.order import Order
from repository.order_repository import OrderRepository


def make_order(order_id="ORD-20260508-0001", sample_id="S-001",
               customer_name="삼성전자 파운드리", quantity=50,
               status="RESERVED") -> Order:
    return Order(
        order_id=order_id,
        sample_id=sample_id,
        customer_name=customer_name,
        quantity=quantity,
        status=status,
    )


class TestOrderRepository:
    def test_save_and_find_by_id(self, tmp_path):
        """save 후 find_by_id로 동일 Order 반환."""
        filepath = tmp_path / "orders.json"
        repo = OrderRepository(filepath)
        order = make_order()

        repo.save(order)
        result = repo.find_by_id("ORD-20260508-0001")

        assert result is not None
        assert result.order_id == "ORD-20260508-0001"
        assert result.sample_id == "S-001"
        assert result.customer_name == "삼성전자 파운드리"
        assert result.quantity == 50
        assert result.status == "RESERVED"

    def test_find_all_returns_all(self, tmp_path):
        """복수 save 후 find_all 건수 확인."""
        filepath = tmp_path / "orders.json"
        repo = OrderRepository(filepath)
        order1 = make_order(order_id="ORD-20260508-0001")
        order2 = make_order(order_id="ORD-20260508-0002")
        order3 = make_order(order_id="ORD-20260508-0003")

        repo.save(order1)
        repo.save(order2)
        repo.save(order3)
        results = repo.find_all()

        assert len(results) == 3

    def test_find_by_status(self, tmp_path):
        """특정 status Order만 필터링 반환 (삽입 순서 FIFO 보장 확인)."""
        filepath = tmp_path / "orders.json"
        repo = OrderRepository(filepath)
        # RESERVED 2건, PRODUCING 1건을 삽입 순서대로 저장
        order1 = make_order(order_id="ORD-20260508-0001", status="RESERVED")
        order2 = make_order(order_id="ORD-20260508-0002", status="PRODUCING")
        order3 = make_order(order_id="ORD-20260508-0003", status="RESERVED")

        repo.save(order1)
        repo.save(order2)
        repo.save(order3)

        reserved_orders = repo.find_by_status("RESERVED")

        assert len(reserved_orders) == 2
        # 삽입 순서 FIFO 보장 확인
        assert reserved_orders[0].order_id == "ORD-20260508-0001"
        assert reserved_orders[1].order_id == "ORD-20260508-0003"

        producing_orders = repo.find_by_status("PRODUCING")
        assert len(producing_orders) == 1
        assert producing_orders[0].order_id == "ORD-20260508-0002"

    def test_update_status(self, tmp_path):
        """update 후 변경된 status 값 반영 확인."""
        filepath = tmp_path / "orders.json"
        repo = OrderRepository(filepath)
        order = make_order(status="RESERVED")
        repo.save(order)

        updated = Order(
            order_id=order.order_id,
            sample_id=order.sample_id,
            customer_name=order.customer_name,
            quantity=order.quantity,
            status="PRODUCING",
        )
        repo.update(updated)

        result = repo.find_by_id("ORD-20260508-0001")
        assert result is not None
        assert result.status == "PRODUCING"

    def test_find_by_id_not_exists_returns_none(self, tmp_path):
        """미존재 order_id → None 반환."""
        filepath = tmp_path / "orders.json"
        repo = OrderRepository(filepath)

        result = repo.find_by_id("ORD-99999999-9999")

        assert result is None
