"""Command-line interface and entry points for the Georgia Jurisprudence Exam Suite."""

from __future__ import annotations

import argparse
import random
import sqlite3
import sys
from collections.abc import Sequence
from pathlib import Path

from rich.console import Console
from rich.table import Table

from gamb_exam.db import (
    DEFAULT_DB_PATH,
    ensure_db_initialized,
    get_last_wrong_questions,
    get_missed_questions,
    get_session_history,
    get_study_progress,
    get_study_questions,
)
from gamb_exam.generator import (
    DOMAIN_DISPLAY_NAMES,
    DOMAIN_QUOTAS,
    export_mock_markdown,
    generate_exam_questions,
    shuffle_question_options,
)

console = Console()


def handle_test(args: argparse.Namespace) -> int:
    """Handle the 'test' subcommand to run a timed 50-question simulation."""
    rng = random.Random(args.seed) if args.seed is not None else None
    try:
        questions = generate_exam_questions(
            db_path=args.db,
            prioritize_unseen=args.prioritize_unseen,
            rng=rng,
        )
    except (ValueError, sqlite3.Error) as err:
        console.print(
            f"[bold red]Error generating practice exam:[/bold red] {err}\n"
            "[yellow]Database may be missing or unseeded. Run question seeding first![/yellow]"
        )
        return 1

    from gamb_exam.tui import ExamApp

    app = ExamApp(questions=questions, mode="timed_exam", db_path=args.db)
    app.run()
    return 0


def handle_study(args: argparse.Namespace) -> int:
    """Handle the 'study' subcommand to run an untimed drill with instant feedback."""
    ensure_db_initialized(args.db)
    tier = getattr(args, "tier", None)
    study_set = getattr(args, "set", None) or "core"
    questions = get_study_questions(
        domain=args.domain,
        limit=None,
        prioritize_unseen=not args.no_unseen,
        db_path=args.db,
    )
    from gamb_exam.generator import item_set, item_tier

    if study_set != "all":
        # Core is the default drill; Extended is the optional second pass.
        questions = [q for q in questions if item_set(q) == study_set]
    if tier:
        # "details" drills the micro-detail items that simulated exams rarely draw.
        wanted = {"core": 1, "supporting": 2, "details": 3}[tier]
        questions = [q for q in questions if item_tier(q) == wanted]
    questions = questions[: args.count]

    if not questions:
        console.print("[yellow]No questions found for study drill.[/yellow]")
        return 0

    questions = [shuffle_question_options(q) for q in questions]

    from gamb_exam.tui import ExamApp

    app = ExamApp(questions=questions, mode="study_drill", db_path=args.db)
    app.run()
    return 0


def handle_missed(args: argparse.Namespace) -> int:
    """Handle the 'missed' subcommand to drill previously failed questions."""
    ensure_db_initialized(args.db)
    missed = get_missed_questions(db_path=args.db)
    if not missed:
        console.print(
            "[yellow]No missed questions found in exam history. "
            "Take a practice exam first! [cyan](gamb-exam test)[/cyan][/yellow]"
        )
        return 0

    random.shuffle(missed)
    missed = [shuffle_question_options(q) for q in missed]

    from gamb_exam.tui import ExamApp

    app = ExamApp(questions=missed, mode="study_drill", db_path=args.db)
    app.run()
    return 0


