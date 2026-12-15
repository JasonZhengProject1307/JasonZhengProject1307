# SafeWalk · Route planning across time

## Runnable example · fictional streets

[Read the routing code](routes.py). This standalone example uses invented weights and four streets. It illustrates a trade-off without reproducing the team's scoring model. Dijkstra's algorithm minimises distance multiplied by a penalty for low environmental scores.

| Hour | Preference | Intermediate stop | Distance |
|---|---:|---|---:|
| 12 | 2 | Market | 450 m |
| 21 | 2 | Square | 540 m |
| 21 | 0 | Market | 450 m |

Run `python safewalk/routes.py --hour 21 --preference 0` from the repository root to remove the penalty. At night the market loses most of its activity, so with preference 2 the algorithm accepts a 90 m detour.

## Original project

A street surrounded by shops can be lively at lunchtime and quiet after closing. Our team explored how a mobile route planner could represent that change.

## My contribution
I wrote approximately 1,200 lines of Python to combine 13 spatial layers into five indicators covering lighting, street activity, natural surveillance, access to refuge and enclosure. I worked with teammates to display time-dependent scores in a React Native and Expo app.

## Interpretation
The score describes environmental conditions along a route. It cannot establish that a particular walk is safe. Our team received the Best Creative Award.
