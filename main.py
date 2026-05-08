import math
from config import SAMPLES_FILE, ORDERS_FILE
from repository.sample_repository import SampleRepository
from repository.order_repository import OrderRepository
from controller.sample_controller import SampleController
from controller.order_controller import OrderController
from view.console_view import ConsoleView


def _calc_stock_state(sample, reserved_orders) -> str:
    """재고 상태를 판정한다.

    판정 우선순위: 고갈 → 부족 → 여유

    Args:
        sample: Sample 객체
        reserved_orders: RESERVED 상태 Order 객체 리스트

    Returns:
        "고갈" : sample.stock == 0
        "부족" : 0 < sample.stock < 해당 시료 RESERVED 주문 수량 합계
        "여유" : 위 두 조건에 해당하지 않는 경우
    """
    if sample.stock == 0:
        return "고갈"
    reserved_qty = sum(o.quantity for o in reserved_orders if o.sample_id == sample.id)
    if 0 < sample.stock < reserved_qty:
        return "부족"
    return "여유"


def main():
    # 초기화
    sample_repo = SampleRepository(SAMPLES_FILE)
    order_repo = OrderRepository(ORDERS_FILE)
    sample_ctrl = SampleController(sample_repo)
    order_ctrl = OrderController(order_repo, sample_repo)
    view = ConsoleView()

    # 메인 루프
    while True:
        view.show_main_menu()
        choice = view.get_user_choice()

        if choice == "1":
            # 시료 관리 서브메뉴
            while True:
                view.show_sample_menu()
                sub = view.get_user_choice()

                if sub == "1":
                    # 시료 등록
                    data = view.input_sample_data()
                    try:
                        sample_ctrl.add_sample(
                            id=data["id"],
                            name=data["name"],
                            avg_production_time=data["avg_production_time"],
                            yield_rate=data["yield_rate"],
                            stock=data["stock"],
                        )
                        view.show_message("시료가 등록되었습니다.")
                    except ValueError as e:
                        view.show_message(str(e))

                elif sub == "2":
                    # 시료 목록 조회
                    view.show_sample_list(sample_ctrl.get_all_samples())

                elif sub == "3":
                    # 시료 검색
                    kw = view.input_search_keyword()
                    view.show_sample_list(sample_ctrl.search_by_name(kw))

                elif sub == "0":
                    break

                else:
                    view.show_message("잘못된 입력입니다.")

        elif choice == "2":
            # 시료 주문
            data = view.input_order_data()
            try:
                order = order_ctrl.reserve_order(
                    data["sample_id"],
                    data["customer_name"],
                    data["quantity"],
                )
                view.show_message(f"주문이 접수되었습니다. 주문번호: {order.order_id}")
            except ValueError as e:
                view.show_message(str(e))

        elif choice == "3":
            # 주문 승인/거절
            reserved = order_ctrl.get_orders_by_status("RESERVED")
            view.show_order_list(reserved)
            order_id = view.input_order_id()
            view.show_message("[1] 승인  [2] 거절")
            action = view.get_user_choice()
            try:
                if action == "1":
                    order = order_ctrl.approve_order(order_id)
                    view.show_message(f"승인 완료: {order.status}")
                elif action == "2":
                    order_ctrl.reject_order(order_id)
                    view.show_message("주문이 거절되었습니다.")
                else:
                    view.show_message("잘못된 입력입니다.")
            except ValueError as e:
                view.show_message(str(e))

        elif choice == "4":
            # 모니터링
            counts = order_ctrl.get_order_status_counts()
            view.show_order_status_summary(counts)
            samples = sample_ctrl.get_all_samples()
            reserved_orders = order_ctrl.get_orders_by_status("RESERVED")
            stock_status = {s.id: _calc_stock_state(s, reserved_orders) for s in samples}
            view.show_stock_summary(samples, stock_status)

        elif choice == "5":
            # 생산라인
            producing_orders = order_ctrl.get_production_queue()
            production_info = []
            for order in producing_orders:
                sample = sample_ctrl.get_by_id(order.sample_id)
                if sample:
                    shortage = max(order.quantity - sample.stock, 0)
                    production_amount = (
                        math.ceil(shortage / (sample.yield_rate * 0.9))
                        if sample.yield_rate > 0
                        else 0
                    )
                    estimated_time = sample.avg_production_time * production_amount
                    production_info.append({
                        "order_id": order.order_id,
                        "sample_name": sample.name,
                        "customer_name": order.customer_name,
                        "quantity": order.quantity,
                        "production_amount": production_amount,
                        "estimated_time": estimated_time,
                    })
            view.show_production_status(production_info)

            # 생산 완료 처리
            if producing_orders:
                view.show_message("생산 완료 처리할 주문번호를 입력하세요. (없으면 Enter)")
                order_id = view.input_order_id()
                if order_id.strip():
                    try:
                        order_ctrl.complete_production(order_id)
                        view.show_message("생산 완료 처리되었습니다.")
                    except ValueError as e:
                        view.show_message(str(e))

        elif choice == "6":
            # 출고 처리
            confirmed = order_ctrl.get_orders_by_status("CONFIRMED")
            view.show_order_list(confirmed)
            order_id = view.input_order_id()
            try:
                order_ctrl.release_order(order_id)
                view.show_message("출고 처리가 완료되었습니다.")
            except ValueError as e:
                view.show_message(str(e))

        elif choice == "0":
            view.show_message("종료합니다.")
            break

        else:
            view.show_message("잘못된 입력입니다.")


if __name__ == "__main__":
    main()
