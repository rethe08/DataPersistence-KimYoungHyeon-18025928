import math
import datetime
import pytest

from model.sample import Sample
from model.order import Order
from repository.sample_repository import SampleRepository
from repository.order_repository import OrderRepository
from controller.order_controller import OrderController


def make_controllers(tmp_path):
    """임시 파일 경로를 사용해 OrderController 및 의존 Repository 인스턴스를 반환한다."""
    sample_filepath = tmp_path / "samples.json"
    order_filepath = tmp_path / "orders.json"
    sample_repo = SampleRepository(sample_filepath)
    order_repo = OrderRepository(order_filepath)
    ctrl = OrderController(order_repo, sample_repo)
    return ctrl, sample_repo, order_repo


def add_sample(sample_repo, id="S-001", name="실리콘 웨이퍼-8인치",
               avg_production_time=1.5, yield_rate=0.9, stock=100):
    """테스트용 Sample을 Repository에 직접 저장한다."""
    sample = Sample(
        id=id,
        name=name,
        avg_production_time=avg_production_time,
        yield_rate=yield_rate,
        stock=stock,
    )
    sample_repo.save(sample)
    return sample


class TestOrderController:
    def test_reserve_order_success(self, tmp_path):
        """정상 주문 접수 시 RESERVED 상태이고 order_id 형식이 올바른지 확인한다."""
        ctrl, sample_repo, _ = make_controllers(tmp_path)
        add_sample(sample_repo)

        order = ctrl.reserve_order(
            sample_id="S-001",
            customer_name="삼성전자 파운드리",
            quantity=10,
        )

        assert isinstance(order, Order)
        assert order.status == "RESERVED"
        assert order.sample_id == "S-001"
        assert order.customer_name == "삼성전자 파운드리"
        assert order.quantity == 10
        today = datetime.date.today().strftime("%Y%m%d")
        assert order.order_id == f"ORD-{today}-0001"

    def test_reserve_invalid_sample_raises(self, tmp_path):
        """존재하지 않는 sample_id로 주문 접수 시 ValueError가 발생해야 한다."""
        ctrl, _, _ = make_controllers(tmp_path)

        with pytest.raises(ValueError):
            ctrl.reserve_order(
                sample_id="S-999",
                customer_name="테스트 고객",
                quantity=5,
            )

    def test_approve_order_sufficient_stock(self, tmp_path):
        """재고가 충분한 경우 승인 시 status가 CONFIRMED가 되고 stock이 감소해야 한다."""
        ctrl, sample_repo, _ = make_controllers(tmp_path)
        add_sample(sample_repo, stock=100)
        order = ctrl.reserve_order("S-001", "고객A", 30)

        result = ctrl.approve_order(order.order_id)

        assert result.status == "CONFIRMED"
        sample = sample_repo.find_by_id("S-001")
        assert sample.stock == 70

    def test_approve_order_insufficient_stock(self, tmp_path):
        """재고가 부족한 경우 승인 시 status가 PRODUCING이 되어야 한다."""
        ctrl, sample_repo, _ = make_controllers(tmp_path)
        add_sample(sample_repo, stock=5)
        order = ctrl.reserve_order("S-001", "고객A", 50)

        result = ctrl.approve_order(order.order_id)

        assert result.status == "PRODUCING"
        # 재고 부족 시 stock은 변경되지 않아야 함
        sample = sample_repo.find_by_id("S-001")
        assert sample.stock == 5

    def test_reject_order(self, tmp_path):
        """RESERVED 주문 거절 시 status가 REJECTED가 되어야 한다."""
        ctrl, sample_repo, _ = make_controllers(tmp_path)
        add_sample(sample_repo)
        order = ctrl.reserve_order("S-001", "고객A", 10)

        result = ctrl.reject_order(order.order_id)

        assert result.status == "REJECTED"

    def test_complete_production(self, tmp_path):
        """PRODUCING 상태 완료 시 status가 CONFIRMED가 되고 stock이 올바르게 갱신되어야 한다."""
        ctrl, sample_repo, _ = make_controllers(tmp_path)
        # stock=5, quantity=50 → 재고 부족으로 PRODUCING 전환
        add_sample(sample_repo, stock=5, yield_rate=0.9)
        order = ctrl.reserve_order("S-001", "고객A", 50)
        ctrl.approve_order(order.order_id)

        # complete_production 호출 시점 stock=5
        # shortage = max(50 - 5, 0) = 45
        # production_amount = ceil(45 / (0.9 * 0.9)) = ceil(45 / 0.81) = ceil(55.555...) = 56
        # stock = 5 + 56 - 50 = 11
        result = ctrl.complete_production(order.order_id)

        assert result.status == "CONFIRMED"
        sample = sample_repo.find_by_id("S-001")
        expected_shortage = 45
        expected_production = math.ceil(expected_shortage / (0.9 * 0.9))
        expected_stock = 5 + expected_production - 50
        assert sample.stock == expected_stock

    def test_release_order(self, tmp_path):
        """CONFIRMED 주문 출고 시 status가 RELEASE가 되어야 한다."""
        ctrl, sample_repo, _ = make_controllers(tmp_path)
        add_sample(sample_repo, stock=100)
        order = ctrl.reserve_order("S-001", "고객A", 10)
        ctrl.approve_order(order.order_id)

        result = ctrl.release_order(order.order_id)

        assert result.status == "RELEASE"

    def test_calculate_production_amount(self, tmp_path):
        """ceil(부족분 / (yield_rate * 0.9)) 결과가 올바른지 검증한다."""
        ctrl, _, _ = make_controllers(tmp_path)

        # 케이스 1: shortage=45, yield_rate=0.9
        # ceil(45 / (0.9 * 0.9)) = ceil(45 / 0.81) = ceil(55.555...) = 56
        result1 = ctrl._calculate_production_amount(45, 0.9)
        assert result1 == math.ceil(45 / (0.9 * 0.9))
        assert result1 == 56

        # 케이스 2: shortage=10, yield_rate=1.0
        # ceil(10 / (1.0 * 0.9)) = ceil(10 / 0.9) = ceil(11.111...) = 12
        result2 = ctrl._calculate_production_amount(10, 1.0)
        assert result2 == math.ceil(10 / (1.0 * 0.9))
        assert result2 == 12

        # 케이스 3: shortage=0 → 0 반환
        result3 = ctrl._calculate_production_amount(0, 0.9)
        assert result3 == 0

        # 케이스 4: yield_rate=0.0 → ValueError
        with pytest.raises(ValueError):
            ctrl._calculate_production_amount(10, 0.0)
