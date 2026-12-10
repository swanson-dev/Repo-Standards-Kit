"""`standards update` — reconcile a vendored kit against the running version.

Non-destructive: downstream edits never get clobbered. Conflicts are written as
`<rel>.kit-<version>` sidecars and reported. See ADR-0009 / ADR-0010.
"""
from __future__ import annotations

import difflib
import shutil
from pathlib import Path

from standards.__about__ import __version__
from standards.managed import block_hash, find_block, splice_block
from standards.manifest import AGENTS, classify, iter_payload, recorded_agents
from standards.marker import MARKER_NAME, read_marker, sha256_file, write_marker
from standards.payload import payload_root

REPORT_KEYS = ("updated", "unchanged", "spliced", "conflicts", "added", "removed")


def _empty_report() -> dict[str, list[str]]:
    return {k: [] for k in REPORT_KEYS}


def _sidecar(target: Path, rel: str, src_full: Path, dry_run: bool) -> None:
    if dry_run:
        return
    dest = target / f"{rel}.kit-{__version__}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src_full, dest)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


def _record(diffs: dict[str, str] | None, rel: str, dest: Path, new_text: str) -> None:
    """Store a unified diff of `dest` as it is now against what the kit would write."""
    if diffs is None:
        return
    old = _read(dest)
    diffs[rel] = "".join(difflib.unified_diff(
        old.splitlines(keepends=True), new_text.splitlines(keepends=True),
        fromfile=f"a/{rel}" if dest.exists() else "/dev/null", tofile=f"b/{rel}"))


def run_update(target: Path, *, dry_run: bool = False,
               diffs: dict[str, str] | None = None) -> dict[str, list[str]]:
    """Reconcile `target` against the payload. Returns a report keyed by REPORT_KEYS.

    With `diffs`, fills it with a unified diff per changed path (updated, spliced,
    added, and conflicts as your file against the kit's). Unchanged paths get none.

    Raises FileNotFoundError if `target` has no adoption marker.
    """
    target = Path(target)
    marker = read_marker(target)
    if marker is None:
        raise FileNotFoundError(
            f"{target / MARKER_NAME} not found; run `standards init` first"
        )
    if not marker.get("profiles"):  # before any writes: a profile-less marker can't
        raise ValueError(f"{MARKER_NAME} has no profile; re-adopt the repo")  # be reconciled

    src_root = payload_root()
    report = _empty_report()
    tracked = dict(marker.get("tracked", {}))
    managed = dict(marker.get("managed", {}))
    seen: set[str] = set()
    # Follow the recorded choice, never this machine. Markers from before the
    # choice existed, or with a broken value, keep Claude's file, which every host reads.
    agents = recorded_agents(marker.get("agents")) or AGENTS

    for full, rel in iter_payload(src_root, agents):
        cls = classify(rel)
        if cls == "scaffold-once-source":
            continue
        seen.add(rel)
        dest = target / rel

        if cls == "kit-tracked":
            if not dest.exists():
                _record(diffs, rel, dest, _read(full))
                if not dry_run:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(full, dest)
                    tracked[rel] = sha256_file(dest)
                report["added"].append(rel)
                continue
            dest_hash = sha256_file(dest)
            src_hash = sha256_file(full)
            if dest_hash == src_hash:
                tracked[rel] = dest_hash
                report["unchanged"].append(rel)
            elif dest_hash == tracked.get(rel):   # untouched since last sync
                _record(diffs, rel, dest, _read(full))
                if not dry_run:
                    shutil.copyfile(full, dest)
                    tracked[rel] = sha256_file(dest)
                report["updated"].append(rel)
            else:                                  # downstream edited it
                _record(diffs, rel, dest, _read(full))
                _sidecar(target, rel, full, dry_run)
                report["conflicts"].append(rel)

        elif cls == "partial":
            if not dest.exists():
                _record(diffs, rel, dest, _read(full))
                if not dry_run:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(full, dest)
                    managed[rel] = block_hash(dest.read_text(encoding="utf-8"))
                report["added"].append(rel)
                continue
            cur_text = dest.read_text(encoding="utf-8")
            cur_block = block_hash(cur_text)
            src_text = full.read_text(encoding="utf-8")
            src_fb = find_block(src_text)
            if cur_block is None:
                # No managed markers. Pre-0.6.0 adoptions tracked these files as
                # kit-tracked and markerless; migrate to the partial format if the
                # file is still untouched (matches the old recorded tracked hash).
                if src_fb is not None and sha256_file(dest) == marker.get("tracked", {}).get(rel):
                    _record(diffs, rel, dest, src_text)
                    if not dry_run:
                        shutil.copyfile(full, dest)
                        managed[rel] = block_hash(dest.read_text(encoding="utf-8"))
                        tracked.pop(rel, None)
                    report["updated"].append(rel)
                else:                              # markers removed/edited → keep theirs
                    _record(diffs, rel, dest, src_text)
                    _sidecar(target, rel, full, dry_run)
                    report["conflicts"].append(rel)
            elif cur_block == managed.get(rel):
                # Block untouched since last sync — apply kit update (idempotent if
                # content is identical, e.g. running from dev source).
                if src_fb is None:                 # payload block malformed (shouldn't happen)
                    _sidecar(target, rel, full, dry_run)
                    report["conflicts"].append(rel)
                else:
                    spliced = splice_block(cur_text, src_fb.inner)
                    if spliced != cur_text:
                        _record(diffs, rel, dest, spliced)
                    if not dry_run:
                        dest.write_text(spliced, encoding="utf-8")
                        managed[rel] = block_hash(dest.read_text(encoding="utf-8"))
                    report["spliced"].append(rel)
            elif src_fb is not None and cur_block == block_hash(src_text):
                # Block matches source and is apparently fresh (not in managed table).
                managed[rel] = cur_block
                report["unchanged"].append(rel)
            else:                                  # block edited downstream
                _record(diffs, rel, dest, src_text)
                _sidecar(target, rel, full, dry_run)
                report["conflicts"].append(rel)

    for rel in list(tracked) + list(managed):
        if rel not in seen:
            report["removed"].append(rel)
            if not dry_run:  # drop the dropped-payload entry so the marker converges
                tracked.pop(rel, None)
                managed.pop(rel, None)

    if not dry_run:
        write_marker(target, kit_version=__version__, profile=marker["profiles"],
                     adopted=marker.get("adopted", ""), tracked=tracked, managed=managed,
                     keep=marker)
    return report
