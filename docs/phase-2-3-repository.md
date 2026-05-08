# phase-2-3-repository.md - Repository 구현

## 목표
JSON 파일을 통한 데이터 영속성을 담당하는 Repository 레이어를 구현하고 단위 테스트로 검증한다.
Repository는 파일 I/O와 Model 변환만 담당하며, 비즈니스 로직을 포함하지 않는다.

---

## 구현 항목

### `repository/json_handler.py`

공통 JSON 파일 I/O 유틸리티.

```python
# JsonHandler 클래스
# 역할: JSON 파일 읽기/쓰기 래퍼
#
# 메서드:
#   load(filepath: str) -> dict
#     - 파일이 존재하면 JSON 파싱 후 dict 반환
#     - 파일이 없으면 빈 dict {} 반환
#
#   save(filepath: str, data: dict) -> None
#     - data를 JSON 파일로 저장 (덮어쓰기)
#     - 부모 디렉토리가 없으면 자동 생성
```

---

### `repository/sample_repository.py`

```python
# SampleRepository 클래스
# 역할: Sample 엔티티의 JSON CRUD
#
# 생성자:
#   __init__(filepath: str)
#     - filepath: samples.json 경로
#
# 메서드:
#   save(sample: Sample) -> None
#     - 기존 데이터에 sample 추가 또는 덮어쓰기 (id 기준)
#
#   find_by_id(id: str) -> Sample | None
#     - id에 해당하는 Sample 반환
#     - 없으면 None 반환
#
#   find_all() -> list[Sample]
#     - 저장된 전체 Sample 목록 반환 (저장 순서 유지)
#
#   update(sample: Sample) -> None
#     - 동일 id의 Sample 데이터 갱신
#     - id가 없으면 ValueError
#
#   delete(id: str) -> None
#     - id에 해당하는 Sample 삭제
#     - id가 없으면 ValueError
```

---

### `repository/order_repository.py`

> PRD.md에 주문 삭제 기능이 없으므로 OrderRepository는 Delete를 구현하지 않는다. (CRU만 구현)

```python
# OrderRepository 클래스
# 역할: Order 엔티티의 JSON CRU (Create/Read/Update)
#       PRD.md에 주문 삭제 기능이 없으므로 Delete는 구현하지 않음
#
# 생성자:
#   __init__(filepath: str)
#     - filepath: orders.json 경로
#
# 메서드:
#   save(order: Order) -> None
#     - 기존 데이터에 order 추가 또는 덮어쓰기 (order_id 기준)
#
#   find_by_id(order_id: str) -> Order | None
#     - order_id에 해당하는 Order 반환
#     - 없으면 None 반환
#
#   find_all() -> list[Order]
#     - 저장된 전체 Order 목록 반환 (저장 순서 유지 — 삽입 순서 FIFO)
#
#   find_by_status(status: str) -> list[Order]
#     - 특정 status를 가진 Order 목록 반환
#     - 반환 순서: 저장 순서(삽입 순서) 유지 — FIFO 보장
#       (PRD.md 5.5.4 생산 큐 FIFO 스케줄링을 Repository 레이어에서 보장)
#
#   update(order: Order) -> None
#     - 동일 order_id의 Order 데이터 갱신
#     - order_id가 없으면 ValueError
```

---

## 의존 관계

- `json_handler.JsonHandler` 사용
- `model.sample.Sample` / `model.order.Order` 사용
- Controller·View import 금지
- 비즈니스 로직 포함 금지

---

## JSON 저장 포맷

### samples.json
```json
{
  "S-001": {
    "id": "S-001",
    "name": "실리콘 웨이퍼-8인치",
    "avg_production_time": 1.5,
    "yield_rate": 0.9,
    "stock": 100
  },
  "S-002": {
    "id": "S-002",
    "name": "GaN 에피택셜-4인치",
    "avg_production_time": 0.8,
    "yield_rate": 0.85,
    "stock": 50
  }
}
```

### orders.json
```json
{
  "ORD-20260508-0001": {
    "order_id": "ORD-20260508-0001",
    "sample_id": "S-001",
    "customer_name": "삼성전자 파운드리",
    "quantity": 50,
    "status": "RESERVED"
  }
}
```

---

## 단위 테스트

> 테스트는 pytest의 `tmp_path` fixture를 사용하여 실제 `data/` 폴더를 오염시키지 않는다.

### `tests/test_sample_repository.py` (6개)

| 테스트명 | 검증 내용 |
|---------|----------|
| `test_save_and_find_by_id` | save 후 find_by_id로 동일 Sample 반환 |
| `test_find_all_returns_all` | 복수 save 후 find_all 건수 및 내용 확인 |
| `test_update_stock` | update 후 변경된 stock 값 반영 확인 |
| `test_delete_removes_sample` | delete 후 find_by_id → None 반환 |
| `test_find_by_id_not_exists_returns_none` | 미존재 id → None 반환 |
| `test_persistence_across_instances` | 인스턴스 A로 저장 → 인스턴스 B로 로드 성공 |

### `tests/test_order_repository.py` (5개)

| 테스트명 | 검증 내용 |
|---------|----------|
| `test_save_and_find_by_id` | save 후 find_by_id로 동일 Order 반환 |
| `test_find_all_returns_all` | 복수 save 후 find_all 건수 확인 |
| `test_find_by_status` | 특정 status Order만 필터링 반환 (삽입 순서 FIFO 보장 확인) |
| `test_update_status` | update 후 변경된 status 값 반영 확인 |
| `test_find_by_id_not_exists_returns_none` | 미존재 order_id → None 반환 |

---

## 체크리스트

- [x] `repository/json_handler.py` JsonHandler 구현 (load/save, 파일 미존재 시 빈 dict)
- [x] `repository/sample_repository.py` SampleRepository 구현 (save/find_by_id/find_all/update/delete)
- [x] `repository/order_repository.py` OrderRepository 구현 (save/find_by_id/find_all/find_by_status/update)
- [x] Repository 내부에서 비즈니스 로직 없음 확인
- [x] `tests/test_sample_repository.py` 단위 테스트 6개 작성
- [x] `tests/test_order_repository.py` 단위 테스트 5개 작성
- [x] `pytest` 실행 시 11개 전체 PASS (누적 25개)
- [x] 테스트가 실제 `data/` 폴더를 오염시키지 않음 확인
