import pytest

from model.sample import Sample
from repository.sample_repository import SampleRepository
from controller.sample_controller import SampleController


def make_controller(tmp_path):
    """임시 파일 경로를 사용해 SampleController 인스턴스를 반환한다."""
    filepath = tmp_path / "samples.json"
    repo = SampleRepository(filepath)
    return SampleController(repo)


class TestSampleController:
    def test_add_sample_success(self, tmp_path):
        """정상 시료 추가 후 반환값이 올바른지 확인한다."""
        ctrl = make_controller(tmp_path)
        result = ctrl.add_sample(
            id="S-001",
            name="실리콘 웨이퍼-8인치",
            avg_production_time=1.5,
            yield_rate=0.9,
            stock=100,
        )
        assert isinstance(result, Sample)
        assert result.id == "S-001"
        assert result.name == "실리콘 웨이퍼-8인치"
        assert result.avg_production_time == 1.5
        assert result.yield_rate == 0.9
        assert result.stock == 100

    def test_add_sample_duplicate_id_raises(self, tmp_path):
        """동일 ID로 시료를 두 번 추가하면 ValueError가 발생해야 한다."""
        ctrl = make_controller(tmp_path)
        ctrl.add_sample(
            id="S-001",
            name="실리콘 웨이퍼-8인치",
            avg_production_time=1.5,
            yield_rate=0.9,
            stock=100,
        )
        with pytest.raises(ValueError):
            ctrl.add_sample(
                id="S-001",
                name="중복 시료",
                avg_production_time=2.0,
                yield_rate=0.8,
                stock=50,
            )

    def test_get_all_samples(self, tmp_path):
        """복수 시료 추가 후 get_all_samples가 전체 목록을 반환하는지 확인한다."""
        ctrl = make_controller(tmp_path)
        ctrl.add_sample("S-001", "시료A", 1.0, 0.9, 10)
        ctrl.add_sample("S-002", "시료B", 2.0, 0.8, 20)
        ctrl.add_sample("S-003", "시료C", 3.0, 0.7, 30)

        results = ctrl.get_all_samples()

        assert len(results) == 3
        ids = [s.id for s in results]
        assert "S-001" in ids
        assert "S-002" in ids
        assert "S-003" in ids

    def test_search_by_name_found(self, tmp_path):
        """키워드가 포함된 시료가 존재하면 해당 목록을 반환해야 한다."""
        ctrl = make_controller(tmp_path)
        ctrl.add_sample("S-001", "실리콘 웨이퍼-8인치", 1.5, 0.9, 100)
        ctrl.add_sample("S-002", "갈륨 비화물", 2.0, 0.8, 50)
        ctrl.add_sample("S-003", "실리콘 질화물", 1.0, 0.85, 30)

        results = ctrl.search_by_name("실리콘")

        assert len(results) == 2
        ids = [s.id for s in results]
        assert "S-001" in ids
        assert "S-003" in ids

    def test_search_by_name_not_found(self, tmp_path):
        """키워드에 해당하는 시료가 없으면 빈 리스트를 반환해야 한다."""
        ctrl = make_controller(tmp_path)
        ctrl.add_sample("S-001", "실리콘 웨이퍼-8인치", 1.5, 0.9, 100)

        results = ctrl.search_by_name("없는키워드XYZ")

        assert results == []

    def test_update_stock_changes_value(self, tmp_path):
        """delta 적용 후 stock 값이 올바르게 변경되는지 확인한다."""
        ctrl = make_controller(tmp_path)
        ctrl.add_sample("S-001", "실리콘 웨이퍼-8인치", 1.5, 0.9, 100)

        ctrl.update_stock("S-001", -30)

        sample = ctrl.get_by_id("S-001")
        assert sample.stock == 70

        ctrl.update_stock("S-001", 50)
        sample = ctrl.get_by_id("S-001")
        assert sample.stock == 120
