#!/usr/bin/env python3
"""
app.py — Flask web UI for the Patronage Points ledger
"""

from flask import Flask, render_template_string, request, redirect, url_for
from patronage import Ledger, RATE_TABLE

app = Flask(__name__)

# Single in-memory ledger for the session
ledger = Ledger("NAOG1 Demo Closing")

# Pre-load demo data
def load_demo():
    alex = ledger.get_or_create("Alex Lion Yes!", "NAO Stewards")
    alex.log_work("CLOSING", "GTM Hour", 80)
    alex.log_work("GTM Landing Pages", "GTM Hour", 200)
    alex.log_work("GTM Interviews", "Interviewer", 59)
    alex.log_work("Stewardship Greece", "Stewardship", 136)
    alex.log_work("Learning", "Learning", 100)

    ariana = ledger.get_or_create("Ariana Bahrami", "NAO Stewards")
    ariana.log_work("Stewardship Greece", "Stewardship", 49.6)
    ariana.award_flat("GTM (flat award)", 500)

    aza = ledger.get_or_create("Aza Mafi", "NAO Stewards")
    aza.log_work("Fundraising R1", "UX Hour", 50)
    aza.log_work("GTM Trust Forest", "GTM Hour", 54)
    aza.log_work("Stewardship Greece", "Stewardship", 83.2)
    aza.log_work("GTM Interviews", "Interviewer", 1)

load_demo()

TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Patronage Points — {{ ledger.name }}</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: 'Segoe UI', system-ui, sans-serif; background: #f0f4f8; color: #1a202c; }
    header { background: #2d3748; color: white; padding: 1.5rem 2rem; }
    header h1 { font-size: 1.5rem; font-weight: 700; }
    header p { font-size: 0.9rem; color: #a0aec0; margin-top: 0.25rem; }
    .container { max-width: 1100px; margin: 2rem auto; padding: 0 1.5rem; display: grid; grid-template-columns: 1fr 380px; gap: 1.5rem; }
    .card { background: white; border-radius: 12px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); padding: 1.5rem; }
    h2 { font-size: 1.1rem; font-weight: 600; margin-bottom: 1rem; color: #2d3748; border-bottom: 2px solid #e2e8f0; padding-bottom: 0.5rem; }
    table { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
    th { text-align: left; padding: 0.5rem 0.75rem; background: #f7fafc; color: #718096; font-weight: 600; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; }
    td { padding: 0.6rem 0.75rem; border-top: 1px solid #e2e8f0; }
    tr:hover td { background: #f7fafc; }
    .rank { font-weight: 700; color: #4a5568; width: 40px; }
    .pp { text-align: right; font-weight: 600; color: #2b6cb0; font-variant-numeric: tabular-nums; }
    .bar-wrap { background: #e2e8f0; border-radius: 99px; height: 6px; margin-top: 4px; }
    .bar { background: #4299e1; border-radius: 99px; height: 6px; }
    .total-row { font-size: 0.85rem; color: #718096; padding: 0.75rem 0 0; }
    form label { display: block; font-size: 0.82rem; font-weight: 600; color: #4a5568; margin: 0.75rem 0 0.25rem; }
    form input, form select { width: 100%; padding: 0.5rem 0.75rem; border: 1px solid #cbd5e0; border-radius: 6px; font-size: 0.9rem; }
    form input:focus, form select:focus { outline: none; border-color: #4299e1; box-shadow: 0 0 0 3px rgba(66,153,225,0.2); }
    .btn { display: block; width: 100%; margin-top: 1rem; padding: 0.65rem; background: #4299e1; color: white; border: none; border-radius: 8px; font-size: 0.95rem; font-weight: 600; cursor: pointer; }
    .btn:hover { background: #3182ce; }
    .flash { background: #c6f6d5; border: 1px solid #9ae6b4; border-radius: 8px; padding: 0.6rem 1rem; margin-bottom: 1rem; font-size: 0.85rem; color: #276749; }
    .rate-table { font-size: 0.8rem; }
    .rate-table td { padding: 0.35rem 0.75rem; }
    @media (max-width: 700px) { .container { grid-template-columns: 1fr; } }
  </style>
</head>
<body>
<header>
  <h1>🤝 Patronage Points Ledger</h1>
  <p>{{ ledger.name }} &nbsp;·&nbsp; Total PP Awarded: <strong>{{ "{:,.0f}".format(ledger.total_pp()) }}</strong></p>
</header>

<div class="container">
  <div>
    <div class="card">
      <h2>Leaderboard</h2>
      {% if flash %}<div class="flash">{{ flash }}</div>{% endif %}
      {% set max_pp = ledger.leaderboard()[0][1] if ledger.leaderboard() else 1 %}
      <table>
        <thead><tr><th>#</th><th>Patron</th><th>Group</th><th style="text-align:right">PP</th></tr></thead>
        <tbody>
        {% for rank, (name, pp) in enumerate(ledger.leaderboard(), 1) %}
          <tr>
            <td class="rank">{{ rank }}</td>
            <td>
              <div>{{ name }}</div>
              <div class="bar-wrap"><div class="bar" style="width:{{ (pp/max_pp*100)|int }}%"></div></div>
            </td>
            <td style="color:#718096;font-size:0.85rem">{{ ledger.patrons[name].group }}</td>
            <td class="pp">{{ "{:,.0f}".format(pp) }}</td>
          </tr>
        {% endfor %}
        </tbody>
      </table>
    </div>

    {% if selected_patron %}
    <div class="card" style="margin-top:1.5rem">
      <h2>{{ selected_patron.name }} — Ledger</h2>
      <table>
        <thead><tr><th>Task</th><th>Type</th><th>Hours</th><th>Rate</th><th>Mult</th><th class="pp">PP</th></tr></thead>
        <tbody>
        {% for e in selected_patron.ledger %}
          <tr>
            <td>{{ e.task }}</td>
            <td style="color:#718096;font-size:0.85rem">{{ e.rate_type }}</td>
            <td>{{ e.hours if e.hours is not none else "—" }}</td>
            <td>{{ e.pp_rate if e.pp_rate is not none else "—" }}</td>
            <td>{{ e.multiplier if e.multiplier is not none else "—" }}</td>
            <td class="pp">{{ "{:,.0f}".format(e.pp_awarded) }}</td>
          </tr>
        {% endfor %}
        </tbody>
      </table>
    </div>
    {% endif %}
  </div>

  <div>
    <div class="card">
      <h2>Log Work</h2>
      <form method="POST" action="/log">
        <label>Patron Name</label>
        <input name="name" required placeholder="e.g. Alex Lion Yes!">
        <label>Group</label>
        <input name="group" value="Community">
        <label>Task Description</label>
        <input name="task" required placeholder="e.g. GTM Landing Pages">
        <label>Rate Type</label>
        <select name="rate_type">
          {% for rt in rate_table %}<option>{{ rt }}</option>{% endfor %}
        </select>
        <label>Hours</label>
        <input name="hours" type="number" step="0.5" min="0.5" value="1">
        <button class="btn" type="submit">Award PP</button>
      </form>
    </div>

    <div class="card" style="margin-top:1.5rem">
      <h2>View Patron</h2>
      <form method="GET" action="/">
        <label>Patron Name</label>
        <select name="patron">
          <option value="">— select —</option>
          {% for name in ledger.patrons %}<option {% if request.args.get('patron')==name %}selected{% endif %}>{{ name }}</option>{% endfor %}
        </select>
        <button class="btn" type="submit">View Ledger</button>
      </form>
    </div>

    <div class="card" style="margin-top:1.5rem">
      <h2>Rate Table</h2>
      <table class="rate-table">
        <thead><tr><th>Role</th><th style="text-align:right">PP/hr</th><th style="text-align:right">×Mult</th></tr></thead>
        <tbody>
        {% for name, r in rate_table.items() %}
          <tr><td>{{ name }}</td><td style="text-align:right">{{ r.pp_rate }}</td><td style="text-align:right">{{ r.cap_mult }}</td></tr>
        {% endfor %}
        </tbody>
      </table>
    </div>
  </div>
</div>
</body>
</html>
"""

@app.route("/", methods=["GET"])
def index():
    flash = request.args.get("flash", "")
    patron_name = request.args.get("patron", "")
    selected = ledger.patrons.get(patron_name)
    return render_template_string(
        TEMPLATE,
        ledger=ledger,
        rate_table=RATE_TABLE,
        flash=flash,
        selected_patron=selected,
        enumerate=enumerate,
        request=request,
    )

@app.route("/log", methods=["POST"])
def log_work():
    name = request.form["name"].strip()
    group = request.form.get("group", "Community").strip() or "Community"
    task = request.form["task"].strip()
    rate_type = request.form["rate_type"]
    hours = float(request.form["hours"])
    patron = ledger.get_or_create(name, group)
    pp = patron.log_work(task, rate_type, hours)
    return redirect(url_for("index", flash=f"Awarded {pp:,.0f} PP to {name}", patron=name))

if __name__ == "__main__":
    app.run(debug=True, port=5000)
