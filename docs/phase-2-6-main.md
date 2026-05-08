# phase-2-6-main.md - main.py 통합

## 목표
Controller와 View를 연결하는 `main.py`를 구현하여
PRD.md 전체 6개 메뉴가 동작하는 JSON 영속 콘솔 앱을 완성한다.

---

## 구현 항목

### `main.py`

```python
# 진입점 및 메뉴 루프
#
# 초기화:
#   - config.py에서 파일 경로 로드
#   - SampleRepository(SAMPLES_FILE)
#   - OrderRepository(ORDERS_FILE)
#   - SampleController(sample_repo)
#   - OrderController(order_repo, sample_repo)
#   - ConsoleView()
#
# 메인 루프:
#   view.show_main_menu() → view.get_user_choice() → 분기
#
# ── 메뉴 [1] 시료 관리 ──
#   서브메뉴 루프 (view.show_sample_menu())
#   [1-1] 시료 등록
#         view.input_sample_data()
#         → sample_ctrl.add_sample()
#         → view.show_message("시료가 등록되었습니다.")
#         예외: ValueError → view.show_message(에러 메시지)
#   [1-2] 시료 목록 조회
#         sample_ctrl.get_all_samples()
#         → view.show_sample_list()
#   [1-3] 시료 검색
#         view.input_search_keyword()
#         → sample_ctrl.search_by_name()
#         → view.show_sample_list()
#   [1-0] 메인으로 돌아가기
#
# ── 메뉴 [2] 시료 주문 ──
#   view.input_order_data()
#   → order_ctrl.reserve_order()
#   → view.show_message("주문이 접수되었습니다. 주문번호: {order_id}")
#   예외: ValueError → view.show_message(에러 메시지)
#
# ── 메뉴 [3] 주문 승인/거절 ──
#   RESERVED 주문 목록 출력: order_ctrl.get_orders_by_status("RESERVED")
#   → view.show_order_list()
#   view.input_order_id()
#   승인/거절 선택:
#     [1] 승인 → order_ctrl.approve_order()
#               → view.show_message("승인 완료: {status}")
#     [2] 거절 → order_ctrl.reject_order()
#               → view.show_message("주문이 거절되었습니다.")
#   예외: ValueError → view.show_message(에러 메시지)
#
# ── 메뉴 [4] 모니터링 ──
#   주문 상태별 건수: order_ctrl.get_order_status_counts()
#   → view.show_order_status_summary()
#   재고 상태 계산 (main.py에서 직접):
#     samples = sample_ctrl.get_all_samples()
#     reserved_orders = order_ctrl.get_orders_by_status("RESERVED")
#     stock_status = {s.id: _calc_stock_state(s, reserved_orders) for s in samples}
#   → view.show_stock_summary(samples, stock_status)
#
# ── 메뉴 [5] 생산라인 ──
#   producing_orders = order_ctrl.get_production_queue()
#   production_info 계산 (main.py에서 직접):
#     각 주문에 대해:
#       sample = sample_ctrl.get_by_id(order.sample_id)
#       shortage = max(order.quantity - sample.stock, 0)
#       production_amount = order_ctrl._calculate_production_amount(shortage, sample.yield_rate)
#       estimated_time = sample.avg_production_time * production_amount
#   → view.show_production_status(production_info)
#   생산 완료 처리:
#     view.input_order_id()
#     → order_ctrl.complete_production()
#     → view.show_message("생산 완료 처리되었습니다.")
#
# ── 메뉴 [6] 출고 처리 ──
#   CONFIRMED 주문 목록 출력: order_ctrl.get_orders_by_status("CONFIRMED")
#   → view.show_order_list()
#   view.input_order_id()
#   → order_ctrl.release_order()
#   → view.show_message("출고 처리가 완료되었습니다.")
#   예외: ValueError → view.show_message(에러 메시지)
#
# ── 메뉴 [0] 종료 ──
#   view.show_message("종료합니다.") 후 루프 탈출
#
# ── 그 외 ──
#   view.show_message("잘못된 입력입니다.")
#
# ── 내부 헬퍼 (main.py 전용) ──
#   _calc_stock_state(sample, reserved_orders) -> str
#     - "고갈" : sample.stock == 0
#     - "부족" : 0 < sample.stock < 해당 시료의 RESERVED 총 수량
#     - "여유" : 그 외
```

