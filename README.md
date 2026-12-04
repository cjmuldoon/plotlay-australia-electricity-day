# Australia's electricity over a real 24 hours

![Australia's power stations at 12:30 on 19 September 2026, sized by output and coloured by fuel](visuals/midday_16x9.png)

> **A replay of what was recorded on one past day, not live and not a forecast.**

Every 5 minutes of **Saturday 19 September 2026**, from AEMO's published data: 388 power stations in the National
Electricity Market and Western Australia's South West Interconnected System, the six interconnectors between the
states, and AEMO's rooftop solar estimates.

- At 12:30 renewables and storage supplied **80.4%** of the NEM, an all-time record reported by AEMO (Quarterly Energy
  Dynamics Q3 2026). Rooftop solar alone gave 51.8%. Recomputed from these files: 80.3%.
- Output peaked at **35.7 GW** (NEM and SWIS, with rooftop solar) at 12:30, with batteries and pumps taking in 5.8 GW.
- At the evening peak, 18:45, coal was 53% of NEM supply and batteries sent out **4.6 GW**, a fifth of it.
- Over the day: 636 GWh, black coal 30.2%, wind 21.4%, rooftop solar 20.4%, solar farms 9.5%, brown coal 8.1%.
- South Australia at 13:30: rooftop solar sent out an estimated 1,913 MW, 83% of the 2,316 MW made in the state;
  its batteries took in 623 MW, and AEMO reports grid demand of -38 MW for the half hour ending 13:30.

Showcase page: https://www.getplotlay.com/showcase/australia-electricity-day/
The example in Plotlay: https://app.plotlay.io/?example=australia-electricity-day

## What is here

- `data/`: units with their places and fuels, the 5-minute series, the interconnectors and their flows, regional demand,
  the transmission lines, and the key numbers (see `data/README.md` for every source, convention and what was left out).
- `python/australia_electricity_day.ipynb`: a narrated notebook that recomputes AEMO's renewable share half-hourly from
  these files and charts the mix, the batteries and the interconnectors.
- `scripts/`: the Python that built `data/` from AEMO's and Geoscience Australia's files.
- `visuals/`: pictures from Plotlay, 16:9 and 1:1, including `sa_midday_*` (South Australia at 13:30).

## Read it carefully

- Times are NEM market time (AEST, UTC+10) at the end of each 5-minute interval. Western Australia is moved to the
  same clock: 10:30 in Perth is 12:30 here.
- The record is AEMO's number. Small non-scheduled generators have no 5-minute data, so sums from these files run a
  little under AEMO's.
- Rooftop solar is AEMO's half-hourly estimate per region, placed at the capital: a million roofs, not one site.
- Station places come from Geoscience Australia, OpenStreetMap or the nearest GA substation; 19 small units could not be
  placed (99.7% of large-scale output is placed).

## Licences

Code MIT (`LICENSE`); data we made CC BY 4.0 (`LICENSE-DATA`), except `data/units_osm_places.csv`, ODbL 1.0. Sources and
credits in `NOTICE`. Made with [Plotlay](https://www.getplotlay.com).
