import math
import datetime

from model.order import Order
from repository.order_repository import OrderRepository
from repository.sample_repository import SampleRepository


class OrderController:
    """Order 비즈니스 로직을 담당한다. Repository를 통해 데이터를 영속화한다."""

    def __init__(
        self,
        order_repo: OrderRepository,
        sample_repo: SampleRepository,
    ) -> None:
        self._order_repo = order_repo
        self._sample_repo = sample_repo

    def reserve_order(
        self,
        sample_id: str,
        customer_name: str,
        quantity: int,
    ) -> Order:
        """주문을 접수(RESERVED)한다.

        Args:
            sample_id: 주문 대상 시료 ID
            customer_name: 고객명
            quantity: 주문 수량

        Returns:
            생성된 Order 객체 (status=RESERVED)

        Raises:
            ValueError: sample_id가 존재하지 않는 경우
        """
        if self._sample_repo.find_by_id(sample_id) is None:
            raise ValueError(f"Sample with id '{sample_id}' not found.")
        count = len(self._order_repo.find_all()) + 1
        today = datetime.date.today().strftime("%Y%m%d")
        order_id = f"ORD-{today}-{count:04d}"
        order = Order(
            order_id=order_id,
            sample_id=sample_id,
            customer_name=customer_name,
            quantity=quantity,
            status="RESERVED",
        )
        self._order_repo.save(order)
        return order

    def approve_order(self, order_id: str) -> Order:
        """주문을 승인한다. 재고 상황에 따라 CONFIRMED 또는 PRODUCING 으로 전환한다.

        Args:
            order_id: 승인할 주문 ID

        Returns:
            갱신된 Order 객체

        Raises:
            ValueError: 주문이 RESERVED 상태가 아닌 경우
            ValueError: order_id가 존재하지 않는 경우
        """
        order = self._order_repo.find_by_id(order_id)
        if order is None:
            raise ValueError(f"Order with order_id '{order_id}' not found.")
        if order.status != "RESERVED":
            raise ValueError(
                f"Order '{order_id}' is not in RESERVED status (current: {order.status})."
            )
        sample = self._sample_repo.find_by_id(order.sample_id)
        if sample.stock >= order.quantity:
            sample.stock -= order.quantity
            self._sample_repo.update(sample)
            order.status = "CONFIRMED"
        else:
            order.status = "PRODUCING"
        self._order_repo.update(order)
        return order

    def reject_order(self, order_id: str) -> Order:
        """주문을 거절한다 (RESERVED → REJECTED).

        Args:
            order_id: 거절할 주문 ID

        Returns:
            갱신된 Order 객체

        Raises:
            ValueError: 주문이 RESERVED 상태가 아닌 경우
            ValueError: order_id가 존재하지 않는 경우
        """
        order = self._order_repo.find_by_id(order_id)
        if order is None:
            raise ValueError(f"Order with order_id '{order_id}' not found.")
        if order.status != "RESERVED":
            raise ValueError(
                f"Order '{order_id}' is not in RESERVED status (current: {order.status})."
            )
        order.status = "REJECTED"
        self._order_repo.update(order)
        return order

    def complete_production(self, order_id: str) -> Order:
        """생산을 완료하고 주문을 CONFIRMED 상태로 전환한다.

        호출 시점의 sample.stock 기준으로 부족분을 계산하고,
        실 생산량을 stock에 추가한 뒤 주문 수량만큼 출고 예약한다.

        Args:
            order_id: 생산 완료할 주문 ID

        Returns:
            갱신된 Order 객체

        Raises:
            ValueError: 주문이 PRODUCING 상태가 아닌 경우
            ValueError: order_id가 존재하지 않는 경우
        """
        order = self._order_repo.find_by_id(order_id)
        if order is None:
            raise ValueError(f"Order with order_id '{order_id}' not found.")
        if order.status != "PRODUCING":
            raise ValueError(
                f"Order '{order_id}' is not in PRODUCING status (current: {order.status})."
            )
        sample = self._sample_repo.find_by_id(order.sample_id)
        shortage = max(order.quantity - sample.stock, 0)
        production_amount = self._calculate_production_amount(
            shortage, sample.yield_rate
        )
        sample.stock += production_amount
        sample.stock -= order.quantity
        self._sample_repo.update(sample)
        order.status = "CONFIRMED"
        self._order_repo.update(order)
        return order

    def release_order(self, order_id: str) -> Order:
        """주문을 출고한다 (CONFIRMED → RELEASE).

        Args:
            order_id: 출고할 주문 ID

        Returns:
            갱신된 Order 객체

        Raises:
            ValueError: 주문이 CONFIRMED 상태가 아닌 경우
            ValueError: order_id가 존재하지 않는 경우
        """
        order = self._order_repo.find_by_id(order_id)
        if order is None:
            raise ValueError(f"Order with order_id '{order_id}' not found.")
        if order.status != "CONFIRMED":
            raise ValueError(
                f"Order '{order_id}' is not in CONFIRMED status (current: {order.status})."
            )
        order.status = "RELEASE"
        self._order_repo.update(order)
        return order

    def get_orders_by_status(self, status: str) -> list:
        """특정 status의 주문 목록을 반환한다.

        Args:
            status: 조회할 주문 상태

        Returns:
            해당 상태의 Order 목록
        """
        return self._order_repo.find_by_status(status)

    def get_production_queue(self) -> list:
        """생산 대기 중인 주문 목록을 반환한다 (FIFO 순서).

        OrderRepository.find_by_status("PRODUCING") 반환값을 그대로 사용한다.
        Repository 삽입 순서가 FIFO를 보장하므로 추가 정렬은 수행하지 않는다.

        Returns:
            PRODUCING 상태의 Order 목록 (삽입 순서)
        """
        return self._order_repo.find_by_status("PRODUCING")

    def get_order_status_counts(self) -> dict:
        """상태별 주문 건수를 반환한다. REJECTED는 포함하지 않는다.

        Returns:
            {"RESERVED": n, "PRODUCING": n, "CONFIRMED": n, "RELEASE": n}
        """
        counts = {"RESERVED": 0, "PRODUCING": 0, "CONFIRMED": 0, "RELEASE": 0}
        for order in self._order_repo.find_all():
            if order.status in counts:
                counts[order.status] += 1
        return counts

    def _calculate_production_amount(self, shortage: int, yield_rate: float) -> int:
        """실 생산량을 계산한다.

        실 생산량 = ceil(부족분 / (수율 × 0.9))

        Args:
            shortage: 부족분 수량
            yield_rate: 수율 (0.0 초과 ~ 1.0 이하)

        Returns:
            실 생산량 (정수)

        Raises:
            ValueError: yield_rate가 0.0인 경우
        """
        if yield_rate == 0.0:
            raise ValueError("yield_rate must not be 0.0 (division by zero).")
        return math.ceil(shortage / (yield_rate * 0.9))
