# phase-2-4-controller.md - Controller 구현

## 목표
`SampleController`와 신규 `OrderController`를 구현하고 단위 테스트로 검증한다.
Controller는 비즈니스 로직만 담당하며, Repository를 통해 데이터를 영속화한다. View를 직접 호출하지 않는다.

---

## 구현 항목

### `controller/sample_controller.py`

Phase 1 SampleController를 확장하여 Repository 기반으로 변경한다.

```python
# SampleController 클래스
# 저장소: SampleRepository (JSON 영속)
#
# 생성자:
#   __init__(sample_repo: SampleRepository)
#
# 메서드:
#   add_sample(id, name, avg_production_time, yield_rate, stock) -> Sample
#     - 중복 ID 시 ValueError
#     - Sample 생성 후 Repository에 저장
#     - 추가된 Sample 반환
#
#   get_all_samples() -> list[Sample]
#     - 저장된 전체 Sample 목록 반환 (등록 순서 유지)
#
#   search_by_name(keyword: str) -> list[Sample]
#     - name에 keyword 포함된 Sample 목록 반환 (대소문자 무시)
#     - 결과 없으면 빈 리스트 반환
#
#   get_by_id(id: str) -> Sample | None
#     - id에 해당하는 Sample 반환, 없으면 None
#
#   update_stock(id: str, delta: int) -> None
#     - 해당 Sample의 stock에 delta를 더함 (stock += delta)
#     - 갱신 후 stock < 0 이면 ValueError
#     - id가 없으면 ValueError
```

---

### `controller/order_controller.py`

PRD.md의 주문 관련 전체 비즈니스 로직을 담당한다.

```python
# OrderController 클래스
#
# 생성자:
#   __init__(order_repo: OrderRepository, sample_repo: SampleRepository)
#
# 메서드:
#
#   reserve_order(sample_id, customer_name, quantity) -> Order
#     - sample_id가 존재하지 않으면 ValueError
#     - 주문번호 자동 생성: ORD-{YYYYMMDD}-{4자리 순번}
#       (순번 = 전체 기존 주문 수 + 1, 4자리 0-패딩: f"{count:04d}")
#       예: ORD-20260508-0001
#     - 초기 상태: RESERVED
#     - Order 생성 후 Repository에 저장
#
#   approve_order(order_id) -> Order
#     - 대상 주문 상태가 RESERVED가 아니면 ValueError
#     - 재고 충분 (sample.stock >= order.quantity):
#         sample.stock -= order.quantity
#         order.status → CONFIRMED
#     - 재고 부족 (sample.stock < order.quantity):
#         order.status → PRODUCING
#         (생산 큐 FIFO는 Repository 삽입 순서에 의존 — 별도 정렬 없음)
#     - 변경 사항을 Repository에 저장 후 Order 반환
#
#   reject_order(order_id) -> Order
#     - 대상 주문 상태가 RESERVED가 아니면 ValueError
#     - status → REJECTED
#     - Repository 저장 후 Order 반환
#
#   complete_production(order_id) -> Order
#     - 대상 주문 상태가 PRODUCING이 아니면 ValueError
#     - 부족분 기준: complete_production() 호출 시점의 sample.stock 기준
#         부족분 = max(order.quantity - sample.stock, 0)
#     - 실 생산량 계산: ceil(부족분 / (yield_rate × 0.9))
#     - sample.stock += 실 생산량   (생산 완료 후 재고 증가)
#     - sample.stock -= order.quantity   (주문 수량 출고 예약)
#     - order.status → CONFIRMED
#     - Repository 저장 후 Order 반환
#
#   release_order(order_id) -> Order
#     - 대상 주문 상태가 CONFIRMED가 아니면 ValueError
#     - status → RELEASE
#     - Repository 저장 후 Order 반환
#
#   get_orders_by_status(status: str) -> list[Order]
#     - 특정 status의 주문 목록 반환
#
#   get_production_queue() -> list[Order]
#     - PRODUCING 상태 주문 목록 반환
#     - OrderRepository.find_by_status("PRODUCING") 반환값을 그대로 사용
#       (Repository 삽입 순서 = FIFO 보장, 추가 정렬 없음)
#
#   get_order_status_counts() -> dict
#     - 상태별 주문 건수 반환
#     - 형식: {"RESERVED": n, "PRODUCING": n, "CONFIRMED": n, "RELEASE": n}
#     - REJECTED는 포함하지 않음 (PRD 5.4.1)
#
# 내부 헬퍼:
#   _calculate_production_amount(shortage: int, yield_rate: float) -> int
#     - ceil(shortage / (yield_rate × 0.9))
#     - yield_rate = 0.0 이면 ValueError
```

