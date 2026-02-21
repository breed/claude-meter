import time
from datetime import datetime, timezone

import click

from claude_meter.api import fetch_usage, get_access_token

METER_WIDTH = 30


def format_reset_time(resets_at: str | None) -> str:
    """Format the reset timestamp as a human-readable relative time."""
    if not resets_at:
        return "no reset scheduled"

    try:
        reset_dt = datetime.fromisoformat(resets_at)
        now = datetime.now(timezone.utc)
        diff = reset_dt - now
        total_seconds = diff.total_seconds()

        if total_seconds <= 0:
            return "resetting now"

        total_minutes = int(total_seconds / 60)
        days, remainder = divmod(total_minutes, 1440)
        hours, minutes = divmod(remainder, 60)

        if days > 0:
            return f"resets in {days}d {hours}h"
        if hours > 0:
            return f"resets in {hours}h {minutes}m"
        return f"resets in {minutes}m"
    except (ValueError, TypeError):
        return "unknown reset time"


def bar_color(pct: float) -> str:
    """Return a click color name based on utilization percentage."""
    if pct >= 90:
        return "red"
    if pct >= 70:
        return "yellow"
    return "green"


def render_meter(utilization: float, width: int = METER_WIDTH, color: bool = True) -> str:
    """Render an ASCII progress bar like [========>         ] 27.0%"""
    pct = max(0.0, min(100.0, utilization))
    filled = int(width * pct / 100)

    if filled == 0:
        inner = " " * width
    elif filled >= width:
        inner = "=" * width
    else:
        inner = "=" * (filled - 1) + ">" + " " * (width - filled)

    if color:
        c = bar_color(pct)
        inner = click.style(inner, fg=c)
        pct_text = click.style(f"{pct:5.1f}%", fg=c, bold=pct >= 90)
    else:
        pct_text = f"{pct:5.1f}%"

    return f"[{inner}] {pct_text}"


def render_display(limits: list[dict], color: bool = True) -> str:
    """Render the full usage display."""
    if not limits:
        return "No usage data available."

    lines = []
    title = click.style("⚡ Claude Usage", bold=True) if color else "Claude Usage"
    sep = click.style("-" * 50, dim=True) if color else "-" * 50
    lines.append(title)
    lines.append(sep)

    for limit in limits:
        name = limit["name"]
        utilization = limit["utilization"]
        reset_str = format_reset_time(limit["resets_at"])
        meter = render_meter(utilization, color=color)

        if color:
            lines.append(f"  📊 {click.style(name, bold=True)}")
            lines.append(f"    {meter}  (🔄 {reset_str})")
        else:
            lines.append(f"  {name}")
            lines.append(f"    {meter}  ({reset_str})")
        lines.append("")

    return "\n".join(lines)


@click.command()
@click.option(
    "--update-period",
    default=30,
    type=int,
    help="Refresh interval in seconds. Use 0 to display once and exit.",
)
@click.version_option(package_name="claude-meter")
def main(update_period: int):
    """Display Claude.ai plan usage as ASCII meters.

    Credentials are read from ~/.claude/.credentials.json (created by Claude
    Code) or from the CLAUDE_CODE_OAUTH_TOKEN environment variable.
    """
    token = get_access_token()

    if update_period == 0:
        limits = fetch_usage(token)
        click.echo(render_display(limits, color=False))
        return

    prev_lines = 0
    try:
        while True:
            limits = fetch_usage(token)
            output = render_display(limits)
            if prev_lines > 0:
                click.echo(f"\033[{prev_lines}A\033[J", nl=False)
            click.echo(output)
            prev_lines = output.count("\n") + 1
            time.sleep(update_period)
    except KeyboardInterrupt:
        click.echo("\nDone.")