---

## MVC + Repository 역할 분리 최종 확인

| 레이어 | 허용 | 금지 |
|--------|------|------|
| Model | 데이터 구조, 유효성 검증 | 상위 레이어 import |
| Repository | JSON I/O, Model 변환 | 비즈니스 로직, View import |
| Controller | Model·Repository 사용, 비즈니스 로직 | View import |
| View | 입출력, Model 타입 참조 | Controller·Repository import, 비즈니스 로직 |
| main.py | Controller·View 연결, 재고 상태 계산 | 복잡한 비즈니스 로직 직접 구현 |

---

## 통합 확인 시나리오 (수동 실행 체크리스트)

> main.py는 표준입력을 사용하므로 자동화 테스트 대상이 아님.
> 수동 실행으로 확인 후 해당 항목을 [x] 로 표시한다.

### 시나리오 1: 시료 관리
1. 앱 실행 → 메인 메뉴 출력 확인
2. `[1]` 선택 → 시료 관리 서브메뉴 출력 확인
3. `[1-1]` 시료 등록 → 정상 등록 메시지 확인
4. `[1-2]` 시료 목록 조회 → 등록한 시료 출력 확인
5. `[1-3]` 시료 검색 → 키워드 검색 결과 출력 확인
6. 앱 재시작 → 이전에 등록한 시료가 그대로 유지됨 확인 (영속성)

### 시나리오 2: 주문 접수 및 승인 (재고 충분)
1. `[2]` 시료 주문 → 주문 접수 → RESERVED 상태 주문 생성 확인
2. `[3]` 주문 승인/거절 → RESERVED 목록 출력 확인
3. 해당 주문 승인 → CONFIRMED 전환 확인, stock 감소 확인

### 시나리오 3: 주문 접수 및 승인 (재고 부족)
1. 재고보다 많은 수량으로 주문 접수
2. 승인 → PRODUCING 전환 확인
3. `[5]` 생산라인 → 해당 주문 생산 현황 출력 확인
4. 생산 완료 처리 → CONFIRMED 전환, stock 갱신 확인

### 시나리오 4: 출고 처리
1. CONFIRMED 주문에 대해 `[6]` 출고 처리 → RELEASE 전환 확인

### 시나리오 5: 주문 거절
1. RESERVED 주문 거절 → REJECTED 전환 확인
2. `[4]` 모니터링 → REJECTED 주문이 집계에서 제외됨 확인

### 시나리오 6: 모니터링
1. `[4]` 모니터링 → 상태별 주문 건수 출력 확인
2. 재고 상태 (여유/부족/고갈) 정확하게 표기됨 확인

---

## 체크리스트

- [ ] `main.py` 구현 (전체 메뉴 루프 + MVC 연결)
- [ ] `[1]` 시료 관리 서브메뉴 동작 확인 (등록/목록/검색)
- [ ] `[2]` 시료 주문 동작 확인
- [ ] `[3]` 주문 승인 (재고 충분) 동작 확인
- [ ] `[3]` 주문 승인 (재고 부족 → PRODUCING) 동작 확인
- [ ] `[3]` 주문 거절 동작 확인
- [ ] `[4]` 모니터링 (주문 상태별 건수 + 재고 상태) 동작 확인
- [ ] `[5]` 생산라인 현황 출력 및 생산 완료 처리 동작 확인
- [ ] `[6]` 출고 처리 동작 확인
- [ ] `[0]` 종료 동작 확인
- [ ] 잘못된 입력 처리 확인
- [ ] 앱 재시작 후 데이터 영속성 확인
- [ ] 전체 단위 테스트 46개 PASS 확인
- [ ] MVC + Repository 역할 분리 원칙 최종 확인
