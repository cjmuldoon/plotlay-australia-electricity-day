# Australia's electricity over a real 24 hours: the data

Built 3 December 2026. Everything here is a replay of recorded data for one past day. None of it is a forecast.

## The day: Saturday 19 September 2026

Chosen because AEMO reported an all-time NEM record that day, and the day sits inside the NEMWeb daily archive (which runs from 22 November 2025) with WEM data for the same day.

Official record, AEMO Quarterly Energy Dynamics Q3 2026 (PDF dated 5 November 2026), https://www.aemo.com.au/-/media/files/major-publications/qed/2026/qed-q3-2026.pdf

- Section 2.4.3, page 40: "Peak renewable and storage contribution reached an all-time high of 80.4% during the half-hour ending at 1230 hrs on Saturday, 19 September 2026. This was 3.2 pp higher the same period last year and exceeded the previous record, set in October 2025, by 1.8 pp (Figure 58). At the time of the peak, distributed PV provided 51.8% of total generation, with grid-scale solar and wind contributing 16.4% and 11.2%, respectively."
- Executive summary, page 3: "Renewable contribution at half-hourly level also reached a new record, supplying 80.4% of total NEM generation on Saturday 19 September, up from the previous record of 78.6% set in Q4 2025." (The summary says the previous record was 78.6% in Q4 2025; section 2.4.3 says October 2025. October is in Q4, so they agree.)
- Same day, page 38: "On Saturday, 19 September 2026, during the half-hour ending at 1230 hrs, peak battery charging reached 4,414 MW, surpassing the previous record set in Q2 2026 by 762 MW."
- Same day, page 11: "South Australia recorded a new Q3 minimum of -38 MW for the half-hour ending 1330 hrs on Saturday 19 September."
- Next day, for context only: "on Sunday, 20 September 2026 at the half-hour ending in 1300 hrs, maximum renewable and storage potential contribution also set a record at 115%". That is a potential measure, not a share of actual supply. Do not present it as a share above 100%.

How AEMO defines the share (QED Q3 2026, footnote 31): "Peak renewable and storage contribution is calculated as a share of total generation (either NEM-wide or regional). This measure is calculated on a half-hourly basis, because this is the granularity of estimated output data for distributed PV. Renewable generation and storage includes grid-scale wind and solar, hydro generation (including pumped hydro), biomass, battery discharge and distributed PV. Total generation = large-scale generation + estimated distributed PV output."

So AEMO's figure includes rooftop PV estimates and battery discharge, and covers the NEM only (not WA).

### Our check against the record

Computed from these files with AEMO's definition (Wind + Solar + Hydro + Bioenergy + Battery discharge + Rooftop solar, over all positive output plus rooftop, half-hour averages of the 5-minute data):

| | Ours | AEMO |
|---|---|---|
| Peak share, NEM | 80.3%, half-hour ending 12:30 | 80.4%, half-hour ending 12:30 |
| Rooftop share at the peak | 52.0% | 51.8% |
| Grid solar share | 16.4% | 16.4% |
| Wind share | 10.9% | 11.2% |
| Battery charging, half-hour ending 12:30 | 4,291 MW (highest half-hour 4,404 MW, ending 13:00) | 4,414 MW |
| SA demand minimum | -61.8 MW TOTALDEMAND at 13:30 (5-minute) | -38 MW operational demand, half-hour ending 13:30 |

