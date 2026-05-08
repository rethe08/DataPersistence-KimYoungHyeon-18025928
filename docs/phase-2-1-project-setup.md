# phase-2-1-project-setup.md - 프로젝트 초기 구조 설정

## 목표
Phase 2 폴더 구조와 설정 파일을 생성한다.
코드 구현은 하지 않으며, 구조와 설정 파일만 완성한다.

---

## 구현 항목

### 생성할 파일 및 폴더

```
2_DataPersistence-yhyeon08.kim-18025928/
├── model/
│   └── __init__.py          # 빈 파일
├── repository/
│   └── __init__.py          # 빈 파일
├── controller/
│   └── __init__.py          # 빈 파일
├── view/
│   └── __init__.py          # 빈 파일
├── data/                    # JSON 저장 폴더 (빈 폴더, .gitkeep 포함)
│   └── .gitkeep
├── tests/
│   └── __init__.py          # 빈 파일
├── docs/                    # 이미 존재 (Phase 2-1에서 신규 생성하지 않음)
├── main.py                  # 빈 파일 (Phase 2-6에서 내용 작성)
├── config.py
├── requirements.txt
└── .gitignore
```

> `main.py`는 Phase 2-1에서 빈 파일로 생성만 하고, 실제 내용은 Phase 2-6에서 작성한다.
> `docs/`는 개발 문서 작성 시 이미 생성되었으므로 Phase 2-1에서 신규 생성하지 않는다.

---

### `config.py`

```python
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
SAMPLES_FILE = DATA_DIR / "samples.json"
ORDERS_FILE = DATA_DIR / "orders.json"
```

> `pathlib.Path(__file__).parent` 방식을 사용하여 실행 디렉토리(cwd)에 관계없이
> 항상 프로젝트 루트를 기준으로 경로를 결정한다.

---

### `requirements.txt`

```
pytest==8.3.5
```

---

### `.gitignore`

```
__pycache__/
*.pyc
*.pyo
.pytest_cache/
*.egg-info/
dist/
build/
.venv/
venv/
data/*.json
```

> `data/*.json`: 런타임에 생성되는 실제 데이터 파일이 git에 포함되지 않도록 제외한다.
> `.gitkeep`은 빈 data/ 폴더 자체를 git에서 추적하기 위해 유지한다.

---

## 주문번호 생성 로직 위치

주문번호(`ORD-YYYYMMDD-XXXX`) 자동 생성 로직은 Phase 2-1 범위(구조 설정)에 포함되지 않는다.
`OrderController.reserve_order()` 내부에서 구현하며, Phase 2-4(Controller 구현)에서 다룬다.

---

## 체크리스트

- [x] model/ 폴더 및 `__init__.py` 생성
- [x] repository/ 폴더 및 `__init__.py` 생성
- [x] controller/ 폴더 및 `__init__.py` 생성
- [x] view/ 폴더 및 `__init__.py` 생성
- [x] data/ 폴더 및 `.gitkeep` 생성
- [x] tests/ 폴더 및 `__init__.py` 생성
- [x] docs/ 폴더 존재 확인 (신규 생성 불필요)
- [x] `main.py` 빈 파일 생성
- [x] `config.py` 작성 (pathlib 기반 절대 경로)
- [x] `requirements.txt` 작성
- [x] `.gitignore` 작성
- [x] `pytest` 설치 및 실행 확인
  - `pytest tests/` 실행 시 exit code 0 (no tests collected) 또는 exit code 5 를 성공으로 간주
