import json
from pathlib import Path


class JsonHandler:
    """JSON 파일 읽기/쓰기 유틸리티."""

    def load(self, filepath) -> dict:
        """파일이 존재하면 JSON 파싱 후 dict 반환. 파일이 없으면 빈 dict {} 반환."""
        path = Path(filepath)
        if not path.exists():
            return {}
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def save(self, filepath, data: dict) -> None:
        """data를 JSON 파일로 저장 (덮어쓰기). 부모 디렉토리가 없으면 자동 생성."""
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
