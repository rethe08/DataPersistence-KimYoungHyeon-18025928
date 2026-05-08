from model.order import Order
from repository.json_handler import JsonHandler


class OrderRepository:
    """Order 엔티티의 JSON CRU(Create/Read/Update)를 담당한다.
    PRD.md에 주문 삭제 기능이 없으므로 Delete는 구현하지 않는다.
    """

    def __init__(self, filepath) -> None:
        """
        Args:
            filepath: orders.json 경로
        """
        self._filepath = filepath
        self._handler = JsonHandler()

    def save(self, order: Order) -> None:
        """기존 데이터에 order 추가 또는 덮어쓰기 (order_id 기준)."""
        data = self._handler.load(self._filepath)
        data[order.order_id] = {
            "order_id": order.order_id,
            "sample_id": order.sample_id,
            "customer_name": order.customer_name,
            "quantity": order.quantity,
            "status": order.status,
        }
        self._handler.save(self._filepath, data)

    def find_by_id(self, order_id: str) -> Order | None:
        """order_id에 해당하는 Order 반환. 없으면 None 반환."""
        data = self._handler.load(self._filepath)
        record = data.get(order_id)
        if record is None:
            return None
        return self._to_order(record)

    def find_all(self) -> list[Order]:
        """저장된 전체 Order 목록 반환 (저장 순서 유지 — 삽입 순서 FIFO)."""
        data = self._handler.load(self._filepath)
        return [self._to_order(record) for record in data.values()]

    def find_by_status(self, status: str) -> list[Order]:
        """특정 status를 가진 Order 목록 반환 (저장 순서 유지 — FIFO 보장)."""
        data = self._handler.load(self._filepath)
        return [
            self._to_order(record)
            for record in data.values()
            if record["status"] == status
        ]

    def update(self, order: Order) -> None:
        """동일 order_id의 Order 데이터 갱신. order_id가 없으면 ValueError."""
        data = self._handler.load(self._filepath)
        if order.order_id not in data:
            raise ValueError(f"Order with order_id '{order.order_id}' not found.")
        data[order.order_id] = {
            "order_id": order.order_id,
            "sample_id": order.sample_id,
            "customer_name": order.customer_name,
            "quantity": order.quantity,
            "status": order.status,
        }
        self._handler.save(self._filepath, data)

    @staticmethod
    def _to_order(record: dict) -> Order:
        return Order(
            order_id=record["order_id"],
            sample_id=record["sample_id"],
            customer_name=record["customer_name"],
            quantity=record["quantity"],
            status=record["status"],
        )
