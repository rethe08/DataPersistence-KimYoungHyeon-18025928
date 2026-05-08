import pytest

from model.sample import Sample
from repository.sample_repository import SampleRepository


def make_sample(id="S-001", name="실리콘 웨이퍼-8인치", avg_production_time=1.5,
                yield_rate=0.9, stock=100) -> Sample:
    return Sample(
        id=id,
        name=name,
        avg_production_time=avg_production_time,
        yield_rate=yield_rate,
        stock=stock,
    )


class TestSampleRepository:
    def test_save_and_find_by_id(self, tmp_path):
        """save 후 find_by_id로 동일 Sample 반환."""
        filepath = tmp_path / "samples.json"
        repo = SampleRepository(filepath)
        sample = make_sample()

        repo.save(sample)
        result = repo.find_by_id("S-001")

        assert result is not None
        assert result.id == "S-001"
        assert result.name == "실리콘 웨이퍼-8인치"
        assert result.avg_production_time == 1.5
        assert result.yield_rate == 0.9
        assert result.stock == 100

    def test_find_all_returns_all(self, tmp_path):
        """복수 save 후 find_all 건수 및 내용 확인."""
        filepath = tmp_path / "samples.json"
        repo = SampleRepository(filepath)
        sample1 = make_sample(id="S-001", name="시료A")
        sample2 = make_sample(id="S-002", name="시료B")
        sample3 = make_sample(id="S-003", name="시료C")

        repo.save(sample1)
        repo.save(sample2)
        repo.save(sample3)
        results = repo.find_all()

        assert len(results) == 3
        ids = [s.id for s in results]
        assert "S-001" in ids
        assert "S-002" in ids
        assert "S-003" in ids

    def test_update_stock(self, tmp_path):
        """update 후 변경된 stock 값 반영 확인."""
        filepath = tmp_path / "samples.json"
        repo = SampleRepository(filepath)
        sample = make_sample(stock=100)
        repo.save(sample)

        updated = Sample(
            id=sample.id,
            name=sample.name,
            avg_production_time=sample.avg_production_time,
            yield_rate=sample.yield_rate,
            stock=200,
        )
        repo.update(updated)

        result = repo.find_by_id("S-001")
        assert result is not None
        assert result.stock == 200

    def test_delete_removes_sample(self, tmp_path):
        """delete 후 find_by_id → None 반환."""
        filepath = tmp_path / "samples.json"
        repo = SampleRepository(filepath)
        sample = make_sample()
        repo.save(sample)

        repo.delete("S-001")

        result = repo.find_by_id("S-001")
        assert result is None

    def test_find_by_id_not_exists_returns_none(self, tmp_path):
        """미존재 id → None 반환."""
        filepath = tmp_path / "samples.json"
        repo = SampleRepository(filepath)

        result = repo.find_by_id("S-999")

        assert result is None

    def test_persistence_across_instances(self, tmp_path):
        """인스턴스 A로 저장 → 인스턴스 B로 로드 성공."""
        filepath = tmp_path / "samples.json"
        repo_a = SampleRepository(filepath)
        sample = make_sample(id="S-001", name="영속성 시료", stock=77)
        repo_a.save(sample)

        repo_b = SampleRepository(filepath)
        result = repo_b.find_by_id("S-001")

        assert result is not None
        assert result.name == "영속성 시료"
        assert result.stock == 77
