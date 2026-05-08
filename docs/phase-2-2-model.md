# phase-2-2-model.md - Model 구현

## 목표
`Sample` 클래스(Phase 1과 동일)와 신규 `Order` 클래스를 구현하고 단위 테스트로 검증한다.
Model은 데이터 구조 정의와 유효성 검증만 담당한다.

---

## 구현 항목

### `model/sample.py`

Phase 1과 동일한 Sample 클래스를 그대로 사용한다.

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
#   - yield_rate: 0.0 <= yield_rate <= 1.0 위반 시 ValueError
#   - avg_production_time: > 0 위반 시 ValueError
#   - stock: >= 0 위반 시 ValueError
```

---

### `model/order.py`

```python
# Order 데이터 클래스
# 속성:
#   order_id      : str - 주문 고유 번호 (예: ORD-20260508-0001)
#   sample_id     : str - 주문 대상 시료 ID
#   customer_name : str - 고객명
#   quantity      : int - 주문 수량 (양수 > 0)
#   status        : str - 주문 상태 (허용 목록 내 값만 허용)
#
# 허용 status 목록:
#   RESERVED / REJECTED / PRODUCING / CONFIRMED / RELEASE
#
# 유효성 검증 (생성 시):
#   - quantity: <= 0 이면 ValueError
#   - status: 허용 목록에 없으면 ValueError
```

---

## 단위 테스트

### `tests/test_sample_model.py` (Phase 1과 동일, 7개)

| 테스트명 | 검증 내용 |
|---------|----------|
| `test_create_sample_success` | 정상 값으로 Sample 생성 성공 |
| `test_yield_rate_upper_bound` | yield_rate = 1.0 허용 |
| `test_yield_rate_zero_allowed` | yield_rate = 0.0 허용 (ValueError 미발생) |
| `test_yield_rate_over_one_raises` | yield_rate = 1.1 → ValueError |
| `test_avg_time_zero_raises` | avg_production_time = 0 → ValueError |
| `test_stock_negative_raises` | stock = -1 → ValueError |
| `test_sample_fields_stored_correctly` | 생성 후 각 필드 값 일치 확인 |

### `tests/test_order_model.py` (신규, 6개)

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

- [ ] `model/sample.py` Sample 클래스 구현 (Phase 1과 동일)
- [ ] `model/order.py` Order 클래스 구현
- [ ] Order 유효성 검증 2종 구현 (quantity, status)
- [ ] `tests/test_sample_model.py` 단위 테스트 7개 작성
- [ ] `tests/test_order_model.py` 단위 테스트 6개 작성
- [ ] `pytest` 실행 시 13개 전체 PASS
