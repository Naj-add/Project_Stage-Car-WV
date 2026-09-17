from dataclasses import dataclass


@dataclass
class AIResult:

    success: bool

    result: dict

    message: str = ""