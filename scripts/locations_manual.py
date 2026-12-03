# Manual location fixes for NEM units. Checked by hand against GA, OSM names and AEMO station names.
# GA: DUID -> exact GA Major Power Stations feature_name (used when the automatic name match fails or picks the wrong station).
GA = {
    'CALL_B_1': 'Callide B', 'CALL_B_2': 'Callide B',
    'EMERASF1': 'Emerald Solar Farm',
    'WRWF1': 'White Rock Wind Farm',
    'HALLWF1': 'Hallett 1 Brown Hill  Wind Farm', 'HALLWF2': 'Hallett 2 Hallet Hill  Wind Farm',
    'DUNDWF1': 'Dunndonnell Wind Farm', 'DUNDWF2': 'Dunndonnell Wind Farm', 'DUNDWF3': 'Dunndonnell Wind Farm',
    'SHPUMP': 'Kangaroo Valley (Shoalhaven Scheme)', 'SHGEN': 'Kangaroo Valley (Shoalhaven Scheme)',
    'MURRAY': 'Murray 1',                       # Snowy's Murray scheme sits in NSW but is registered in VIC1
    'UPPTUMUT': 'Tumut 1 (Upper Tumut)',
    'PORTWF': 'Cape Nelson South Wind Farm',    # Portland Wind Energy Project: Cape Bridgewater, Cape Nelson South, Cape Sir William Grant
    'BALDHWF1': 'Bald Hill Wind Farm',
    'OAKLAND1': 'Oakland Hills Wind Farm',
    'CAPTL_WF': 'Capital Hill Wind Farm',       # GA's name for Capital Wind Farm near Bungendore (-35.16, 149.52)
    'WTAHB1': 'Munmorah',                       # Waratah Super Battery is on the old Munmorah power station site
    'LVES1': 'Hazelwood',                       # Latrobe Valley BESS is at the Hazelwood terminal station
    'GLENSF1': None,                            # Glenrowan Solar Farm is not Glenrowan West: let OSM place it
    'CAPBES1': None,                            # Capital Battery (Oaks Estate) is not Capital Hill Wind Farm
    'MOORAWF1': 'Moorabool North Wind Farm',
    'LI_WY_CA': 'Liapootah',
    'TIB1': 'Torrens Island B',
    'BARKIPS1': 'Torrens Island A',             # Barker Inlet Power Station is beside Torrens Island, about 1 km away
    'SWANBBF1': 'Swanbank E',
    'HAUGHT11': 'Haughton River Solar Farm',
}
# OSM: DUID -> OSM power=plant name (exact, as tagged), when GA has no such station.
OSM = {
    'VBB1': 'Victoria Big Battery',
    'RIVNB2': 'Riverina Energy Storage System',     # Riverina ESS 2 sits beside ESS 1 at Darlington Point
    'BOWWPV1': 'Bolivar Wastewater Treatment Plant Solar Farm', 'BOWWBA1': 'Bolivar Wastewater Treatment Plant Solar Farm',
    'BUNGAMB1': None, 'MANNUMB1': None, 'WILLBES1': None,   # auto match picked a nearby solar farm: use the substation instead
}
# SUB: DUID -> GA Substations feature_name (CC BY 4.0). Used only where neither GA stations nor OSM name the plant:
# the substation it connects to (or the nearest named one), so the dot is approximate (typically within 0-30 km).
SUB = {
    'ORABESS1': ('Wellington', 'NSW'), 'SNB01': ('South Pine', 'QLD'), 'SNB02': ('South Pine', 'QLD'),
    'BRNDBES1': ('Brendale', 'QLD'), 'CLRKCWF1': ('Broadsound', 'QLD'), 'CLRKCWF2': ('Broadsound', 'QLD'),
    'CRWARP1': ('Red Cliffs', 'VIC'), 'WAMBOWF1': ('Halys', 'QLD'), 'WAMBOWF2': ('Halys', 'QLD'),
    'SHOAL1': ('Shoalhaven', 'NSW'), 'GREENB1': ('Greenbank', 'QLD'), 'BRDDBES1': ('Broadsound', 'QLD'),
    'ULPBESS1': ('Chinchilla', 'QLD'), 'BUSF1': ('Bundaberg', 'QLD'), 'TRGBESS1': ('Terang', 'VIC'),
    'GESF1': ('Jindera', 'NSW'), 'CHBESS1': ('Chinchilla', 'QLD'), 'MULWASF1': ('Mulwala', 'NSW'),
    'HVWWPV1': ('Happy Valley', 'SA'), 'HVWWBA1': ('Happy Valley', 'SA'), 'QBYNB1': ('Queanbeyan', 'ACT'),
    'BUNGAMB1': ('Bungama', 'SA'), 'MANNUMB1': ('Mannum', 'SA'), 'WILLBES1': ('Williamsdale', 'ACT'),
}
