# SafeWalk · how street conditions change at night

[Scoring module](score.py) · [Run an example](night.py) · [Hourly values](night.csv)

Our COMP5216 team built a React Native and Expo route planner and received the Best Creative Award. My contribution included lighting and address data, venue closing hours, campus help points and the survey-weighted scoring update. The team integrated 13 spatial layers. This extract covers the shared scoring work. The full app, mapping credentials and raw layers stay outside the repository.

![Eight scores before and after a venue closes](evening.svg)

## What changes at 23:00?

Run `python night.py` in this directory with Python 3.12. The original scoring functions process a fictional 120 m street. When a venue closes, the example moves the nearest available refuge from 45 m to 450 m. With less activity, the composite falls from 0.801 to 0.522. Lighting, surveillance and enclosure stay fixed.

The five weights reflect reported reasons for feeling unsafe in the YourGround NSW survey. The composite describes perceived conditions and gives no guarantee about safety or crime risk.

[Separate routing demo](routes.py) uses a simplified fictional network and its own weights. It illustrates path selection independently of the team module.
