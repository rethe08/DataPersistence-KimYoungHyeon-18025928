# phase-2-data-persistence.md - 데이터 영속성 처리 (개요)

## 개요
- 목적: JSON 파일 기반 CRUD 구현 및 PRD.md 전체 6개 메뉴 기능 완성
- 폴더: `2_DataPersistence-yhyeon08.kim-18025928/`
- 데이터: JSON 파일 영속성 (samples.json, orders.json)
- Phase 1 대비 확장: Order 모델 추가, Repository 레이어 신설, 전체 PRD 메뉴 구현

---

## Sub-Phase 목록

| Sub-Phase | 이름 | 세부 문서 | 상태 |
|-----------|------|-----------|------|
| 2-1 | 프로젝트 초기 구조 설정 | phase-2-1-project-setup.md | 완료 |
| 2-2 | Model 구현 | phase-2-2-model.md | 완료 |
| 2-3 | Repository 구현 | phase-2-3-repository.md | 완료 |
| 2-4 | Controller 구현 | phase-2-4-controller.md | 완료 |
| 2-5 | View 구현 | phase-2-5-view.md | 완료 |
| 2-6 | main.py 통합 | phase-2-6-main.md | 완료 |

---

## 최종 디렉토리 구조 (전체 완성 시)

```
2_DataPersistence-yhyeon08.kim-18025928/
├── model/
│   ├── __init__.py
│   ├── sample.py
│   └── order.py
├── repository/
│   ├── __init__.py
│   ├── json_handler.py
│   ├── sample_repository.py
│   └── order_repository.py
├── controller/
│   ├── __init__.py
│   ├── sample_controller.py
│   └── order_controller.py
├── view/
│   ├── __init__.py
│   └── console_view.py
├── data/
│   ├── samples.json
│   └── orders.json
├── tests/
│   ├── __init__.py
│   ├── test_sample_model.py
│   ├── test_order_model.py
│   ├── test_sample_repository.py
│   ├── test_order_repository.py
│   ├── test_sample_controller.py
│   ├── test_order_controller.py
│   └── test_console_view.py
├── docs/
│   ├── phase-2-data-persistence.md  (본 파일)
│   ├── phase-2-1-project-setup.md
│   ├── phase-2-2-model.md
│   ├── phase-2-3-repository.md
│   ├── phase-2-4-controller.md
│   ├── phase-2-5-view.md
│   └── phase-2-6-main.md
├── main.py
├── config.py
├── requirements.txt
└── .gitignore
```

---

## 레이어 구조

```
[사용자]
   ↕ 입출력
 View
   ↕
main.py ─── Controller ─── Repository ─── JSON 파일
                  ↓
                Model
```

---

## PRD.md 대비 구현 범위

| PRD 메뉴 | Phase 1 | Phase 2 |
|----------|:-------:|:-------:|
| 시료 관리 (등록/목록/검색) | ✓ 인메모리 | ✓ JSON 영속 |
| 시료 주문 | - | ✓ |
| 주문 승인/거절 | - | ✓ |
| 모니터링 | - | ✓ |
| 생산라인 | - | ✓ |
| 출고 처리 | - | ✓ |

---

## JSON 데이터 포맷 (Phase 3, 4와 공유)

### samples.json
```json
{
  "S-001": {
    "id": "S-001",
    "name": "실리콘 웨이퍼-8인치",
    "avg_production_time": 1.5,
    "yield_rate": 0.9,
    "stock": 100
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

## MVC + Repository 역할 분리 원칙

| 레이어 | 허용 | 금지 |
|--------|------|------|
| Model | 데이터 구조, 유효성 검증 | Controller·Repository·View import |
| Repository | JSON 파일 I/O, Model 변환 | Controller·View import, 비즈니스 로직 |
| Controller | Model·Repository 사용, 비즈니스 로직 | View import |
| View | 입출력, Model 타입 참조 | Controller·Repository import, 비즈니스 로직 |
| main.py | Controller·View 연결, 재고 상태 판정(_calc_stock_state), 생산량 표시용 계산(math.ceil) | 복잡한 비즈니스 로직 직접 구현 |

---

## 총 단위 테스트 목표

| 파일 | 테스트 수 |
|------|----------|
| test_sample_model.py | 8 |
| test_order_model.py | 6 |
| test_sample_repository.py | 6 |
| test_order_repository.py | 5 |
| test_sample_controller.py | 6 |
| test_order_controller.py | 8 |
| test_console_view.py | 8 |
| **합계** | **47** |
