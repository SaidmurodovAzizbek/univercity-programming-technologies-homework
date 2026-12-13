from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Notification:
    recipient: str
    subject: str
    body: str
