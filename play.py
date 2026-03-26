#!/usr/bin/env python3
"""
play.py — Interactive Patronage Points CLI demo

Run:  python play.py
"""

from patronage import Ledger, RATE_TABLE


def print_rates():
    print("\n📋 Rate Table:")
    for name, r in RATE_TABLE.items():
        print(f"  {name:<20} {r['pp_rate']:>4} PP/hr  ×{r['cap_mult']} multiplier")
    print()


def interactive():
    print("=" * 50)
    print("  🤝 Patronage Points — Cooperative Ledger")
    print("=" * 50)

    closing = input("\nName this closing (e.g. NAOG1): ").strip() or "Demo Closing"
    ledger = Ledger(name=closing)

    while True:
        print("\n--- Menu ---")
        print("  1. Log hourly work")
        print("  2. Award flat PP")
        print("  3. View leaderboard")
        print("  4. View patron summary")
        print("  5. Show rate table")
        print("  q. Quit")
        choice = input("> ").strip().lower()

        if choice == "q":
            break

        elif choice == "1":
            name  = input("Patron name: ").strip()
            group = input("Group [Community]: ").strip() or "Community"
            task  = input("Task description: ").strip()
            print_rates()
            rate_type = input("Rate type: ").strip()
            try:
                hours = float(input("Hours: "))
                pp = ledger.get_or_create(name, group).log_work(task, rate_type, hours)
                print(f"✅ Awarded {pp:,.2f} PP to {name}")
            except (ValueError, KeyError) as e:
                print(f"❌ Error: {e}")

        elif choice == "2":
            name  = input("Patron name: ").strip()
            group = input("Group [Community]: ").strip() or "Community"
            task  = input("Task description: ").strip()
            try:
                pp = float(input("PP amount: "))
                ledger.get_or_create(name, group).award_flat(task, pp)
                print(f"✅ Awarded {pp:,.2f} PP to {name}")
            except ValueError as e:
                print(f"❌ Error: {e}")

        elif choice == "3":
            print()
            print(ledger.report())

        elif choice == "4":
            name = input("Patron name: ").strip()
            if name in ledger.patrons:
                print()
                print(ledger.patrons[name].summary())
            else:
                print("❌ Patron not found.")

        elif choice == "5":
            print_rates()

    print("\nFinal Ledger:")
    print(ledger.report())
    print("\nGoodbye! 🌱")


def demo():
    """Run a quick non-interactive demo with NAOG1-style data."""
    ledger = Ledger("NAOG1 Demo Closing")

    alex = ledger.get_or_create("Alex Lion Yes!", "NAO Stewards")
    alex.log_work("CLOSING",       "GTM Hour",    80)
    alex.log_work("GTM Landing Pages", "GTM Hour", 200)
    alex.log_work("GTM Interviews", "Interviewer", 59)
    alex.log_work("Stewardship Greece", "Stewardship", 136)
    alex.log_work("Learning",      "Learning",    100)

    ariana = ledger.get_or_create("Ariana Bahrami", "NAO Stewards")
    ariana.log_work("Stewardship Greece", "Stewardship", 49.6)
    ariana.award_flat("GTM (flat award)", 500)

    aza = ledger.get_or_create("Aza Mafi", "NAO Stewards")
    aza.log_work("Fundraising R1", "UX Hour", 50)
    aza.log_work("GTM Trust Forest", "GTM Hour", 54)
    aza.log_work("Stewardship Greece", "Stewardship", 83.2)
    aza.log_work("GTM Interviews", "Interviewer", 1)

    print(ledger.report())
    print()
    print(alex.summary())


if __name__ == "__main__":
    import sys
    if "--demo" in sys.argv:
        demo()
    else:
        interactive()
