# phase-2-2-model.md - Model 구현

## 목표
`Sample` 클래스와 신규 `Order` 클래스를 구현하고 단위 테스트로 검증한다.
Model은 데이터 구조 정의와 유효성 검증만 담당한다.

---

## 구현 항목

### `model/sample.py`

Phase 1의 Sample 클래스와 동일한 명세로 구현한다.
(Phase 2 독립 실행을 위해 Phase 1 코드를 참조하지 않고 별도 작성)

```python
# Sample 데이터 클래스
# 속성:
#   id                  : str   - 시료 고유 ID (예: S-001)
#   name                : str   - 시료 이름
#   avg_production_time : float - 평균 생산시간 (min/ea), 양수
#   yield_rate          : float - 수율 (0.0 이상 ~ 1.0 이하)
#   stock               : int   - 현재 재고 수량 (0 이상)
#
# 유효성 검증 (생성 시):
#   - yield_rate: not (0.0 <= yield_rate <= 1.0) → ValueError
#       (0.0 미만 또는 1.0 초과 모두 위반)
#   - avg_production_time: <= 0 → ValueError
#   - stock: < 0 → ValueError
```

---

### `model/order.py`

```python
# Order 데이터 클래스
# 속성:
#   order_id      : str - 주문 고유 번호 (예: ORD-20260508-0001)
#                         생성 책임: OrderController.reserve_order() (Phase 2-4)
#                         Model은 전달받은 값을 저장·검증만 한다
#   sample_id     : str - 주문 대상 시료 ID
#   customer_name : str - 고객명
#   quantity      : int - 주문 수량 (양의 정수, quantity > 0)
#   status        : str - 주문 상태 (허용 목록 내 값만 허용)
#
# 허용 status 목록 (PRD.md 3절):
#   RESERVED / REJECTED / PRODUCING / CONFIRMED / RELEASE
#
# 유효성 검증 (생성 시):
#   - quantity: quantity <= 0 이면 ValueError
#       (quantity = 0 포함, quantity = -1 포함)
#   - status: 허용 목록에 없으면 ValueError
#
# 비검증 항목 (PRD에 제약 없음):
#   - order_id, sample_id, customer_name 의 빈 문자열은 허용
#     (중복·존재 여부는 Repository/Controller 레이어에서 처리)
#
# 주문번호 자동 생성 위치:
#   - PRD.md 5.2.1의 "주문번호는 자동 생성된다" 책임은
#     OrderController.reserve_order()에 있으며, Phase 2-4에서 구현한다.
#   - Model은 order_id를 외부에서 받아 저장만 한다.
```

---

## 단위 테스트

### `tests/test_sample_model.py` (8개)

| 테스트명 | 검증 내용 |
|---------|----------|
| `test_create_sample_success` | 정상 값으로 Sample 생성 성공 |
| `test_yield_rate_upper_bound` | yield_rate = 1.0 허용 |
| `test_yield_rate_zero_allowed` | yield_rate = 0.0 허용 (ValueError 미발생) |
| `test_yield_rate_over_one_raises` | yield_rate = 1.1 → ValueError |
| `test_yield_rate_below_zero_raises` | yield_rate = -0.1 → ValueError |
| `test_avg_time_zero_raises` | avg_production_time = 0 → ValueError |
| `test_stock_negative_raises` | stock = -1 → ValueError |
| `test_sample_fields_stored_correctly` | 생성 후 각 필드 값 일치 확인 |

### `tests/test_order_model.py` (6개)

| 테스트명 | 검증 내용 |
|---------|----------|
| `test_create_order_success` | 정상 값으로 Order 생성 성공 |
| `test_quantity_zero_raises` | quantity = 0 → ValueError |
| `test_quantity_negative_raises` | quantity = -1 → ValueError |
| `test_invalid_status_raises` | status = 'UNKNOWN' → ValueError |
| `test_all_valid_statuses_allowed` | 5가지 상태(RESERVED/REJECTED/PRODUCING/CONFIRMED/RELEASE) 모두 허용 확인 |
| `test_order_fields_stored_correctly` | 생성 후 각 필드 값 일치 확인 |

---

## 체크리스트

- [x] `model/sample.py` Sample 클래스 구현
  - [x] yield_rate 유효성 검증: `not (0.0 <= yield_rate <= 1.0)` → ValueError
  - [x] avg_production_time 유효성 검증: `<= 0` → ValueError
  - [x] stock 유효성 검증: `< 0` → ValueError
- [x] `model/order.py` Order 클래스 구현
  - [x] quantity 유효성 검증: `<= 0` → ValueError (0 및 음수 모두 포함)
  - [x] status 유효성 검증: 허용 목록 외 값 → ValueError
- [x] `tests/test_sample_model.py` 단위 테스트 8개 작성
- [x] `tests/test_order_model.py` 단위 테스트 6개 작성
- [x] `pytest` 실행 시 14개 전체 PASS (누적 14개)
