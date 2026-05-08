# phase-2-5-view.md - View 구현

## 목표
`ConsoleView`를 구현하고 단위 테스트로 검증한다.
View는 콘솔 입출력만 담당하며, 비즈니스 로직을 포함하지 않는다.
PRD.md 6개 메뉴 전체의 입출력을 지원한다.

---

## 구현 항목

### `view/console_view.py`

```python
# ConsoleView 클래스
# 역할: 콘솔 입출력 전담 (비즈니스 로직 금지)
#
# ── 출력 메서드 ──
#
#   show_main_menu() -> None
#     - 메인 메뉴 항목 출력
#       [1] 시료 관리
#       [2] 시료 주문
#       [3] 주문 승인/거절
#       [4] 모니터링
#       [5] 생산라인
#       [6] 출고 처리
#       [0] 종료
#
#   show_sample_menu() -> None
#     - 시료 관리 서브메뉴 출력
#       [1] 시료 등록
#       [2] 시료 목록 조회
#       [3] 시료 검색
#       [0] 돌아가기
#
#   show_sample_list(samples: list[Sample]) -> None
#     - 시료 목록 테이블 출력
#     - 컬럼: ID | 이름 | 평균생산시간(min/ea) | 수율 | 재고
#     - 목록이 비어있으면 "등록된 시료가 없습니다." 출력
#
#   show_order_list(orders: list[Order]) -> None
#     - 주문 목록 테이블 출력
#     - 컬럼: 주문번호 | 시료ID | 고객명 | 수량 | 상태
#     - 목록이 비어있으면 "해당 주문이 없습니다." 출력
#
#   show_order_status_summary(counts: dict) -> None
#     - 상태별 주문 건수 출력
#     - counts 형식: {"RESERVED": n, "PRODUCING": n, "CONFIRMED": n, "RELEASE": n}
#
#   show_stock_summary(samples: list[Sample], orders: list[Order]) -> None
#     - 시료별 재고 상태 테이블 출력
#     - 컬럼: 시료ID | 이름 | 재고 | 상태
#     - 상태 판정은 View에서 직접 계산하지 않고, 호출자(main.py)가 전달한
#       stock_status: dict {"sample_id": "여유"|"부족"|"고갈"} 를 사용한다.
#     - 시그니처: show_stock_summary(samples, stock_status: dict) -> None
#
#   show_production_status(orders: list[Order], samples: list[Sample]) -> None
#     - 생산라인 현황 출력 (PRODUCING 주문 목록)
#     - 컬럼: 주문번호 | 시료명 | 고객명 | 주문수량 | 실생산량 | 예상소요시간(min)
#     - 실생산량·예상소요시간은 호출자(main.py)가 미리 계산하여
#       production_info: list[dict] 형태로 전달한다.
#     - 시그니처: show_production_status(production_info: list[dict]) -> None
#       각 dict: {order_id, sample_name, customer_name, quantity,
#                 production_amount, estimated_time}
#
#   show_message(msg: str) -> None
#     - 단순 메시지 1줄 출력
#
# ── 입력 메서드 ──
#
#   get_user_choice() -> str
#     - "선택 > " 프롬프트 출력 후 입력값 반환
#
#   input_sample_data() -> dict
#     - 시료 등록에 필요한 입력값 수집
#     - 반환: {"id": str, "name": str,
#              "avg_production_time": float, "yield_rate": float,
#              "stock": int}
#
#   input_search_keyword() -> str
#     - 검색 키워드 입력받아 반환
#
#   input_order_data() -> dict
#     - 주문 접수에 필요한 입력값 수집
#     - 반환: {"sample_id": str, "customer_name": str, "quantity": int}
#
#   input_order_id() -> str
#     - 주문번호 입력받아 반환
#     - 프롬프트: "주문번호 입력 > "
```

---

## 재고 상태 판정 기준 (main.py에서 계산하여 View에 전달)

| 상태 | 조건 |
|------|------|
| 고갈 | stock == 0 |
| 부족 | 0 < stock < 해당 시료의 RESERVED 주문 총 수량 합 |
| 여유 | stock >= 해당 시료의 RESERVED 주문 총 수량 합 |

> View는 상태 문자열을 출력만 하며, 판정 로직은 포함하지 않는다.

---

## 의존 관계

- `model.sample.Sample` / `model.order.Order` 타입 참조만 허용
- Controller·Repository import 금지
- 비즈니스 로직 포함 금지

---

## 단위 테스트 (`tests/test_console_view.py`, 8개)

> 출력 메서드만 테스트한다. 입력 메서드는 표준입력에 의존하므로 테스트 대상에서 제외하며
> phase-2-6의 수동 통합 시나리오에서 검증한다.

| 테스트명 | 검증 내용 |
|---------|----------|
| `test_show_main_menu_contains_all_options` | [1]~[6], [0] 모두 출력에 포함 확인 |
| `test_show_sample_list_empty` | 빈 리스트 → "등록된 시료가 없습니다." 출력 |
| `test_show_sample_list_with_data` | 시료 데이터 → ID·이름 출력 확인 |
| `test_show_order_list_empty` | 빈 리스트 → "해당 주문이 없습니다." 출력 |
| `test_show_order_list_with_data` | 주문 데이터 → order_id·상태 출력 확인 |
| `test_show_order_status_summary` | 상태별 건수 dict → 각 상태명과 건수 출력 확인 |
| `test_show_stock_summary_all_states` | 여유/부족/고갈 3가지 상태 모두 출력에 포함 확인 |
| `test_show_message` | 전달한 문자열 그대로 출력 확인 |

---

## 체크리스트

- [ ] `view/console_view.py` ConsoleView 구현
- [ ] `show_main_menu()` 구현
- [ ] `show_sample_menu()` 구현
- [ ] `show_sample_list()` 구현 (빈 목록 처리 포함)
- [ ] `show_order_list()` 구현 (빈 목록 처리 포함)
- [ ] `show_order_status_summary()` 구현
- [ ] `show_stock_summary()` 구현 (stock_status dict 기반 출력)
- [ ] `show_production_status()` 구현 (production_info list[dict] 기반 출력)
- [ ] `show_message()` 구현
- [ ] 입력 메서드 5종 구현 (get_user_choice, input_sample_data, input_search_keyword, input_order_data, input_order_id)
- [ ] `tests/test_console_view.py` 단위 테스트 8개 작성
- [ ] `pytest` 실행 시 8개 전체 PASS (누적 46개)
- [ ] View 내부에서 Controller·Repository import 없음 확인
