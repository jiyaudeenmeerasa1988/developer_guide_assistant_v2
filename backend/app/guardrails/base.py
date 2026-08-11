from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class GuardrailResult:
    allowed: bool
    reason: str = ""


class Guardrail(ABC):
    @abstractmethod
    def check(self, text: str) -> GuardrailResult:
        raise NotImplementedError
