"""Illustrative walking costs on a fictional neighbourhood graph."""
import argparse
import heapq
from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Street:
    start: str
    end: str
    metres: int
    light: float
    activity_day: float
    activity_night: float
    visibility: float
    refuge: float
    enclosure: float

    def cost(self, hour, preference):
        night = hour >= 18 or hour < 6
        activity = self.activity_night if night else self.activity_day
        light = self.light if night else 1
        benefit = (light + activity + self.visibility + self.refuge + 1 - self.enclosure) / 5
        return self.metres * (1 + preference * (1 - benefit))


STREETS = [
    Street("Station", "Market", 220, .1, 1, .05, .75, .7, .3),
    Street("Market", "Library", 230, .2, 1, .1, .7, .65, .35),
    Street("Station", "Square", 260, .95, .6, .8, .9, .9, .15),
    Street("Square", "Library", 280, .9, .6, .8, .85, .9, .2),
]


def route(streets, origin, destination, hour, preference):
    if not 0 <= hour < 24 or not 0 <= preference <= 5:
        raise ValueError("Expected hour 0–23 and preference 0–5")
    graph = defaultdict(list)
    for edge in streets:
        graph[edge.start].append((edge.end, edge))
        graph[edge.end].append((edge.start, edge))
    if origin not in graph or destination not in graph:
        raise ValueError("Unknown endpoint")
    queue = [(0, 0, (origin,))]
    visited = set()
    while queue:
        cost, distance, path = heapq.heappop(queue)
        node = path[-1]
        if node in visited:
            continue
        if node == destination:
            return path, distance, cost
        visited.add(node)
        for neighbour, edge in graph[node]:
            if neighbour not in visited:
                heapq.heappush(queue, (cost + edge.cost(hour, preference),
                                       distance + edge.metres, path + (neighbour,)))
    raise ValueError("No connected route")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--hour", type=int, default=21)
    parser.add_argument("--preference", type=float, default=2)
    args = parser.parse_args()
    path, metres, cost = route(STREETS, "Station", "Library", args.hour, args.preference)
    print(" → ".join(path), f"| {metres} m | weighted cost {cost:.1f}")
