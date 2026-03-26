"""
patronage.py — Patronage Points Game (prototype)

Core mechanics derived from the NAOG1 PP Ledger:
  PP Awarded = Hours × PP Rate/hr × Multiplier
"""

from dataclasses import dataclass, field
from typing import Optional

# --- Rate Table (from NAOG1 Rate Table sheet) ---
RATE_TABLE: dict[str, dict] = {
    "GTM Hour":       {"pp_rate": 100, "cap_mult": 12},
    "Dev Hour":       {"pp_rate":  50, "cap_mult": 12},
    "Medior Dev Hour":{"pp_rate":  60, "cap_mult": 12},
    "UX Hour":        {"pp_rate": 100, "cap_mult": 12},
    "Interviewer":    {"pp_rate": 100, "cap_mult": 12},
    "Interviewee":    {"pp_rate":  50, "cap_mult": 12},
    "Facilitator":    {"pp_rate":  75, "cap_mult": 12},
    "Stewardship":    {"pp_rate":  40, "cap_mult": 12},
    "Learning":       {"pp_rate":  10, "cap_mult": 12},
    "Legal Hour":     {"pp_rate": 100, "cap_mult": 12},
    "Advisors":       {"pp_rate": 150, "cap_mult": 12},
}

DEFAULT_MULTIPLIER = 12


@dataclass
class Patron:
    name: str
    group: str = "Community"
    pp_balance: float = 0.0
    ledger: list[dict] = field(default_factory=list)

    def log_work(
        self,
        task: str,
        rate_type: str,
        hours: float,
        multiplier: Optional[float] = None,
    ) -> float:
        """
        Record work and award PP.

        PP = hours × pp_rate × multiplier
        Returns PP awarded for this entry.
        """
        if rate_type not in RATE_TABLE:
            raise ValueError(f"Unknown rate type: '{rate_type}'. Valid: {list(RATE_TABLE)}")

        rate = RATE_TABLE[rate_type]
        mult = multiplier if multiplier is not None else DEFAULT_MULTIPLIER
        pp = hours * rate["pp_rate"] * mult

        entry = {
            "task": task,
            "rate_type": rate_type,
            "hours": hours,
            "pp_rate": rate["pp_rate"],
            "multiplier": mult,
            "pp_awarded": pp,
        }
        self.ledger.append(entry)
        self.pp_balance += pp
        return pp

    def award_flat(self, task: str, pp: float) -> float:
        """Award a flat PP amount (no hourly basis)."""
        entry = {
            "task": task,
            "rate_type": "Hardcoded",
            "hours": None,
            "pp_rate": None,
            "multiplier": None,
            "pp_awarded": pp,
        }
        self.ledger.append(entry)
        self.pp_balance += pp
        return pp

    def summary(self) -> str:
        lines = [f"Patron: {self.name} ({self.group})", f"  Total PP: {self.pp_balance:,.2f}"]
        for e in self.ledger:
            if e["hours"] is not None:
                lines.append(
                    f"  {e['task']} | {e['rate_type']} | "
                    f"{e['hours']}h × {e['pp_rate']} PP/hr × {e['multiplier']}x = "
                    f"{e['pp_awarded']:,.2f} PP"
                )
            else:
                lines.append(f"  {e['task']} | flat = {e['pp_awarded']:,.2f} PP")
        return "\n".join(lines)


class Ledger:
    """Tracks all patrons in a closing."""

    def __init__(self, name: str = "Closing"):
        self.name = name
        self.patrons: dict[str, Patron] = {}

    def get_or_create(self, name: str, group: str = "Community") -> Patron:
        if name not in self.patrons:
            self.patrons[name] = Patron(name=name, group=group)
        return self.patrons[name]

    def total_pp(self) -> float:
        return sum(p.pp_balance for p in self.patrons.values())

    def leaderboard(self) -> list[tuple[str, float]]:
        return sorted(
            [(p.name, p.pp_balance) for p in self.patrons.values()],
            key=lambda x: x[1],
            reverse=True,
        )

    def report(self) -> str:
        lines = [f"=== {self.name} PP Ledger ===", f"Total PP Awarded: {self.total_pp():,.2f}", ""]
        for rank, (name, pp) in enumerate(self.leaderboard(), 1):
            lines.append(f"  #{rank:>3}  {name:<30}  {pp:>12,.2f} PP")
        return "\n".join(lines)