def handle_stats(args: argparse.Namespace) -> int:
    """Handle the 'stats' subcommand to display past session results."""
    ensure_db_initialized(args.db)
    sessions = get_session_history(db_path=args.db, limit=args.limit)
    if not sessions:
        console.print(
            "[yellow]No exam history found. "
            "Complete a practice exam first! [cyan](gamb-exam test)[/cyan][/yellow]"
        )
        return 0

    table = Table(title="Georgia Jurisprudence Exam History")
    table.add_column("Session ID", justify="right", style="cyan", no_wrap=True)
    table.add_column("Date/Time", justify="center", no_wrap=True)
    table.add_column("Mode", justify="center")
    table.add_column("Score", justify="center", no_wrap=True)
    table.add_column("Percentage", justify="right", no_wrap=True)
    table.add_column("Status", justify="center", no_wrap=True)
    table.add_column("Time Spent", justify="right", no_wrap=True)

    for s in sessions:
        score_val = s.get("score")
        total_val = s.get("total_questions", 50)
        score_str = f"{score_val}/{total_val}" if score_val is not None else "N/A"

        pct_val = s.get("percentage")
        pct_str = f"{pct_val:.1f}%" if pct_val is not None else "N/A"

        passed = s.get("passed")
        if passed is True or passed == 1:
            status_str = "[bold green]PASS[/bold green]"
        elif passed is False or passed == 0:
            status_str = "[bold red]FAIL[/bold red]"
        else:
            status_str = "[dim]INCOMPLETE[/dim]"

        time_spent = s.get("time_spent_seconds")
        if time_spent is not None:
            m = time_spent // 60
            sec = time_spent % 60
            time_str = f"{m:02d}:{sec:02d}"
        else:
            time_str = "N/A"

        date_str = str(s.get("completed_at") or s.get("started_at") or "N/A")

        table.add_row(
            str(s["id"]),
            date_str,
            str(s.get("mode", "")),
            score_str,
            pct_str,
            status_str,
            time_str,
        )

    console.print(table)
    console.print()

    total_exams = len(sessions)
    completed_sessions = [s for s in sessions if s.get("passed") is not None]
    passing_exams = sum(1 for s in completed_sessions if s.get("passed") in (True, 1))
    pass_rate = (
        (passing_exams / len(completed_sessions) * 100.0) if completed_sessions else 0.0
    )
    pcts = [s["percentage"] for s in sessions if s.get("percentage") is not None]
    avg_score = (sum(pcts) / len(pcts)) if pcts else 0.0

    console.print(
        f"[bold]Total exams:[/bold] {total_exams} | "
        f"[bold]Passing exams:[/bold] {passing_exams} | "
        f"[bold]Pass rate:[/bold] {pass_rate:.1f}% | "
        f"[bold]Average score:[/bold] {avg_score:.1f}%"
    )
    return 0


def _truncate(text: str, limit: int = 80) -> str:
    """Collapse whitespace and truncate to limit characters with an ellipsis."""
    normalized = " ".join(text.split())
    if len(normalized) <= limit:
        return normalized
    return normalized[: limit - 1].rstrip() + "…"


def handle_progress(args: argparse.Namespace) -> int:
    """Handle the 'progress' subcommand to display cumulative per-item study stats."""
    ensure_db_initialized(args.db)
    rows = get_study_progress(db_path=args.db)
    by_domain = {row["domain"]: row for row in rows}

    ordered_domains = list(DOMAIN_QUOTAS.keys())
    ordered_domains += sorted(d for d in by_domain if d not in DOMAIN_QUOTAS)

    data = []
    for domain in ordered_domains:
        row = by_domain.get(domain)
        if row is None:
            total = seen = clean = wrong = 0
        else:
            total = row["total_items"]
            seen = row["seen_items"]
            clean = row["clean_items"]
            wrong = row["ever_wrong_items"]
        data.append((domain, total, seen, clean, wrong))

    total_items = sum(item[1] for item in data)
    seen_total = sum(item[2] for item in data)
    clean_total = sum(item[3] for item in data)
    wrong_total = sum(item[4] for item in data)

    coverage_total = f"{seen_total / total_items * 100:.1f}%" if total_items else "0.0%"
    clean_pct = f"{clean_total / seen_total * 100:.1f}%" if seen_total else "0.0%"
    wrong_pct = f"{wrong_total / seen_total * 100:.1f}%" if seen_total else "0.0%"
    console.print(
        f"[bold]Items studied:[/bold] {seen_total} / {total_items} ({coverage_total}) | "
        f"[bold]Clean:[/bold] {clean_total} ({clean_pct}) | "
        f"[bold]Ever wrong:[/bold] {wrong_total} ({wrong_pct})"
    )
    console.print()

    table = Table(title="Study Progress by Domain")
    table.add_column("Category", style="bold")
    table.add_column("Seen / Total", justify="right", no_wrap=True)
    table.add_column("Coverage", justify="right", no_wrap=True)
    table.add_column("Clean", justify="right", no_wrap=True)
    table.add_column("Ever Wrong", justify="right", no_wrap=True)
    table.add_column("% Ever Wrong", justify="right", no_wrap=True)

    for domain, total, seen, clean, wrong in data:
        coverage = f"{seen / total * 100:.1f}%" if total else "—"
        pct_wrong = f"{wrong / seen * 100:.1f}%" if seen else "—"
        table.add_row(
            DOMAIN_DISPLAY_NAMES.get(domain, domain),
            f"{seen} / {total}",
            coverage,
            str(clean),
            str(wrong),
            pct_wrong,
        )

    console.print(table)

    if args.missed:
        console.print()
        missed = get_last_wrong_questions(db_path=args.db)
        if not missed:
            console.print("[dim]No questions currently missed.[/dim]")
            return 0
        missed_table = Table(title="Currently Missed Questions (last answered wrong)")
        missed_table.add_column("ID", justify="right", style="cyan", no_wrap=True)
        missed_table.add_column("Category", no_wrap=True)
        missed_table.add_column("Question")
        missed_table.add_column("Citation", style="dim")
        for q in missed:
            missed_table.add_row(
                str(q["id"]),
                DOMAIN_DISPLAY_NAMES.get(q["domain"], q["domain"]),
                _truncate(q["question_text"]),
                q["source_citation"],
            )
        console.print(missed_table)

    return 0


