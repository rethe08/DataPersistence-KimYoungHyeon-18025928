import pytest

from model.order import Order


class TestOrderModel:
    def test_create_order_success(self):
        """정상 값으로 Order 생성 성공."""
        order = Order(
            order_id="ORD-20260508-0001",
            sample_id="S-001",
            customer_name="삼성전자 파운드리",
            quantity=50,
            status="RESERVED",
        )
        assert order is not None

    def test_quantity_zero_raises(self):
        """quantity = 0 → ValueError."""
        with pytest.raises(ValueError):
            Order(
                order_id="ORD-20260508-0002",
                sample_id="S-001",
                customer_name="고객A",
                quantity=0,
                status="RESERVED",
            )

    def test_quantity_negative_raises(self):
        """quantity = -1 → ValueError."""
        with pytest.raises(ValueError):
            Order(
                order_id="ORD-20260508-0003",
                sample_id="S-001",
                customer_name="고객A",
                quantity=-1,
                status="RESERVED",
            )

    def test_invalid_status_raises(self):
        """status = 'UNKNOWN' → ValueError."""
        with pytest.raises(ValueError):
            Order(
                order_id="ORD-20260508-0004",
                sample_id="S-001",
                customer_name="고객A",
                quantity=10,
                status="UNKNOWN",
            )

    def test_all_valid_statuses_allowed(self):
        """5가지 상태(RESERVED/REJECTED/PRODUCING/CONFIRMED/RELEASE) 모두 허용된다."""
        valid_statuses = ["RESERVED", "REJECTED", "PRODUCING", "CONFIRMED", "RELEASE"]
        for idx, status in enumerate(valid_statuses, start=1):
            order = Order(
                order_id=f"ORD-20260508-{idx:04d}",
                sample_id="S-001",
                customer_name="고객A",
                quantity=1,
                status=status,
            )
            assert order.status == status

    def test_order_fields_stored_correctly(self):
        """생성 후 각 필드 값이 전달한 값과 일치한다."""
        order = Order(
            order_id="ORD-20260508-0010",
            sample_id="S-002",
            customer_name="SK하이닉스",
            quantity=30,
            status="PRODUCING",
        )
        assert order.order_id == "ORD-20260508-0010"
        assert order.sample_id == "S-002"
        assert order.customer_name == "SK하이닉스"
        assert order.quantity == 30
        assert order.status == "PRODUCING"
