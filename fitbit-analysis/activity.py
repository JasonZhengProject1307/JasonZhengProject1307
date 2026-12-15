"""Adapted from the individual Fitbit analysis. Figures stay local."""
from pathlib import Path
import hashlib
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--participant", type=int, default=0, help="Index in sorted common IDs")
index = parser.parse_args().participant
REFERENCE_STEPS = 10000  # Descriptive reference, not a health standard.
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday",
            "Friday", "Saturday", "Sunday"]
STEP_COLS = [f"Steps{i:02d}" for i in range(60)]
pd.set_option("display.width", 100)
plt.rcParams.update({"font.size": 10, "figure.dpi": 120})

def locate_csv(prefix):
    paths = sorted(set(Path(".").glob(prefix + "*.csv")) |
                   set(Path("data").glob(prefix + "*.csv")))
    if not paths:
        raise FileNotFoundError(f"Put {prefix}.csv in ./ or ./data/.")
    hashes = {hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    if len(hashes) > 1:
        raise ValueError(f"Conflicting copies of {prefix}; choose one source.")
    return paths[0]

daily_path = locate_csv("dailySteps_merged")
minute_path = locate_csv("minuteStepsWide_merged")
daily_raw = pd.read_csv(daily_path, dtype={"Id": "string"})
minute_raw = pd.read_csv(minute_path, dtype={"Id": "string"})
print(f"Daily source: {daily_path.name}; {len(daily_raw):,} rows")
print(f"Minute source: {minute_path.name}; {len(minute_raw):,} rows")
ids = sorted(set(daily_raw["Id"]) & set(minute_raw["Id"]))
if not 0 <= index < len(ids):
    parser.error("Participant index out of range")
PERSON_ID = ids[index]


def prepare_person(person_id):
    pid = str(person_id)
    d = daily_raw.loc[daily_raw["Id"] == pid].copy()
    m = minute_raw.loc[minute_raw["Id"] == pid].copy()
    if d.empty or m.empty:
        raise ValueError(f"ID {pid} must be present in both source files.")
    required = set(STEP_COLS) | {"Id", "ActivityHour"}
    if not required.issubset(m.columns):
        raise ValueError("Minute file does not have the required columns.")
    exact_d = int(d.duplicated().sum())
    exact_m = int(m.duplicated().sum())
    d = d.drop_duplicates()
    m = m.drop_duplicates()
    d["Date"] = pd.to_datetime(d["ActivityDay"], format="%m/%d/%Y")
    m["Time"] = pd.to_datetime(
        m["ActivityHour"], format="%m/%d/%Y %I:%M:%S %p")
    if d.duplicated("Date").any() or m.duplicated("Time").any():
        raise ValueError("Conflicting duplicate dates/hours need review.")
    if not m["Time"].eq(m["Time"].dt.floor("h")).all():
        raise ValueError("ActivityHour must identify an exact clock hour.")
    d["StepTotal"] = pd.to_numeric(d["StepTotal"], errors="coerce")
    d_bad = (d["StepTotal"].isna() | d["StepTotal"].lt(0) |
             d["StepTotal"].mod(1).ne(0))
    d.loc[d_bad, "StepTotal"] = np.nan
    v = m[STEP_COLS].apply(pd.to_numeric, errors="coerce")
    m_bad = v.isna() | v.lt(0) | v.mod(1).ne(0)
    m[STEP_COLS] = v.mask(m_bad)
    d = d.sort_values("Date").reset_index(drop=True)
    m = m.sort_values("Time").reset_index(drop=True)
    d["Weekday"] = d["Date"].dt.day_name()
    d["Weekend"] = d["Date"].dt.dayofweek >= 5
    m["Date"] = m["Time"].dt.normalize()
    m["Hour"] = m["Time"].dt.hour
    m["HourSteps"] = m[STEP_COLS].sum(axis=1, min_count=60)
    m["ActiveMinutes"] = m[STEP_COLS].gt(0).sum(axis=1).where(
        m[STEP_COLS].notna().all(axis=1))
    expected_d = pd.date_range(d["Date"].min(), d["Date"].max(), freq="D")
    expected_h = pd.date_range(m["Time"].min(), m["Time"].max(), freq="h")
    audit = pd.Series({
        "Unique daily dates": d["Date"].nunique(),
        "Exact duplicate daily rows removed": exact_d,
        "Exact duplicate hourly rows removed": exact_m,
        "Invalid/missing daily counts": int(d_bad.sum()),
        "Invalid/missing minute cells": int(m_bad.to_numpy().sum()),
        "Missing daily dates inside range": len(expected_d.difference(d["Date"])),
        "Missing hours inside range": len(expected_h.difference(m["Time"])),
        "Recorded minute slots": len(m) * 60,
    })
    if d["StepTotal"].notna().sum() == 0:
        raise ValueError("No valid daily step counts remain.")
    return d, m, audit

d, m, audit = prepare_person(PERSON_ID)
print(audit.to_string())
print("Daily coverage:", d["Date"].min().date(), "to", d["Date"].max().date())
print("Minute coverage:", m["Time"].min(), "to", m["Time"].max())


steps = d["StepTotal"].dropna()
daily_summary = pd.Series({
    "Valid days": len(steps),
    "Mean steps/day": steps.mean(),
    "Median steps/day": steps.median(),
    "Standard deviation (steps)": steps.std(),
    "Minimum": steps.min(),
    "25th percentile": steps.quantile(.25),
    "75th percentile": steps.quantile(.75),
    "Maximum": steps.max(),
    "Days at/above reference": int(steps.ge(REFERENCE_STEPS).sum()),
    "Percent at/above reference": 100 * steps.ge(REFERENCE_STEPS).mean(),
})
print(daily_summary.round(2).to_string())
fig, ax = plt.subplots(figsize=(9, 3.3))
ax.plot(d["Date"], d["StepTotal"], "o-", color="#176B60", markersize=4)
ax.axhline(steps.mean(), color="#334155", ls="--", label="Mean")
ax.axhline(REFERENCE_STEPS, color="#B7791F", ls=":", label="10,000 reference")
ax.set(title=f"Daily steps for participant {index}",
       xlabel="Date (2016)", ylabel="Steps/day")
ax.xaxis.set_major_locator(mdates.DayLocator(interval=4))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
ax.set_ylim(bottom=0)
ax.legend(loc="upper right", fontsize=8)
ax.grid(axis="y", alpha=.2)
fig.tight_layout()
plt.savefig("daily.png", bbox_inches="tight")
plt.close()


weekday_summary = d.groupby("Weekday")["StepTotal"].agg(
    n="count", mean="mean", median="median").reindex(WEEKDAYS)
weekend_summary = d.groupby("Weekend")["StepTotal"].agg(
    n="count", mean="mean", median="median")
weekend_summary.index = weekend_summary.index.map(
    {False: "Weekday", True: "Weekend"})
print("By weekday:\n" + weekday_summary.round(2).to_string())
print("\nPooled comparison:\n" + weekend_summary.round(2).to_string())
fig, ax = plt.subplots(figsize=(9, 3.4))
x = np.arange(7)
ax.bar(x, weekday_summary["mean"], color="#CCE8DF", label="Mean")
for i, day in enumerate(WEEKDAYS):
    y = d.loc[d["Weekday"] == day, "StepTotal"].dropna()
    offsets = (np.linspace(-.14, .14, len(y)) if len(y) > 1
               else np.zeros(len(y)))
    ax.scatter(i + np.asarray(offsets), y, color="#176B60", s=24, zorder=3)
ax.set_xticks(x, [f"{day[:3]}\n(n={int(n)})"
                   for day, n in zip(WEEKDAYS, weekday_summary["n"].fillna(0))])
ax.set(title=f"Day-of-week variation: participant {index}",
       xlabel="Weekday (points are individual dates)", ylabel="Steps/day")
ax.set_ylim(bottom=0)
ax.grid(axis="y", alpha=.2)
ax.legend(fontsize=8)
fig.tight_layout()
plt.savefig("weekday.png", bbox_inches="tight")
plt.close()


def reconcile(d, m):
    by_date = m.groupby("Date").agg(
        hours=("Time", "nunique"),
        valid_hours=("HourSteps", "count"),
        minute_steps=("HourSteps", lambda s: s.sum(min_count=24)),
        active_minutes=("ActiveMinutes", lambda s: s.sum(min_count=24)))
    by_date["complete"] = (by_date["hours"].eq(24) &
                           by_date["valid_hours"].eq(24))
    by_date.loc[~by_date["complete"],
                ["minute_steps", "active_minutes"]] = np.nan
    joined = d.set_index("Date")[["StepTotal"]].join(by_date, how="outer")
    has_daily = joined["StepTotal"].notna()
    has_minute = joined["hours"].notna()
    complete = joined["complete"].eq(True)
    joined["difference"] = joined["minute_steps"] - joined["StepTotal"]
    joined["status"] = np.select(
        [~has_minute, ~complete, ~has_daily, joined["difference"].eq(0)],
        ["No minute rows", "Partial/invalid minute day",
         "No valid daily total", "Agree"], default="Mismatch")
    return joined

comparison = reconcile(d, m)
print("Date reconciliation:\n" + comparison["status"].value_counts().to_string())
flagged = comparison.loc[comparison["status"] != "Agree",
    ["StepTotal", "hours", "minute_steps", "difference", "status"]]
print("\nExceptions (NaN means unavailable):\n" + flagged.to_string())
matched = comparison.loc[comparison["status"] == "Agree"].copy()
print(f"\nComplete dates with exact agreement: {len(matched)}")


matched_hours = m.loc[m["Date"].isin(matched.index)].copy()
hourly = matched_hours.groupby("Hour")["HourSteps"].agg(
    n="count", mean="mean").reindex(range(24))
heat = matched_hours.pivot(index="Date", columns="Hour", values="HourSteps")
heat = heat.reindex(columns=range(24))
print("Dates per hour:", int(hourly["n"].min()), "to", int(hourly["n"].max()))
peak_hour = hourly["mean"].idxmax()
morning_share = 100 * hourly.loc[9:12, "mean"].sum() / hourly["mean"].sum()
print(f"Highest mean hour: {peak_hour:02d}:00; "
      f"{hourly.loc[peak_hour, 'mean']:.2f} steps/hour")
print(f"Share of steps from 09:00 to 12:59: {morning_share:.2f}%")
fig, axes = plt.subplots(2, 1, figsize=(9, 6.8),
                         gridspec_kw={"height_ratios": [1, 2]})
axes[0].plot(hourly.index, hourly["mean"], "o-", color="#176B60", markersize=3)
axes[0].set(title=f"Hourly activity: participant {index} ({len(matched)} dates)",
            ylabel="Mean steps/hour", xlabel="Clock hour")
axes[0].set_xticks(range(0, 24, 2))
axes[0].set_ylim(bottom=0)
axes[0].grid(alpha=.2)
im = axes[1].imshow(heat.to_numpy(), aspect="auto", cmap="YlGnBu",
                    interpolation="nearest", vmin=0)
axes[1].set_xticks(range(0, 24, 2))
rows = np.arange(0, len(heat), 4)
axes[1].set_yticks(rows, heat.index[rows].strftime("%d %b"))
axes[1].set(xlabel="Clock hour", ylabel="Date (2016)",
            title="Each row is one complete, agreeing date")
fig.colorbar(im, ax=axes[1], label="Steps/hour", pad=.02)
fig.tight_layout()
plt.savefig("hourly.png", bbox_inches="tight")
plt.close()


active = matched["active_minutes"]
active_share = 100 * active.sum() / (len(matched) * 1440)
print(f"Mean minutes with steps per day: {active.mean():.2f}")
print(f"Range of minutes with steps: {active.min():.0f} to {active.max():.0f}")
print(f"Recorded minute slots with steps: {active_share:.2f}%")
print(f"Recorded zero-step slots: {100 - active_share:.2f}%")
correlation = matched["StepTotal"].corr(active)
print(f"Descriptive Pearson correlation: {correlation:.3f}")
fig, ax = plt.subplots(figsize=(8, 3.3))
ax.scatter(active, matched["StepTotal"], color="#176B60", alpha=.8)
ax.set(title=f"Stepping duration and daily totals: participant {index}",
       xlabel="Recorded minutes with at least one step/day",
       ylabel="Daily steps")
ax.grid(alpha=.2)
fig.tight_layout()
plt.savefig("duration.png", bbox_inches="tight")
plt.close()


without_final = d.loc[d["Date"] < d["Date"].max(), "StepTotal"].dropna()
sensitivity = pd.DataFrame({
    "All valid daily dates": [len(steps), steps.mean(), steps.median()],
    "Exclude final daily date": [len(without_final), without_final.mean(),
                                  without_final.median()],
    "Complete agreeing dates": [len(matched), matched["StepTotal"].mean(),
                                matched["StepTotal"].median()],
}, index=["Number of dates", "Mean steps/day", "Median steps/day"]).T
print(sensitivity.round(2).to_string())
print("\nChange in mean after excluding final date (%):",
      round(100 * (without_final.mean() / steps.mean() - 1), 2))


available_ids = sorted(set(daily_raw["Id"]) & set(minute_raw["Id"]))
verified = []
from collections import Counter
coverage = Counter()
for pid in available_ids:
    other_d, other_m, _ = prepare_person(pid)
    other_join = reconcile(other_d, other_m)
    coverage.update(other_join["status"])
    assert other_d["Id"].eq(pid).all() and other_m["Id"].eq(pid).all()
    assert other_d["Date"].is_monotonic_increasing
    assert other_m["Time"].is_monotonic_increasing
    assert other_d["Date"].is_unique and other_m["Time"].is_unique
    assert other_join["status"].eq("Agree").any()
    verified.append(pid)
print(f"Preparation and reconciliation passed for {len(verified)} IDs.")
print("The reported analysis remains:", index)
print(coverage)
