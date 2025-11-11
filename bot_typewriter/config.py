"""Configuration helpers for the Typewriter automation bot."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, List, Optional


@dataclass
class CredentialConfig:
    """Credential information used for authentication."""

    username: str
    password: str


@dataclass
class SelectorConfig:
    """Selectors used to interact with the lesson UI."""

    username: str = "input[name='username'], input[type='email']"
    password: str = "input[name='password'], input[type='password']"
    login_button: str = "button[type='submit'], button:has-text('Login'), button:has-text('Anmelden')"
    next_button: str = (
        "button:has-text('Weiter'), button:has-text('Next'), button:has-text('Continue'), "
        "button:has-text('Fortsetzen')"
    )
    start_button: str = (
        "button:has-text('Start'), button:has-text('Beginnen'), button:has-text('Starten'), "
        "button:has-text('Weiter')"
    )
    lesson_text_candidates: List[str] = field(
        default_factory=lambda: [
            "[data-target-text]",
            ".lesson-text",
            ".exercise-text",
            ".typing-text",
            "article",
            "main",
        ]
    )
    text_input: str = "textarea, input[type='text'], div[contenteditable='true']"


@dataclass
class BotConfig:
    """Runtime options for the automation bot."""

    base_url: str
    credentials: CredentialConfig
    selectors: SelectorConfig = field(default_factory=SelectorConfig)
    headless: bool = True
    slow_mo_ms: int = 0
    storage_state: Optional[Path] = None
    download_dir: Optional[Path] = None
    max_lessons: Optional[int] = None

    @classmethod
    def from_args(cls, args: "Namespace") -> "BotConfig":
        return cls(
            base_url=args.base_url.rstrip("/"),
            credentials=CredentialConfig(username=args.username, password=args.password),
            headless=not args.show_browser,
            slow_mo_ms=args.slow_mo,
            storage_state=Path(args.storage_state) if args.storage_state else None,
            download_dir=Path(args.download_dir) if args.download_dir else None,
            max_lessons=args.max_lessons,
        )


def comma_separated(values: Iterable[str]) -> str:
    """Join a list of selectors into a single comma-separated string."""

    return ", ".join(values)
