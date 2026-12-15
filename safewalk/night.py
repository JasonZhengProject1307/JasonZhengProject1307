"""Exercise the team scoring module with illustrative inputs for one street."""
from score import NIGHT_HOURS, is_open, latest_closing_hour, score_edge


def example():
    close = latest_closing_hour("Mo-Su 16:00-23:00")
    opened = [is_open(close, hour) for hour in NIGHT_HOURS]
    return score_edge(
        {"highway": "residential"}, 120, light_count=4, addresses=9,
        open_venue_weights=[3 if active else 0 for active in opened],
        refuge_distances=[45 if active else 450 for active in opened],
        hour_ratios=[1, .95, .85, .8, .65, .45, .3, .15],
    )


if __name__ == "__main__":
    edge = example()
    print("hour,activity,refuge,composite")
    for row in zip(NIGHT_HOURS, edge["activity"], edge["refuge"], edge["safety_by_hour"]):
        print("%02d:00,%.3f,%.3f,%.3f" % row)
