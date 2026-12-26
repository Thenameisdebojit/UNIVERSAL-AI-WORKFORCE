from abc import ABC, abstractmethod
from .ranking import RankingInput


class AgentSelector(ABC):
    """Ranking provider interface. No default ranking is provided without evidence."""
    @abstractmethod
    def rank(self, candidates: list[RankingInput]) -> list[RankingInput]: ...