def handle_export(args: argparse.Namespace) -> int:
    """Handle the 'export' subcommand to generate markdown mock exams and answer keys."""
    try:
        questions = generate_exam_questions(db_path=args.db)
        q_path, k_path = export_mock_markdown(
            questions,
            output_dir=args.output,
            mock_id=args.mock_id,
        )
    except (ValueError, sqlite3.Error) as err:
        console.print(
            f"[bold red]Error exporting mock exam:[/bold red] {err}\n"
            "[yellow]Database may be missing or unseeded. Run question seeding first![/yellow]"
        )
        return 1

    console.print("[bold green]Successfully exported mock exam:[/bold green]")
    console.print(f"  [bold]Questions:[/bold] [cyan]{q_path}[/cyan]", soft_wrap=True)
    console.print(f"  [bold]Answer Key:[/bold] [cyan]{k_path}[/cyan]", soft_wrap=True)
    return 0


def handle_build_assets(args: argparse.Namespace) -> int:
    """Handle the 'build-assets' subcommand to generate all study products."""
    from gamb_exam.build_assets import build_all_assets

    output_dir = args.output_dir
    console.print(
        f"[bold cyan]Building all GAMB study products into:[/bold cyan] {output_dir}"
    )

    try:
        artifacts = build_all_assets(output_dir=output_dir)
    except (RuntimeError, ValueError, OSError, KeyError) as err:
        console.print(f"[bold red]Error building study assets:[/bold red] {err}")
        return 1

    table = Table(title="Generated GAMB Study Products")
    table.add_column("Category", style="cyan", no_wrap=True)
    table.add_column("Product", style="bold")
    table.add_column("Location", style="dim")

    for category, paths in artifacts.items():
        for path in paths:
            table.add_row(category.upper(), path.name, str(path))

    console.print(table)
    console.print()
    console.print("[bold green]All study products built successfully![/bold green]")
    return 0


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the main argument parser."""
    parser = argparse.ArgumentParser(
        prog="gamb-exam",
        description="Georgia Psychology Jurisprudence Examination Simulator and Study Suite",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="gamb-exam 3.0.0",
        help="Show program's version number and exit",
    )
    subparsers = parser.add_subparsers(dest="subcommand", help="Available subcommands")

    # 1. test
    test_parser = subparsers.add_parser(
        "test",
        help="Start a timed 50-question jurisprudence exam simulation",
    )
    test_parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help=f"Path to SQLite database file (default: {DEFAULT_DB_PATH})",
    )
    test_parser.add_argument(
        "--prioritize-unseen",
        action="store_true",
        default=False,
        help="Prioritize questions answered least often in prior sessions",
    )
    test_parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for deterministic question generation",
    )
    test_parser.set_defaults(func=handle_test)

    # 2. study
    study_parser = subparsers.add_parser(
        "study",
        help="Start an untimed study drill with immediate explanations",
    )
    study_parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help=f"Path to SQLite database file (default: {DEFAULT_DB_PATH})",
    )
    study_parser.add_argument(
        "--domain",
        choices=[
            "prof-relationships",
            "licensure",
            "competence",
            "assessment",
            "privacy",
            "recordkeeping",
        ],
        default=None,
        help="Filter study drill questions to a specific jurisprudence domain",
    )
    study_parser.add_argument(
        "--set",
        choices=["core", "extended", "all"],
        default="core",
        help=(
            "Which study set to drill: core (default; the short questions a candidate most "
            "needs), extended (the remaining detail from the sources), or all"
        ),
    )
    study_parser.add_argument(
        "--tier",
        choices=["core", "supporting", "details"],
        default=None,
        help=(
            "Drill one tier only: core rules, supporting numbers and conditions, or the "
            "micro-details (governance, procedure, definitions) that simulated exams rarely draw. "
            "Default: every item"
        ),
    )
    study_parser.add_argument(
        "--count",
        type=int,
        default=50,
        help="Number of questions to include in the study drill (default: 50)",
    )
    study_parser.add_argument(
        "--no-unseen",
        action="store_true",
        default=False,
        help="Disable unseen question prioritization and sample randomly",
    )
    study_parser.set_defaults(func=handle_study)

    # 3. missed
    missed_parser = subparsers.add_parser(
        "missed",
        help="Practice previously missed questions in study drill mode",
    )
    missed_parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help=f"Path to SQLite database file (default: {DEFAULT_DB_PATH})",
    )
    missed_parser.set_defaults(func=handle_missed)

    # 4. progress
    progress_parser = subparsers.add_parser(
        "progress",
        help="View cumulative per-item study progress broken down by domain",
    )
    progress_parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help=f"Path to SQLite database file (default: {DEFAULT_DB_PATH})",
    )
    progress_parser.add_argument(
        "--missed",
        action="store_true",
        default=False,
        help="Also list questions whose most recent answered attempt was wrong",
    )
    progress_parser.set_defaults(func=handle_progress)

    # 5. stats
    stats_parser = subparsers.add_parser(
        "stats",
        help="View past exam session statistics and performance history",
    )
    stats_parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help=f"Path to SQLite database file (default: {DEFAULT_DB_PATH})",
    )
    stats_parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Maximum number of historical sessions to display (default: 20)",
    )
    stats_parser.set_defaults(func=handle_stats)

    # 6. export
    export_parser = subparsers.add_parser(
        "export",
        help="Export a 50-question mock exam and answer key to Markdown",
    )
    export_parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help=f"Path to SQLite database file (default: {DEFAULT_DB_PATH})",
    )
    export_parser.add_argument(
        "--output",
        type=Path,
        default=Path("mocks"),
        help="Directory where mock exam markdown files will be written (default: mocks/)",
    )
    export_parser.add_argument(
        "--mock-id",
        type=str,
        default=None,
        help="Optional identifier or number suffix for generated mock files",
    )
    export_parser.set_defaults(func=handle_export)

    # 7. build-assets
    build_parser = subparsers.add_parser(
        "build-assets",
        help="Build all consumer study products (PDFs, Markdown, Web Quizzer)",
    )
    build_parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("."),
        help="Target directory for generated study products (default: .)",
    )
    build_parser.set_defaults(func=handle_build_assets)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for the Georgia Jurisprudence Examination suite."""
    try:
        parser = create_parser()

        if argv is None:
            argv = sys.argv[1:]

        if not argv:
            parser.print_help()
            return 0

        try:
            args = parser.parse_args(argv)
        except SystemExit as exc:
            return exc.code if isinstance(exc.code, int) else 0

        if not hasattr(args, "func") or args.func is None:
            parser.print_help()
            return 0

        return args.func(args)
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    sys.exit(main())