---

## 생산량 계산 공식 (PRD 5.5.1)

```
실 생산량 = ceil(부족분 / (수율 × 0.9))
총 생산시간 = 평균 생산시간 × 실 생산량
```

- **부족분**: `max(order.quantity - sample.stock, 0)` — `complete_production()` 호출 시점의 stock 기준
- **수율 0.9 보정**: 생산 오차를 감안한 안전 계수

---

## 의존 관계

- `model.sample.Sample`, `model.order.Order` 사용
- `repository.sample_repository.SampleRepository` 사용
- `repository.order_repository.OrderRepository` 사용
- View import 금지

---

## 단위 테스트

> Controller 테스트는 Repository를 실제 임시 파일로 초기화하거나 Mock으로 대체한다.
> Phase 2에서는 실제 임시 파일(tmp_path) 방식을 권장한다.

### `tests/test_sample_controller.py` (6개)

| 테스트명 | 검증 내용 |
|---------|----------|
| `test_add_sample_success` | 정상 시료 추가 후 반환값 확인 |
| `test_add_sample_duplicate_id_raises` | 중복 ID → ValueError |
| `test_get_all_samples` | 복수 추가 후 전체 목록 건수 확인 |
| `test_search_by_name_found` | 키워드 포함 시료 검색 성공 |
| `test_search_by_name_not_found` | 없는 키워드 → 빈 리스트 반환 |
| `test_update_stock_changes_value` | delta 적용 후 stock 값 변경 확인 |

### `tests/test_order_controller.py` (8개)

| 테스트명 | 검증 내용 |
|---------|----------|
| `test_reserve_order_success` | 정상 주문 접수 → RESERVED 상태, order_id 자동 생성 |
| `test_reserve_invalid_sample_raises` | 미존재 sample_id → ValueError |
| `test_approve_order_sufficient_stock` | 재고 충분 → status CONFIRMED, stock 감소 |
| `test_approve_order_insufficient_stock` | 재고 부족 → status PRODUCING |
| `test_reject_order` | RESERVED 주문 거절 → status REJECTED |
| `test_complete_production` | PRODUCING 완료 → status CONFIRMED, stock 갱신 |
| `test_release_order` | CONFIRMED 출고 → status RELEASE |
| `test_calculate_production_amount` | ceil(부족분 / (yield_rate × 0.9)) 결과 검증 |

---

## 체크리스트

- [x] `controller/sample_controller.py` 구현 (Repository 기반)
- [x] `controller/order_controller.py` 구현
  - [x] `reserve_order()` (order_id 자동 생성 포함)
  - [x] `approve_order()` (재고 충분/부족 분기 처리)
  - [x] `reject_order()`
  - [x] `complete_production()` (생산량 계산 및 stock 갱신)
  - [x] `release_order()`
  - [x] `get_orders_by_status()`
  - [x] `get_production_queue()` (FIFO 순서)
  - [x] `get_order_status_counts()` (REJECTED 제외)
  - [x] `_calculate_production_amount()` (내부 헬퍼)
- [x] Controller 내부에서 View import 없음 확인
- [x] `tests/test_sample_controller.py` 단위 테스트 6개 작성
- [x] `tests/test_order_controller.py` 단위 테스트 8개 작성
- [x] `pytest` 실행 시 14개 전체 PASS (누적 39개)