Why the small gaps: our large-scale side is only units in DISPATCH_UNIT_SCADA (scheduled, semi-scheduled and some non-scheduled units), so small non-scheduled wind and solar that AEMO estimates are missing (wind 10.9% against 11.2%). AEMO may also use a revised rooftop estimate; we used the ROOFTOP_PV ACTUAL "MEASUREMENT" series (the "SATELLITE" series gives 80.5% and 52.5%, also close). Battery charging differs by about 120 MW at 12:30 for the same reason (a few small batteries and loads not in SCADA, or AEMO's settlement data). SA's -38 MW is AEMO's half-hourly operational demand; TOTALDEMAND in DispatchIS is a 5-minute dispatch quantity and is not the same measure, so do not quote -61.8 MW as the record.

Say "AEMO reported a record 80.4%" and quote AEMO's number. Our 80.3% is a recomputation to show the replay matches.

## Time convention

- All times are NEM market time: AEST, UTC+10, no daylight saving (NEM market time never changes, even when Sydney and Melbourne are on daylight time).
- Times are interval END, as AEMO stamps them. The 288 stops run 2026-09-19T00:05 to 2026-09-20T00:00. The last stop (00:00 on the 20th) is the interval 23:55 to 24:00 on the 19th. This is exactly the content of AEMO's daily archive zip for 20260919.
- Nuance: in DISPATCH_UNIT_SCADA the stamp is the end of the dispatch interval but the reading is the SCADA snapshot taken near its start. We keep AEMO's stamp.
- WEM (WA) runs on AWST, UTC+8. Since the October 2023 reform the WEM uses 5-minute dispatch intervals. WEM files stamp each interval by its START ("A 5-minute period commencing at 0, 5, ... minutes past the hour"). A WEM interval starting at AWST t is placed at NEM stop t + 2 h + 5 min. So the WA part of this day is AWST 18 Sep 22:00 to 19 Sep 21:55. Checked: WA battery charging in FacilitySCADA lines up interval for interval with Operational Withdrawal in the same shifted interval.
- WA rooftop (AEMO WA Estimated DPV Generation) is a point estimate every 5 minutes; NEM stop T takes the estimate stamped AWST T - 2 h.
- NEM rooftop is half-hourly. INTERVAL_DATETIME in ROOFTOP_PV_ACTUAL is the half-hour ending time (MMS Data Model). Each half-hour value is repeated on the six 5-minute stops inside it (stops 00:05 to 00:30 take the value for the half-hour ending 00:30).

## Files

| File | Rows | What |
|---|---|---|
| units.csv and units_osm_places.csv | 337 + 106 | Together 443: 373 NEM DUIDs with non-zero SCADA that day, 63 WEM facilities with non-zero SCADA, 6 rooftop points (5 NEM regions + WA SWIS). Columns: key, name, station, fuel, region, capacity_mw, lat, lng, location_source. The 106 units placed from OpenStreetMap are in units_osm_places.csv (ODbL) |
| series.csv | 127,580 | key, time, mw (one decimal). 288 stops per key, except CHALLHWF (3 missing) and YAMBUKWF (1 missing): AEMO had no SCADA row for those intervals; not filled |
| interconnectors.csv | 6 | key, plain name, from/to region, positive direction, day's min and max export and import limits, route source, WKT route |
| interconnector_series.csv | 1,728 | key, time, mw (MWFLOW, signed), export_limit, import_limit, 288 per interconnector |
| regions.csv | 1,728 | region, time, demand_mw, measure. NEM regions: TOTALDEMAND from DISPATCHREGIONSUM. WEM: Operational Demand (AEMO WA) |
| transmission.geojson | 3,144 lines, 1.07 MB | GA power lines of 66 kV and above, Douglas-Peucker 0.005 degrees (about 500 m), coordinates to 4 decimals. Properties: name, voltage_kv, class (500, 330, 275, 220, 132, HVDC, other), state, status, underground, attr_source_osm |
| numbers.json | | Key facts computed from the files above |

Signs: battery DUIDs are bidirectional and keep AEMO's sign (negative = charging). Pump loads (Tumut 3 pumps SNOWYP, Wivenhoe PUMP2, Shoalhaven SHPUMP) are registered as loads with positive SCADA for consumption; we flipped them to negative and gave them fuel Hydro. Totals of "output" count positive values only.

Fuel mapping (NEM): from the Registration and Exemption List, "Fuel Source - Primary" and "Fuel Source - Descriptor": Fossil + Black Coal = Black coal; Fossil + Brown Coal = Brown coal; Fossil + natural gas, coal seam methane, waste coal mine gas, ethane, gas/oil and gas/diesel blends = Gas; Fossil + Diesel or Kerosene = Diesel and other; Hydro; Wind; Solar; Battery Storage (and DC-coupled) = Battery; Renewable/Biomass/Waste = Bioenergy. Two DUIDs missing from the current list were set by hand from the MMS STATION table: PORTWF (Portland Wind Farm, Wind) and PIONEER (Pioneer Sugar Mill, Bioenergy). WEM: AEMO WA publishes no fuel, so fuel was set by hand from facility name and owner (scripts/build_units_wem.py). Kwinana Waste to Energy is classed Bioenergy (municipal waste); the Tesla small generators in WA as Diesel and other.

Interconnectors (AEMO MMS INTERCONNECTOR table, REGIONFROM to REGIONTO; positive MWFLOW is from REGIONFROM to REGIONTO):

| key | name | positive MWFLOW |
|---|---|---|
| NSW1-QLD1 | NSW to Queensland (QNI) | NSW to Queensland |
| N-Q-MNSP1 | NSW to Queensland (Terranora, Directlink) | NSW to Queensland |
| VIC1-NSW1 | Victoria to NSW (VNI) | Victoria to NSW |
| V-SA | Victoria to South Australia (Heywood) | Victoria to South Australia |
| V-S-MNSP1 | Victoria to South Australia (Murraylink) | Victoria to South Australia |
| T-V-MNSP1 | Tasmania to Victoria (Basslink) | Tasmania to Victoria |

Each WKT is drawn from the from_region end to the to_region end, so positive flow follows the drawing direction. Routes chain GA power line geometries between GA substations: QNI Armidale, Dumaresq, Bulli Creek; Directlink Mullumbimby, Bungalora, Terranora, Mudgeeraba; VNI South Morang, Dederang, Wodonga, Jindera; Heywood link Heywood to South East; Murraylink Red Cliffs to Monash; Basslink George Town to Loy Yang. All under 60 points. VNI in reality is several parallel paths (also Dederang to Murray and Red Cliffs to Buronga); we draw the main eastern path. Export and import limits change every 5 minutes with network conditions; per-interval values are in interconnector_series.csv. Import limits are negative numbers (limit in the reverse direction); on some intervals a constraint pushes both limits to the same side of zero.

## Sources and licences

### AEMO market data (NEMWeb, WEM, Registration list, MMS Data Model)

Licence: AEMO Copyright Permissions, https://www.aemo.com.au/privacy-and-legal-notices/copyright-permissions (aemo.com.au refuses scripted requests with HTTP 403, so the text was read from the Internet Archive copy of 24 November 2026: https://web.archive.org/web/20261124132653/https://www.aemo.com.au/privacy-and-legal-notices/copyright-permissions). Operative sentences:

- "AEMO Material comprises documents, reports, sound and video recordings and any other material created by or on behalf of AEMO and made publicly available by AEMO."
- "In addition to the uses permitted under copyright laws, AEMO confirms its general permission for anyone to use AEMO Material for any purpose, but only with accurate and appropriate attribution of the relevant AEMO Material and AEMO as its author."
- "You do not need to obtain specific permission to use AEMO Material in this way."
- "To be clear, confidential documents and any reports commissioned by another person or body who may own the copyright in them are not AEMO Material, and these permissions do not apply to those documents."

Reading: NEMWeb files, WEM public data on data.wa.aemo.com.au and the Registration and Exemption List are material created by AEMO and made publicly available, so they may be republished (including in a public GitHub repo) and shown in a commercial product, with attribution to AEMO. No specific credit format is given; "accurate and appropriate attribution" naming AEMO as author is the test. The WEM site adds a disclaimer: "Data provided herein is published by AEMO to provide information about the Wholesale Electricity Market in Western Australia's South West Interconnected System. AEMO reserves the right to modify the form and content of the data provided for any reason at any time." and "To the extent permitted by law, AEMO is not liable in any way for any loss or damage whatsoever arising directly or indirectly out of or in connection with the use of, or inability to use, this information."

Files used:

- Unit SCADA: https://nemweb.com.au/Reports/Archive/Dispatch_SCADA/PUBLIC_DISPATCHSCADA_20260919.zip (table DISPATCH UNIT_SCADA)
- Region demand and interconnectors: https://nemweb.com.au/Reports/Archive/DispatchIS_Reports/PUBLIC_DISPATCHIS_20260919.zip (DISPATCH REGIONSUM, DISPATCH INTERCONNECTORRES; INTERVENTION = 0 rows only)
- Rooftop PV: https://nemweb.com.au/Reports/Archive/ROOFTOP_PV/ACTUAL/PUBLIC_ROOFTOP_PV_ACTUAL_MEASUREMENT_20260917.zip (weekly zip covering 17 to 23 September; SATELLITE zip of the same week also downloaded for comparison)
- Registration and Exemption List (sheet "PU and Scheduled Loads"): https://www.aemo.com.au/-/media/files/electricity/nem/participant_information/nem-registration-and-exemption-list.xlsx (downloaded 3 Dec 2026)
- MMS Data Model, September 2026: https://nemweb.com.au/Data_Archive/Wholesale_Electricity/MMSDM/2026/MMSDM_2026_09/MMSDM_Historical_Data_SQLLoader/DATA/ (DUDETAILSUMMARY, DUDETAIL, STATION, INTERCONNECTOR)
- WEM Facility SCADA: https://data.wa.aemo.com.au/datafiles/facility-scada-csv/FacilityScada-2026-09.csv ("Average MWh" per 5-minute interval; multiplied by 12 to give average MW)
- WEM facilities: https://data.wa.aemo.com.au/datafiles/post-facilities/facilities.csv
- WEM Operational Demand: https://data.wa.aemo.com.au/datafiles/operational-demand-withdrawal-csv/OperationalDemandWithdrawal-2026.csv
- WA rooftop estimate: https://data.wa.aemo.com.au/datafiles/estimated-dpv-csv/distributed-pv-new-2026.csv (AEMO WA: "Estimated Distributed Photovoltaic (DPV) generation is the average estimated total of DPV generation in the SWIS as at a specific point in time. The estimate includes the generation used to supply behind-the-meter loads.")
- AEMO QED Q3 2026 (the record): URL above

### Geoscience Australia: Electricity Infrastructure (Major Power Stations, Substations, Power Lines)

- Service: https://services.ga.gov.au/gis/rest/services/Electricity_Infrastructure/MapServer (layers 0 Substations, 1 Major Power Stations, 2 Power Lines). GeoJSON via `/<layer>/query?where=1%3D1&outFields=*&outSR=4326&f=geojson`, paged at 1,000 (scripts/fetch_ga.py). Counts on 3 Dec 2026: 430 power stations, 1,866 substations, 3,147 lines.
- Licence, from the layer item info: "This material is released under the Creative Commons Attribution 4.0 International Licence." Copyright: "© Commonwealth of Australia (Geoscience Australia) 2026". Same text on all three layers. The licence note also says: "This dataset should not be relied upon as a substitute for safety services like 'Dial Before You Dig' or 'Look Up and Live' ... Geoscience Australia has tried to make the information in this product as accurate as possible. However, it does not guarantee that the information is totally accurate or complete."
- Note: GA records OpenStreetMap as the attribute source for 473 of its 3,147 lines, 28 stations and some substations. GA publishes the whole dataset under CC BY 4.0; we keep a flag (`attr_source_osm`) in transmission.geojson so those lines can carry the OSM credit too.
- The older GA services (National_Electricity_Infrastructure, Foundation_Electricity_Infrastructure) answered 403 during this build; the 2026 Electricity_Infrastructure service is the current one.

### OpenStreetMap (some unit locations)

- Overpass API query: `nwr["power"="plant"](area:AU)`, `out center tags`, run 3 Dec 2026, 967 plants. Licence: Open Database License (ODbL) 1.0, https://www.openstreetmap.org/copyright. Credit: "© OpenStreetMap contributors".
- Used only where GA has no such station (newer wind, solar and battery sites). 95 NEM units and 11 WEM units, carrying 8.6% of the day's output (10.8% of large-scale output). Each such row says so in location_source with the OSM element id.
- ODbL share-alike: the OSM-located units are in their own file, units_osm_places.csv, offered under ODbL 1.0. A map picture or video made from them is a Produced Work and needs only the credit. Without them, GA alone places 88.9% of large-scale output (GA stations 85.8% plus GA substations 3.0%); that is why OSM is used.

### Open Electricity (formerly OpenNEM): NOT USED

- Licence page https://platform.openelectricity.org.au/license, "Last updated: 11 October 2026": "Data and content published through the Service are licensed under the Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0) licence." Not covered by the standard licence: "including the data or Agent Outputs in a product, service, app, report or dashboard that you sell, or that supports a paid product or service". Commercial use needs their Enterprise licence.
- Plotlay is a paid product, so no Open Electricity data was used anywhere here, including facility coordinates.

## Credit lines to print

Short (on the map):

> Data: AEMO (NEM and WEM market data; rooftop solar is an AEMO estimate). Locations and lines: Geoscience Australia, CC BY 4.0; © OpenStreetMap contributors (ODbL).

Full (in the panel or credits):

> Electricity market data: Australian Energy Market Operator (AEMO), NEMWeb and AEMO WA Wholesale Electricity Market data, used under AEMO's Copyright Permissions. Rooftop solar values are AEMO estimates (ROOFTOP_PV ACTUAL; WA Estimated DPV Generation). Record figure: AEMO Quarterly Energy Dynamics Q3 2026.
> Power station locations, substations and transmission lines: Geoscience Australia, Electricity Infrastructure, © Commonwealth of Australia (Geoscience Australia) 2026, licensed under CC BY 4.0.
> Some power station locations: © OpenStreetMap contributors, available under the Open Database License.

## Locations

Order tried for each unit: (1) GA Major Power Stations by normalised name within the unit's state, with fuel checked, or a manual match in scripts/locations_manual.py; (2) OpenStreetMap power=plant by name (or manual); (3) the GA substation the plant connects to, or the nearest named one, marked "approximate" (24 NEM units and 3 WEM, mostly new batteries and a few wind farms: for example Supernode BESS at South Pine, Orana BESS at Wellington, Clarke Creek wind farm at Broadsound; these dots can be 0 to about 40 km off).

Share of the day's output (positive MWh, NEM + WEM, 636.2 GWh including rooftop):

| location_source | GWh | % of all output | % of large-scale output |
|---|---|---|---|
| GA Major Power Stations | 434.6 | 68.3% | 85.8% |
| OpenStreetMap | 54.9 | 8.6% | 10.8% |
| GA Substations (approximate) | 15.3 | 2.4% | 3.0% |
| Rooftop (regional totals at capital cities) | 129.9 | 20.4% | |
| Unplaced | 1.6 | 0.25% | 0.31% |

Large-scale output placed: 99.7%.

Unplaced (lat/lng empty; still in series.csv and in all totals):

| key | name | region | fuel | MWh that day |
|---|---|---|---|---|
| HD1WF1 | Hawkesdale Wind Farm | VIC1 | Wind | 959 |
| GUSF1 | Gunsynd Solar Farm | QLD1 | Solar | 246 |
| DIAPURWF1 | Diapur Wind Farm | VIC1 | Wind | 111 |
| TAMALA_PARK | Tamala Park landfill gas | WEM | Bioenergy | 71 |
| RED_HILL | Red Hill landfill gas | WEM | Bioenergy | 58 |
| BLAIRFOX_KARAKIN_WF1 | Karakin Wind Farm | WEM | Wind | 28 |
| SOUTH_CARDUP | South Cardup landfill gas | WEM | Bioenergy | 28 |
| BLAIRFOX_BEROSRD_WF1 | Beros Road Wind Farm | WEM | Wind | 20 |
| HENDERSON_RENEWABLE_IG1 | Henderson landfill gas | WEM | Bioenergy | 24 |
| SMFBESS1, SMFBESS2 | Summerfield BESS | SA1 | Battery | about 19 each charged, 0 discharged (commissioning) |
| MLB01 | Mortlake BESS | NSW1 | Battery | 1 discharged, 18 charged |
| BREMER_BAY_WF1, BIOGAS01, AMBRISOLAR_PV1, MBPS2PV1, LANCSF1, BOLIVPS1, TESLA_NORTHAM_G1 | small | | | under 10 each |

Other location notes: Snowy's Murray scheme (DUID MURRAY) is in NSW but registered in region VIC1; region follows AEMO. GA calls Capital Wind Farm "Capital Hill Wind Farm" and Dundonnell "Dunndonnell"; matched by hand. Several units share one GA point (for example all Eraring units and the Eraring battery). Rooftop points are regional totals placed at Sydney, Brisbane, Melbourne, Adelaide, Hobart and Perth, not sites.

## Left out, and why

- Small non-scheduled generators that have no row in DISPATCH_UNIT_SCADA: AEMO does not publish their 5-minute output there. This is why our wind share is 0.3 points under AEMO's.
- NSW1-SA1 (Project EnergyConnect): registered in the MMS INTERCONNECTOR table on 13 Aug 2026, but it has no rows in the DispatchIS results for 19 Sep 2026, so it is not in the files.
- WEM facilities with zero output all day (Muja 7 and 8, Cockburn, Kwinana GT3, Merredin, several Pinjar units and others): not in units.csv. Collie G1 shows only small negative values (station load), so it is in, with near-zero output.
- Units with zero SCADA all day in the NEM (reserve and placeholder DUIDs such as RT_* and DG_*, idle units).
- Non-market grids (NT, the Pilbara, remote WA towns): not part of the NEM or WEM. transmission.geojson still contains GA's lines there (state property tells them apart).
- Open Electricity: non-commercial licence (see above).
- Lines under 66 kV: not in GA's layer at all.

## Key numbers (numbers.json)

- Total output incl rooftop, NEM + WEM: max 35.7 GW at 12:30, min 20.7 GW at 04:40.
- Total output excl rooftop: max 25.3 GW at 18:45, min 16.7 GW at 14:05.
- Energy that day (NEM + WEM, 636 GWh): black coal 30.2%, wind 21.4%, rooftop solar 20.4%, grid solar 9.5%, brown coal 8.1%, battery discharge 3.5%, gas 3.3%, hydro 3.0%, bioenergy 0.5%.
- NEM renewable share (AEMO definition, half-hourly): max 80.3% in the half-hour ending 12:30 (AEMO: 80.4%); min 35.8% in the half-hour ending 24:00.
- At the record half-hour coal was 6.1 GW (18.9%); at the evening peak (18:45, highest NEM TOTALDEMAND, 22.7 GW) coal was 12.3 GW, 53.2% of NEM output, gas 1.4%, hydro 8.8%, wind 16.3%, and batteries 20.0% (4.6 GW discharging). Gas played almost no part that evening: batteries and coal took the peak.
- Battery charging (NEM): 4,291 MW average in the half-hour ending 12:30 (AEMO: 4,414 MW record), highest 5-minute 4,671 MW at 12:45. Highest half-hour discharge 4,599 MW ending 19:00, just under AEMO's discharge record of 4,616 MW set on 23 August 2026.
- Interconnectors: VNI (Victoria to NSW) reached 938 MW at 01:25, at its export limit, and sat within 1 MW of its limit in 95 intervals. Basslink ran Victoria to Tasmania at 436 MW (its import limit) at 09:40, and was at its limit in 122 intervals. QNI carried 718 MW from Queensland to NSW at 11:35, at its limit. Heywood carried up to 626 MW South Australia to Victoria at 23:45 (limit 666 MW). Murraylink was at its limit in 172 intervals, Directlink in 108.
- WEM: max output incl rooftop 3.47 GW; highest 5-minute renewable share 78.3%; operational demand 1,646 to 2,461 MW.

## Live

What a live version would need (not built).

NEM (no key needed):

| Folder | File | Size (zipped) | New file | Kept |
|---|---|---|---|---|
| https://nemweb.com.au/Reports/Current/Dispatch_SCADA/ | PUBLIC_DISPATCHSCADA_<yyyymmddhhmm>_<id>.zip (DISPATCH UNIT_SCADA) | about 4.3 KB | every 5 minutes, about 2 to 3 minutes before the stamped interval end (it carries the SCADA snapshot used for that dispatch run) | about 2 days (576 files) |
| https://nemweb.com.au/Reports/Current/DispatchIS_Reports/ | PUBLIC_DISPATCHIS_... (REGIONSUM, INTERCONNECTORRES, PRICE, CASE_SOLUTION, CONSTRAINT) | about 21.7 KB | every 5 minutes, within a few minutes of the interval end | about 2 days |
| https://nemweb.com.au/Reports/Current/ROOFTOP_PV/ACTUAL/ | PUBLIC_ROOFTOP_PV_ACTUAL_MEASUREMENT_... and ..._SATELLITE_... | about 0.5 KB each | every 30 minutes, about 3 minutes after the half-hour | 14 days (1,344 files) |

- CORS: none. A GET on a Current zip with `Origin: https://app.plotlay.io` returns 200 with no Access-Control-Allow-Origin header, `cache-control: no-cache, no-store, must-revalidate`, and an OPTIONS preflight returns 405. A browser page cannot read these files directly. Plotlay needs a server-side fetcher (a Cloudflare Worker or Supabase function) that reads the directory listing, fetches the newest zip once, unzips, parses AEMO's C/I/D CSV, and serves a small cached JSON to the app. Polling once per 5 minutes is about 26 KB per poll, under 8 MB a day.
- Folder names must match case in requests (the listing uses /Reports/CURRENT/; AEMO's EMMS technical specification of April 2026 says configured URLs must match the folder name case and HTTP is being retired in favour of HTTPS: https://tech-specs.docs.public.aemo.com.au/Content/TSP_EMMS_21Apr2026/Decommissioning_HTTP_support.htm).
- Rooftop lags: the newest rooftop value is the half-hour that ended about 3 minutes before publication, so a live view's rooftop is up to 33 minutes behind the 5-minute data.

WEM:

- There is no live metered SCADA. Facility SCADA is published once a day: JSON at https://data.wa.aemo.com.au/public/market-data/wemde/facilityScada/current/ (SCADA_<date>.json, about 2.1 MB; definition: "Daily; updated at 12:00 AWST for the prior Trading Day") and the monthly CSV (updated daily 08:30 AWST). Operational demand and the DPV estimate are also daily.
- The only 5-minute WA file is the dispatch solution, https://data.wa.aemo.com.au/public/market-data/wemde/dispatchSolution/dispatchData/current/ReferenceDispatchSolution_<yyyymmddhhmm>.json, about 23 MB each, every 5 minutes. It holds dispatch targets, not metered output. Usable only server-side, and must be labelled as dispatch targets.
- data.wa.aemo.com.au does send `Access-Control-Allow-Origin: *` and `Cache-Control: max-age=300,public`, so the daily files could be fetched from a browser, but a server cache is still kinder.

Terms: the AEMO Copyright Permissions notice allows use "for any purpose" with attribution, which covers an app that fetches, caches server-side and shows the data. I found no published rate limit for NEMWeb. Fetch each file once from one server, cache it, and never let each viewer's browser poll AEMO. Label live WA as "previous day" (metered) or "dispatch targets" (5-minute).

## Scripts

In ../scripts, run with `python3 -I <script> <build dir>` in this order: fetch_ga.py, extract_nem.py (args: raw/nem 20260919 data), build_units_nem.py, build_units_wem.py, build_series.py, build_network.py, build_numbers.py. Manual location fixes: locations_manual.py and the table at the top of build_units_wem.py. The raw downloads (about 400 MB, from the addresses above) are not in this repository. The scripts write units.csv as one file; this repository splits the OpenStreetMap-placed rows into units_osm_places.csv.
