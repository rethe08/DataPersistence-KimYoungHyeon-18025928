from model.sample import Sample
from repository.sample_repository import SampleRepository


class SampleController:
    """Sample 비즈니스 로직을 담당한다. Repository를 통해 데이터를 영속화한다."""

    def __init__(self, sample_repo: SampleRepository) -> None:
        self._repo = sample_repo

    def add_sample(
        self,
        id: str,
        name: str,
        avg_production_time: float,
        yield_rate: float,
        stock: int,
    ) -> Sample:
        """새로운 Sample을 등록한다.

        Args:
            id: 시료 고유 ID
            name: 시료 이름
            avg_production_time: 평균 생산시간 (min/ea), 양수여야 함
            yield_rate: 수율 (0.0 이상 ~ 1.0 이하)
            stock: 현재 재고 수량 (0 이상)

        Returns:
            생성된 Sample 객체

        Raises:
            ValueError: 중복 ID가 존재하는 경우
        """
        if self._repo.find_by_id(id) is not None:
            raise ValueError(f"Sample with id '{id}' already exists.")
        sample = Sample(
            id=id,
            name=name,
            avg_production_time=avg_production_time,
            yield_rate=yield_rate,
            stock=stock,
        )
        self._repo.save(sample)
        return sample

    def get_all_samples(self) -> list:
        """저장된 전체 Sample 목록을 반환한다 (등록 순서 유지)."""
        return self._repo.find_all()

    def search_by_name(self, keyword: str) -> list:
        """name에 keyword가 포함된 Sample 목록을 반환한다 (대소문자 무시).

        Args:
            keyword: 검색 키워드

        Returns:
            매칭된 Sample 목록. 없으면 빈 리스트.
        """
        keyword_lower = keyword.lower()
        return [
            sample
            for sample in self._repo.find_all()
            if keyword_lower in sample.name.lower()
        ]

    def get_by_id(self, id: str):
        """id에 해당하는 Sample을 반환한다. 없으면 None 반환.

        Args:
            id: 시료 고유 ID

        Returns:
            Sample 객체 또는 None
        """
        return self._repo.find_by_id(id)

    def update_stock(self, id: str, delta: int) -> None:
        """해당 Sample의 stock에 delta를 더한다.

        Args:
            id: 시료 고유 ID
            delta: stock 변화량 (양수: 증가, 음수: 감소)

        Raises:
            ValueError: id가 존재하지 않는 경우
            ValueError: 갱신 후 stock이 음수인 경우
        """
        sample = self._repo.find_by_id(id)
        if sample is None:
            raise ValueError(f"Sample with id '{id}' not found.")
        new_stock = sample.stock + delta
        if new_stock < 0:
            raise ValueError(
                f"stock cannot be negative: current={sample.stock}, delta={delta}, result={new_stock}"
            )
        sample.stock = new_stock
        self._repo.update(sample)
