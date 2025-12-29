"""Git operations (placeholder implementation)."""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path
from typing import Iterable

logger = logging.getLogger("yardmaster")


class GitService:
    def _run(self, args: list[str]) -> subprocess.CompletedProcess[str]:
        """Run a git command and return the completed process."""
        logger.debug("git %s", " ".join(args))
        return subprocess.run(["git", *args], check=True, capture_output=True, text=True)

    def ensure_repo(self) -> None:
        """Ensure the current working directory is inside a git repository."""
        try:
            self._run(["rev-parse", "--is-inside-work-tree"])
        except subprocess.CalledProcessError as exc:
            raise RuntimeError("Not a git repository.") from exc

    def tag_exists(self, tag: str) -> bool:
        """Return True if a tag exists locally."""
        try:
            self._run(["rev-parse", "--verify", f"refs/tags/{tag}"])
        except subprocess.CalledProcessError:
            return False
        return True

    def add_paths(self, paths: Iterable[Path]) -> None:
        """Stage specific paths for commit."""
        self.ensure_repo()
        str_paths = [str(p) for p in paths]
        self._run(["add", "--", *str_paths])

    def commit_paths(self, paths: Iterable[Path], message: str) -> None:
        """Commit specific paths with the provided message."""
        self.ensure_repo()
        str_paths = [str(p) for p in paths]
        self._run(["commit", "-m", message, "--", *str_paths])

    def paths_changed(self, paths: Iterable[Path]) -> bool:
        """Return True if the provided paths have any changes."""
        self.ensure_repo()
        str_paths = [str(p) for p in paths]
        result = self._run(["status", "--porcelain", "--", *str_paths])
        return bool(result.stdout.strip())

    def create_tag(self, tag: str, message: str, force: bool = False) -> None:
        """Create an annotated tag, optionally replacing an existing one."""
        self.ensure_repo()
        args = ["tag", "-a"]
        if force:
            args.append("-f")
        args.extend([tag, "-m", message])
        self._run(args)

    def get_remote_url(self, remote: str) -> str:
        """Return the URL for a named remote."""
        self.ensure_repo()
        result = self._run(["remote", "get-url", remote])
        return result.stdout.strip()

    def push_ref(self, remote: str, ref: str) -> None:
        """Push a ref (branch or tag) to the given remote."""
        self.ensure_repo()
        self._run(["push", remote, ref])
