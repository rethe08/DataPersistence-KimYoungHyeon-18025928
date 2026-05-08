from model.sample import Sample
from model.order import Order


class ConsoleView:
    """콘솔 입출력 전담 클래스.

    비즈니스 로직을 포함하지 않으며, Controller·Repository를 import하지 않는다.
    """

    # ── 출력 메서드 ──

    def show_main_menu(self) -> None:
        """메인 메뉴 항목을 출력한다."""
        print("=" * 40)
        print("   반도체 시료 생산주문관리 시스템")
        print("=" * 40)
        print("[1] 시료 관리")
        print("[2] 시료 주문")
        print("[3] 주문 승인/거절")
        print("[4] 모니터링")
        print("[5] 생산라인")
        print("[6] 출고 처리")
        print("[0] 종료")
        print("-" * 40)

    def show_sample_menu(self) -> None:
        """시료 관리 서브메뉴를 출력한다."""
        print("=" * 40)
        print("   시료 관리")
        print("=" * 40)
        print("[1] 시료 등록")
        print("[2] 시료 목록 조회")
        print("[3] 시료 검색")
        print("[0] 돌아가기")
        print("-" * 40)

    def show_sample_list(self, samples: list) -> None:
        """시료 목록 테이블을 출력한다.

        Args:
            samples: Sample 객체의 리스트.
                     비어있으면 "등록된 시료가 없습니다."를 출력한다.
        """
        if not samples:
            print("등록된 시료가 없습니다.")
            return

        header = f"{'ID':<12} {'이름':<20} {'평균생산시간(min/ea)':>20} {'수율':>6} {'재고':>6}"
        print(header)
        print("-" * len(header))
        for sample in samples:
            print(
                f"{sample.id:<12} {sample.name:<20} "
                f"{sample.avg_production_time:>20.2f} "
                f"{sample.yield_rate:>6.2f} "
                f"{sample.stock:>6}"
            )

    def show_order_list(self, orders: list) -> None:
        """주문 목록 테이블을 출력한다.

        Args:
            orders: Order 객체의 리스트.
                    비어있으면 "해당 주문이 없습니다."를 출력한다.
        """
        if not orders:
            print("해당 주문이 없습니다.")
            return

        header = f"{'주문번호':<24} {'시료ID':<12} {'고객명':<20} {'수량':>6} {'상태':<12}"
        print(header)
        print("-" * len(header))
        for order in orders:
            print(
                f"{order.order_id:<24} {order.sample_id:<12} "
                f"{order.customer_name:<20} {order.quantity:>6} {order.status:<12}"
            )

    def show_order_status_summary(self, counts: dict) -> None:
        """상태별 주문 건수를 출력한다.

        Args:
            counts: {"RESERVED": n, "PRODUCING": n, "CONFIRMED": n, "RELEASE": n}
        """
        print("=== 주문 상태 요약 ===")
        for status, count in counts.items():
            print(f"  {status}: {count}건")

    def show_stock_summary(self, samples: list, stock_status: dict) -> None:
        """시료별 재고 상태 테이블을 출력한다.

        Args:
            samples: Sample 객체의 리스트.
            stock_status: {"sample_id": "여유"|"부족"|"고갈"} 형식의 dict.
                          상태 문자열은 호출자(main.py)가 계산하여 전달한다.
                          View는 출력만 하며 판정 로직을 포함하지 않는다.
        """
        if not samples:
            print("등록된 시료가 없습니다.")
            return

        header = f"{'시료ID':<12} {'이름':<20} {'재고':>6} {'상태':<8}"
        print(header)
        print("-" * len(header))
        for sample in samples:
            status = stock_status.get(sample.id, "-")
            print(
                f"{sample.id:<12} {sample.name:<20} "
                f"{sample.stock:>6} {status:<8}"
            )

    def show_production_status(self, production_info: list) -> None:
        """PRD 5.5.3(생산 현황) + PRD 5.5.4(대기 주문) 통합 출력.

        PRODUCING 주문 목록을 생산 큐 순서(FIFO)대로 표시한다.

        Args:
            production_info: dict 요소를 가지는 리스트.
                각 dict 형식:
                {
                    "order_id": str,
                    "sample_name": str,
                    "customer_name": str,
                    "quantity": int,
                    "production_amount": int,
                    "estimated_time": float,
                }
                실생산량·예상소요시간은 호출자(main.py)가 미리 계산하여 전달한다.
                비어있으면 "생산 중인 주문이 없습니다."를 출력한다.
        """
        if not production_info:
            print("생산 중인 주문이 없습니다.")
            return

        header = (
            f"{'주문번호':<24} {'시료명':<20} {'고객명':<20} "
            f"{'주문수량':>8} {'실생산량':>8} {'예상소요시간(min)':>18}"
        )
        print(header)
        print("-" * len(header))
        for info in production_info:
            print(
                f"{info['order_id']:<24} {info['sample_name']:<20} "
                f"{info['customer_name']:<20} "
                f"{info['quantity']:>8} {info['production_amount']:>8} "
                f"{info['estimated_time']:>18.2f}"
            )

    def show_message(self, msg: str) -> None:
        """단순 메시지를 1줄 출력한다."""
        print(msg)

    # ── 입력 메서드 ──

    def get_user_choice(self) -> str:
        """"선택 > " 프롬프트를 출력하고 사용자 입력을 반환한다."""
        return input("선택 > ")

    def input_sample_data(self) -> dict:
        """시료 등록에 필요한 입력값을 수집하여 반환한다.

        Returns:
            {
                "id": str,
                "name": str,
                "avg_production_time": float,
                "yield_rate": float,
                "stock": int,
            }
        """
        print("=== 시료 등록 ===")
        id_ = input("시료 ID > ")
        name = input("시료 이름 > ")
        avg_production_time = float(input("평균 생산시간 (min/ea) > "))
        yield_rate = float(input("수율 (0.0 ~ 1.0) > "))
        stock = int(input("초기 재고 수량 > "))
        return {
            "id": id_,
            "name": name,
            "avg_production_time": avg_production_time,
            "yield_rate": yield_rate,
            "stock": stock,
        }

    def input_search_keyword(self) -> str:
        """검색 키워드를 입력받아 반환한다."""
        return input("검색 키워드 > ")

    def input_order_data(self) -> dict:
        """주문 접수에 필요한 입력값을 수집하여 반환한다.

        Returns:
            {
                "sample_id": str,
                "customer_name": str,
                "quantity": int,
            }
        """
        print("=== 시료 주문 ===")
        sample_id = input("시료 ID > ")
        customer_name = input("고객명 > ")
        quantity = int(input("주문 수량 > "))
        return {
            "sample_id": sample_id,
            "customer_name": customer_name,
            "quantity": quantity,
        }

    def input_order_id(self) -> str:
        """주문번호를 입력받아 반환한다."""
        return input("주문번호 입력 > ")
