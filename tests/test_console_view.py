"""ConsoleView 단위 테스트 (8개).

출력 메서드만 테스트한다.
입력 메서드는 표준입력에 의존하므로 테스트 대상에서 제외하며
phase-2-6의 수동 통합 시나리오에서 검증한다.
"""
import pytest

from model.sample import Sample
from model.order import Order
from view.console_view import ConsoleView


@pytest.fixture
def view() -> ConsoleView:
    return ConsoleView()


# ── show_main_menu ──

def test_show_main_menu_contains_all_options(view, capsys):
    """메인 메뉴 출력에 [1]~[6], [0] 이 모두 포함되어야 한다."""
    view.show_main_menu()
    captured = capsys.readouterr().out

    for option in ["[1]", "[2]", "[3]", "[4]", "[5]", "[6]", "[0]"]:
        assert option in captured, f"메인 메뉴에 {option} 가 없습니다."


# ── show_sample_list ──

def test_show_sample_list_empty(view, capsys):
    """빈 리스트를 전달하면 '등록된 시료가 없습니다.' 를 출력해야 한다."""
    view.show_sample_list([])
    captured = capsys.readouterr().out
    assert "등록된 시료가 없습니다." in captured


def test_show_sample_list_with_data(view, capsys):
    """Sample 객체가 포함된 리스트를 전달하면 ID와 이름이 출력에 포함되어야 한다."""
    samples = [
        Sample(id="S-001", name="실리콘 웨이퍼-8인치", avg_production_time=1.5,
               yield_rate=0.9, stock=100),
        Sample(id="S-002", name="질화갈륨-웨이퍼", avg_production_time=2.0,
               yield_rate=0.85, stock=50),
    ]
    view.show_sample_list(samples)
    captured = capsys.readouterr().out

    assert "S-001" in captured
    assert "실리콘 웨이퍼-8인치" in captured
    assert "S-002" in captured
    assert "질화갈륨-웨이퍼" in captured


# ── show_order_list ──

def test_show_order_list_empty(view, capsys):
    """빈 리스트를 전달하면 '해당 주문이 없습니다.' 를 출력해야 한다."""
    view.show_order_list([])
    captured = capsys.readouterr().out
    assert "해당 주문이 없습니다." in captured


def test_show_order_list_with_data(view, capsys):
    """Order 객체가 포함된 리스트를 전달하면 order_id와 상태가 출력에 포함되어야 한다."""
    orders = [
        Order(order_id="ORD-20260508-0001", sample_id="S-001",
              customer_name="삼성전자 파운드리", quantity=50, status="RESERVED"),
        Order(order_id="ORD-20260508-0002", sample_id="S-002",
              customer_name="SK하이닉스", quantity=30, status="PRODUCING"),
    ]
    view.show_order_list(orders)
    captured = capsys.readouterr().out

    assert "ORD-20260508-0001" in captured
    assert "RESERVED" in captured
    assert "ORD-20260508-0002" in captured
    assert "PRODUCING" in captured


# ── show_order_status_summary ──

def test_show_order_status_summary(view, capsys):
    """counts dict의 각 상태명과 건수가 모두 출력에 포함되어야 한다."""
    counts = {"RESERVED": 3, "PRODUCING": 2, "CONFIRMED": 5, "RELEASE": 10}
    view.show_order_status_summary(counts)
    captured = capsys.readouterr().out

    for status, count in counts.items():
        assert status in captured, f"{status} 가 출력에 없습니다."
        assert str(count) in captured, f"건수 {count} 가 출력에 없습니다."


# ── show_stock_summary ──

def test_show_stock_summary_all_states(view, capsys):
    """여유/부족/고갈 3가지 상태가 모두 출력에 포함되어야 한다."""
    samples = [
        Sample(id="S-001", name="웨이퍼A", avg_production_time=1.0,
               yield_rate=0.9, stock=100),
        Sample(id="S-002", name="웨이퍼B", avg_production_time=1.0,
               yield_rate=0.9, stock=5),
        Sample(id="S-003", name="웨이퍼C", avg_production_time=1.0,
               yield_rate=0.9, stock=0),
    ]
    stock_status = {
        "S-001": "여유",
        "S-002": "부족",
        "S-003": "고갈",
    }
    view.show_stock_summary(samples, stock_status)
    captured = capsys.readouterr().out

    assert "여유" in captured
    assert "부족" in captured
    assert "고갈" in captured


# ── show_message ──

def test_show_message(view, capsys):
    """전달한 문자열이 그대로 출력에 포함되어야 한다."""
    msg = "처리가 완료되었습니다."
    view.show_message(msg)
    captured = capsys.readouterr().out
    assert msg in captured
