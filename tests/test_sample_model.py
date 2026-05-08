import pytest

from model.sample import Sample


class TestSampleModel:
    def test_create_sample_success(self):
        """정상 값으로 Sample 생성 성공."""
        sample = Sample(
            id="S-001",
            name="실리콘 웨이퍼-8인치",
            avg_production_time=1.5,
            yield_rate=0.9,
            stock=100,
        )
        assert sample is not None

    def test_yield_rate_upper_bound(self):
        """yield_rate = 1.0 은 허용된다."""
        sample = Sample(
            id="S-002",
            name="테스트 시료",
            avg_production_time=1.0,
            yield_rate=1.0,
            stock=0,
        )
        assert sample.yield_rate == 1.0

    def test_yield_rate_zero_allowed(self):
        """yield_rate = 0.0 은 허용된다 (ValueError 미발생)."""
        sample = Sample(
            id="S-003",
            name="테스트 시료",
            avg_production_time=1.0,
            yield_rate=0.0,
            stock=0,
        )
        assert sample.yield_rate == 0.0

    def test_yield_rate_over_one_raises(self):
        """yield_rate = 1.1 → ValueError."""
        with pytest.raises(ValueError):
            Sample(
                id="S-004",
                name="테스트 시료",
                avg_production_time=1.0,
                yield_rate=1.1,
                stock=0,
            )

    def test_yield_rate_below_zero_raises(self):
        """yield_rate = -0.1 → ValueError."""
        with pytest.raises(ValueError):
            Sample(
                id="S-005",
                name="테스트 시료",
                avg_production_time=1.0,
                yield_rate=-0.1,
                stock=0,
            )

    def test_avg_time_zero_raises(self):
        """avg_production_time = 0 → ValueError."""
        with pytest.raises(ValueError):
            Sample(
                id="S-006",
                name="테스트 시료",
                avg_production_time=0,
                yield_rate=0.5,
                stock=0,
            )

    def test_stock_negative_raises(self):
        """stock = -1 → ValueError."""
        with pytest.raises(ValueError):
            Sample(
                id="S-007",
                name="테스트 시료",
                avg_production_time=1.0,
                yield_rate=0.5,
                stock=-1,
            )

    def test_sample_fields_stored_correctly(self):
        """생성 후 각 필드 값이 전달한 값과 일치한다."""
        sample = Sample(
            id="S-008",
            name="갈륨비소 웨이퍼",
            avg_production_time=2.5,
            yield_rate=0.75,
            stock=50,
        )
        assert sample.id == "S-008"
        assert sample.name == "갈륨비소 웨이퍼"
        assert sample.avg_production_time == 2.5
        assert sample.yield_rate == 0.75
        assert sample.stock == 50
