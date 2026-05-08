from model.sample import Sample
from repository.json_handler import JsonHandler


class SampleRepository:
    """Sample 엔티티의 JSON CRUD를 담당한다."""

    def __init__(self, filepath) -> None:
        """
        Args:
            filepath: samples.json 경로
        """
        self._filepath = filepath
        self._handler = JsonHandler()

    def save(self, sample: Sample) -> None:
        """기존 데이터에 sample 추가 또는 덮어쓰기 (id 기준)."""
        data = self._handler.load(self._filepath)
        data[sample.id] = {
            "id": sample.id,
            "name": sample.name,
            "avg_production_time": sample.avg_production_time,
            "yield_rate": sample.yield_rate,
            "stock": sample.stock,
        }
        self._handler.save(self._filepath, data)

    def find_by_id(self, id: str) -> Sample | None:
        """id에 해당하는 Sample 반환. 없으면 None 반환."""
        data = self._handler.load(self._filepath)
        record = data.get(id)
        if record is None:
            return None
        return self._to_sample(record)

    def find_all(self) -> list[Sample]:
        """저장된 전체 Sample 목록 반환 (저장 순서 유지)."""
        data = self._handler.load(self._filepath)
        return [self._to_sample(record) for record in data.values()]

    def update(self, sample: Sample) -> None:
        """동일 id의 Sample 데이터 갱신. id가 없으면 ValueError."""
        data = self._handler.load(self._filepath)
        if sample.id not in data:
            raise ValueError(f"Sample with id '{sample.id}' not found.")
        data[sample.id] = {
            "id": sample.id,
            "name": sample.name,
            "avg_production_time": sample.avg_production_time,
            "yield_rate": sample.yield_rate,
            "stock": sample.stock,
        }
        self._handler.save(self._filepath, data)

    def delete(self, id: str) -> None:
        """id에 해당하는 Sample 삭제. id가 없으면 ValueError."""
        data = self._handler.load(self._filepath)
        if id not in data:
            raise ValueError(f"Sample with id '{id}' not found.")
        del data[id]
        self._handler.save(self._filepath, data)

    @staticmethod
    def _to_sample(record: dict) -> Sample:
        return Sample(
            id=record["id"],
            name=record["name"],
            avg_production_time=record["avg_production_time"],
            yield_rate=record["yield_rate"],
            stock=record["stock"],
        )
