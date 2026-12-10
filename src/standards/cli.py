"""Console entry point for the `standards` CLI."""
from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import date
from pathlib import Path

from standards.__about__ import __version__
from standards.doctor import doctor_lines
from standards.init import run_adopt, run_change, run_init
from standards.manifest import AGENTS, hook_file, recorded_agents
from standards.marker import read_marker
from standards.payload import payload_root
from standards.profiles import PROFILES, parse_profiles
from standards.templates import read_template, template_files
from standards.update import run_update
from standards.wizard import detect_agents, run_menu

AGENTS_HELP = ("Agents the repo's team uses, comma-separated: claude, copilot. Default: "
               "detected on this machine. With claude the repo gets .claude/settings.json, "
               "which Copilot also reads; copilot alone gets .github/hooks/standards.json.")
PROFILE_HELP = (f"What the repo contains: one or more of {', '.join(PROFILES)}, "
                "comma-separated. Requirements combine by the strongest tier; documentation "
                "can't be combined, and infra means application.")


def _profiles_arg(value: str) -> list[str]:
    try:
        return parse_profiles(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def _agents_arg(value: str) -> list[str]:
    agents = {name.strip() for name in value.split(",") if name.strip()}
    if not agents or not agents <= set(AGENTS):
        raise argparse.ArgumentTypeError(
            f"expected a comma-separated list of {', '.join(AGENTS)}, got {value!r}")
    return [name for name in AGENTS if name in agents]


def _pick_agents(args) -> tuple[list[str], str]:
    """--agents, else the repo's recorded choice (a force re-init), else this machine."""
    if args.agents:
        return args.agents, ""
    recorded = recorded_agents((read_marker(Path(args.target)) or {}).get("agents"))
    if recorded:
        return recorded, " (recorded in .standards-kit.json)"
    return detect_agents(), " (detected on this machine; pass --agents to change)"


def _agents_line(agents: list[str], how: str) -> str:
    return f"Agents: {', '.join(agents)}{how}. Hook config: {hook_file(agents)}"


COMMAND_ROWS = (
    ("init", "Adopt the kit into a new or clean repo.", "standards check ."),
    ("adopt", "Adopt the kit into an existing repo without clobbering files.", "standards doctor ."),
    ("change", "Change what an adopted repo contains (its profiles).", "standards check ."),
    ("update", "Reconcile an adopted repo with this kit version.", "standards check ."),
    ("check", "Run deterministic standards checks.", "standards doctor --recommend ."),
    ("doctor", "Diagnose adoption health and suggest next commands.", "standards update --dry-run ."),
    ("new-skill", "Scaffold paired Claude/Copilot skill files.", "standards check ."),
    ("template", "List kit templates, or print one to start a doc.", "standards check ."),
)


def _parser_kwargs(**kwargs):
    return {"formatter_class": argparse.RawDescriptionHelpFormatter, **kwargs}


def build_parser() -> tuple[argparse.ArgumentParser, dict[str, argparse.ArgumentParser]]:
    parser = argparse.ArgumentParser(
        prog="standards",
        description="Adopt and maintain the Repo-Standards-Kit.",
        epilog="""Workflows:
  Guided:
    Menu and setup wizard: standards   (no arguments, in a terminal)

  Adopt:
    New or clean repo:     standards init --profile library .
    Existing repo:         standards adopt --profile application .

  Maintain:
    Already adopted repo:  standards update .
    What it contains:      standards change --profile library,data .
    Validate a repo:       standards check .

  Diagnose:
    Adoption health:       standards doctor --recommend .
    Command list:          standards commands

  Author:
    New AI skill:          standards new-skill review-docs "Review docs before shipping"
    Start from a template: standards template incident > support/incidents/2026-01-01-x.md

Use `standards help <command>` for command-specific examples.""",
        **_parser_kwargs(),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    parsers: dict[str, argparse.ArgumentParser] = {}

    p_init = sub.add_parser(
        "init",
        help="Adopt the kit into a new or clean target repo.",
        description="Adopt the kit into a new or clean target repo.",
        epilog="""Examples:
  standards init --profile library .
  standards init --profile documentation .
  standards init --profile application,data .
  standards init --profile application C:\\path\\to\\repo

Use `standards adopt` instead for an existing repo with local files.""",
        **_parser_kwargs(),
    )
    p_init.add_argument("target", nargs="?", default=".", help="Target repo (default: .)")
    p_init.add_argument("--profile", required=True, type=_profiles_arg, help=PROFILE_HELP)
    p_init.add_argument("--force", action="store_true", help="Re-init even if already adopted.")
    p_init.add_argument("--agents", type=_agents_arg, help=AGENTS_HELP)
    parsers["init"] = p_init

    p_update = sub.add_parser(
        "update",
        help="Reconcile an already adopted repo with this kit version.",
        description="Reconcile an already adopted repo with this kit version.",
        epilog="""Examples:
  standards update .
  standards update --diff .
  standards update --dry-run C:\\path\\to\\repo

Requires an existing .standards-kit.json marker.""",
        **_parser_kwargs(),
    )
    p_update.add_argument("target", nargs="?", default=".", help="Target repo (default: .)")
    p_update.add_argument("--dry-run", action="store_true",
                          help="Preview changes without writing anything.")
    p_update.add_argument("--diff", action="store_true",
                          help="Show a unified diff of every file the update would change; "
                               "writes nothing.")
    parsers["update"] = p_update

    p_adopt = sub.add_parser(
        "adopt",
        help="Adopt the kit into an existing repo non-destructively.",
        description="Adopt the kit into an existing repo non-destructively.",
        epilog="""Examples:
  standards adopt --profile application .
  standards adopt --profile documentation .
  standards adopt --profile library,data .
  standards adopt --profile data C:\\path\\to\\repo

Keeps local files and writes <file>.kit-<version> sidecars on conflicts.""",
        **_parser_kwargs(),
    )
    p_adopt.add_argument("target", nargs="?", default=".", help="Target repo (default: .)")
    p_adopt.add_argument("--profile", required=True, type=_profiles_arg, help=PROFILE_HELP)
    p_adopt.add_argument("--agents", type=_agents_arg, help=AGENTS_HELP)
    parsers["adopt"] = p_adopt

    p_change = sub.add_parser(
        "change",
        help="Change what an adopted repo contains (its profiles).",
        description="Record new profiles, create the docs they newly need, and point the "
                    "checklist at them. Never overwrites a doc; the kit version is update's job.",
        epilog="""Examples:
  standards change --profile library,data .
  standards change --profile application C:\\path\\to\\repo""",
        **_parser_kwargs(),
    )
    p_change.add_argument("target", nargs="?", default=".", help="Target repo (default: .)")
    p_change.add_argument("--profile", required=True, type=_profiles_arg, help=PROFILE_HELP)
    parsers["change"] = p_change

    p_check = sub.add_parser(
        "check",
        help="Run the standards check against a repo.",
        description="Run the standards check against a repo.",
        epilog="""Examples:
  standards check .
  standards check C:\\path\\to\\repo
  standards check --drift-base origin/main .""",
        **_parser_kwargs(),
    )
    p_check.add_argument("target", nargs="?", default=".", help="Target repo (default: .)")
    p_check.add_argument(
        "--external-links",
        action="store_true",
        help="Opt in to networked http(s) external-link liveness checks.",
    )
    p_check.add_argument(
        "--freshness-report",
        action="store_true",
        help="Print ai/ freshness status for current-state, next-actions, and handoff.",
    )
    p_check.add_argument(
        "--drift-base",
        metavar="REF",
        help="Opt in to the pull-request drift check against this base ref (e.g. origin/main).",
    )
    parsers["check"] = p_check

    p_doctor = sub.add_parser(
        "doctor",
        help="Diagnose adoption health without changing files.",
        description="Diagnose adoption health without changing files.",
        epilog="""Examples:
  standards doctor .
  standards doctor --recommend C:\\path\\to\\repo""",
        **_parser_kwargs(),
    )
    p_doctor.add_argument("target", nargs="?", default=".", help="Target repo (default: .)")
    p_doctor.add_argument(
        "--recommend",
        action="store_true",
        help="Suggest optional discovery, design, and support lanes from repo state.",
    )
    parsers["doctor"] = p_doctor

    p_new_skill = sub.add_parser(
        "new-skill",
        help="Scaffold paired Claude/Copilot skill files.",
        description="Scaffold paired Claude/Copilot skill files.",
        epilog="""Examples:
  standards new-skill review-docs "Review docs before shipping"
  standards new-skill triage-incidents "Triage support incidents" C:\\path\\to\\repo""",
        **_parser_kwargs(),
    )
    p_new_skill.add_argument("name", help="Kebab-case skill name.")
    p_new_skill.add_argument("description", help="One-line skill description.")
    p_new_skill.add_argument("target", nargs="?", default=".", help="Target repo (default: .)")
    parsers["new-skill"] = p_new_skill

    p_template = sub.add_parser(
        "template",
        help="List kit templates, or print one to stdout.",
        description="List kit templates, or print one to stdout. A copy in the repo's "
                    "docs/templates/ takes priority over the kit's.",
        epilog="""Examples:
  standards template
  standards template incident > support/incidents/2026-01-01-db-outage.md""",
        **_parser_kwargs(),
    )
    p_template.add_argument("name", nargs="?", help="Template name (omit to list them).")
    p_template.add_argument("target", nargs="?", default=".", help="Target repo (default: .)")
    parsers["template"] = p_template

    p_commands = sub.add_parser(
        "commands",
        help="List public commands with common next steps.",
        description="List public commands with common next steps.",
        **_parser_kwargs(),
    )
    parsers["commands"] = p_commands

    p_help = sub.add_parser(
        "help",
        help="Show top-level or command-specific help.",
        description="Show top-level or command-specific help.",
        epilog="Examples:\n  standards help\n  standards help init",
        **_parser_kwargs(),
    )
    p_help.add_argument("topic", nargs="?", help="A command name, such as init, adopt, change, update, or check.")

    return parser, parsers


def _console_handles_ok() -> bool:
    """On Windows, confirm stdin and stdout are real console handles. Windows reports
    the NUL device as a tty, so isatty() alone lets a redirected `standards < NUL`
    open the menu; GetConsoleMode fails on NUL, a pipe, or a file. Always True off
    Windows, where isatty() is reliable."""
    if sys.platform != "win32":
        return True
    import ctypes

    kernel32 = ctypes.windll.kernel32
    kernel32.GetStdHandle.restype = ctypes.c_void_p
    mode = ctypes.c_ulong()
    return all(
        kernel32.GetConsoleMode(ctypes.c_void_p(kernel32.GetStdHandle(std)), ctypes.byref(mode))
        for std in (-10, -11)  # STD_INPUT_HANDLE, STD_OUTPUT_HANDLE
    )


def _interactive() -> bool:
    """True only with a real terminal on both ends, so CI, pipes, files, and the
    Windows NUL device fall through to help instead of opening the menu."""
    return sys.stdin.isatty() and sys.stdout.isatty() and _console_handles_ok()


def main(argv: list[str] | None = None) -> int:
    parser, help_parsers = build_parser()
    if not (sys.argv[1:] if argv is None else argv):
        # ADR-0025: bare `standards` opens the menu, but only in a terminal, so CI and
        # pipes never hang on a prompt.
        if _interactive():
            try:
                return run_menu(Path("."), run=main)
            except KeyboardInterrupt:
                print()
                return 130
        parser.print_help()
        print("standards: no interactive terminal, so no menu; pass a command.",
              file=sys.stderr)
        return 2
    args = parser.parse_args(argv)

    if args.command == "help":
        if args.topic is None:
            parser.print_help()
            return 0
        topic = args.topic
        if topic in help_parsers:
            help_parsers[topic].print_help()
            return 0
        print(
            f"error: unknown help topic {topic!r}. Valid help topics: "
            + ", ".join(help_parsers),
            file=sys.stderr,
        )
        return 2

    if args.command == "commands":
        print("Public commands:")
        for name, purpose, next_step in COMMAND_ROWS:
            print(f"  {name:<10} {purpose} Next: {next_step}")
        return 0

    if args.command == "init":
        try:
            agents, how = _pick_agents(args)
            run_init(Path(args.target), profile=args.profile,
                     adopted=date.today().isoformat(), force=args.force, agents=agents)
        except (FileExistsError, ValueError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        print(f"Adopted Repo-Standards-Kit {__version__} ({' + '.join(args.profile)}) into {args.target}")
        print(_agents_line(agents, how))
        return 0

    if args.command == "update":
        try:
            diffs: dict[str, str] | None = {} if args.diff else None
            before = (read_marker(Path(args.target)) or {}).get("kit_version", "?")
            report = run_update(Path(args.target), dry_run=args.dry_run or args.diff,
                                diffs=diffs)
        except FileNotFoundError as exc:
            print(f"error: {exc}", file=sys.stderr)
            print(
                "Use `standards init --profile <profile> <target>` for a new or clean repo, "
                "or `standards adopt --profile <profile> <target>` for an existing repo.",
                file=sys.stderr,
            )
            return 2
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        if diffs is not None:
            for rel in sorted(diffs):
                print(diffs[rel], end="" if diffs[rel].endswith("\n") else "\n")
        prefix = "[preview] " if args.diff else "[dry-run] " if args.dry_run else ""
        if args.diff:
            print(f"{prefix}kit {before} -> {__version__}")
        summary = ", ".join(f"{k}={len(report[k])}" for k in
                            ("updated", "spliced", "added", "conflicts", "unchanged", "removed"))
        print(f"{prefix}standards update: {summary}")
        if report["conflicts"]:
            print("conflicts (your file kept; kit version written as <path>.kit-"
                  f"{__version__}): " + ", ".join(report["conflicts"]), file=sys.stderr)
        if args.diff:
            print("Nothing was written. Run `standards update` to apply these changes.")
        else:
            print("Run `python scripts/standards-check/check.py` to re-verify.")
        return 0

    if args.command == "adopt":
        try:
            agents, how = _pick_agents(args)
            report = run_adopt(Path(args.target), profile=args.profile,
                               adopted=date.today().isoformat(), agents=agents)
        except (FileExistsError, ValueError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        summary = ", ".join(f"{k}={len(report[k])}" for k in
                            ("added", "spliced", "unchanged", "conflicts", "scaffolded"))
        print(f"Adopted Repo-Standards-Kit {__version__} ({' + '.join(args.profile)}) into "
              f"{args.target}: {summary}")
        print(_agents_line(agents, how))
        if report["conflicts"]:
            print("conflicts (your file kept; kit version written as <path>.kit-"
                  f"{__version__}): " + ", ".join(report["conflicts"]), file=sys.stderr)
        print("Run `standards check` to verify.")
        return 0

    if args.command == "change":
        try:
            report = run_change(Path(args.target), profile=args.profile)
        except FileNotFoundError as exc:
            print(f"error: {exc}", file=sys.stderr)
            print("Use `standards adopt --profile <profiles> <target>` to set the repo up.",
                  file=sys.stderr)
            return 2
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        print(f"{args.target} now contains {' + '.join(args.profile)}.")
        for path in report["created"]:
            print(f"  created {path}")
        if report["checklist"]:
            print("  updated docs/STANDARDS-CHECKLIST.md")
        print("Run `standards check` to verify.")
        return 0

    if args.command == "check":
        # The check modules ship as payload data (not importable from the wheel),
        # so locate the bundled check.py and run it against the target. It detects
        # the repo root from the target and honors the target's severity overrides
        # (ADR-0011).
        check_py = payload_root() / "scripts" / "standards-check" / "check.py"
        if not check_py.is_file():
            print(f"error: bundled check not found at {check_py}", file=sys.stderr)
            return 2
        cmd = [sys.executable, str(check_py)]
        if args.external_links:
            cmd.append("--external-links")
        if args.freshness_report:
            cmd.append("--freshness-report")
        if args.drift_base:
            cmd += ["--drift-base", args.drift_base]
        cmd.append(str(args.target))
        return subprocess.run(cmd).returncode

    if args.command == "doctor":
        code, lines = doctor_lines(Path(args.target), recommend=args.recommend)
        for line in lines:
            print(line)
        return code

    if args.command == "template":
        names = template_files()
        if args.name is None:
            print("\n".join(names))
            return 0
        try:
            sys.stdout.write(read_template(args.name, Path(args.target)))
        except KeyError:
            print(f"error: unknown template {args.name!r}. Templates: " + ", ".join(names),
                  file=sys.stderr)
            return 2
        return 0

    if args.command == "new-skill":
        script = payload_root() / "scripts" / "new-doc" / "new-skill.py"
        if not script.is_file():
            print(f"error: bundled new-skill script not found at {script}", file=sys.stderr)
            return 2
        try:
            return subprocess.run(
                [sys.executable, str(script), args.name, args.description],
                cwd=str(Path(args.target)),
            ).returncode
        except OSError as exc:
            print(f"error: could not run new-skill in {args.target}: {exc}", file=sys.stderr)
            return 2

    return 1


if __name__ == "__main__":
    sys.exit(main())
