"""Time zones by country, so the app can tell a city's local time without asking a service.

None of the three services Day Planner uses says which time zone a city is in, and the plan needs local
time: "morning" in Tokyo is not morning in London. So the app looks it up here: among the places listed for
the city's country, the one nearest the city gives its zone (`time_zone_for` in app.py).

Made from the IANA time zone database (public domain), tzdata 2026f: every zone in `zone.tab`, at the position
of its principal city. That alone is too few places for a country split between zones: Seattle is nearer Boise,
in Mountain time, than Los Angeles, and with only those places 24 of 129 major cities got the wrong offset. So
for AU, BR, CA, CD, CL, EC, ES, ID, MN, MX, NZ, PT, RU, UA and US the table also lists 218 major cities, each with
the zone it is in (the entries with a city's name in a comment). Before the last 89 of them were added, they were
used as a check: 78 came out right, and the 11 wrong ones all lie near a border between two zones. So a small
town near such a border can still get its neighbour's zone, an hour out.

Each place is (zone name, latitude, longitude, UTC offset on 15 January 2026, UTC offset on 15 July 2026),
the offsets in minutes. They are only a fallback, for a server whose Python has no time zone database
(`zoneinfo` needs one); with the database, `zoneinfo` gives the exact offset for any date.
"""

#: country code (as OpenStreetMap gives it, in capitals) -> its places, each with its zone.
ZONES: dict[str, tuple[tuple[str, float, float, int, int], ...]] = {
    'AD': (('Europe/Andorra', 42.5, 1.5167, 60, 120),),
    'AE': (('Asia/Dubai', 25.3, 55.3, 240, 240),),
    'AF': (('Asia/Kabul', 34.5167, 69.2, 270, 270),),
    'AG': (('America/Antigua', 17.05, -61.8, -240, -240),),
    'AI': (('America/Anguilla', 18.2, -63.0667, -240, -240),),
    'AL': (('Europe/Tirane', 41.3333, 19.8333, 60, 120),),
    'AM': (('Asia/Yerevan', 40.1833, 44.5, 240, 240),),
    'AO': (('Africa/Luanda', -8.8, 13.2333, 60, 60),),
    'AQ': (
        ('Antarctica/McMurdo', -77.8333, 166.6, 780, 720),
        ('Antarctica/Casey', -66.2833, 110.5167, 480, 480),
        ('Antarctica/Davis', -68.5833, 77.9667, 420, 420),
        ('Antarctica/DumontDUrville', -66.6667, 140.0167, 600, 600),
        ('Antarctica/Mawson', -67.6, 62.8833, 300, 300),
        ('Antarctica/Palmer', -64.8, -64.1, -180, -180),
        ('Antarctica/Rothera', -67.5667, -68.1333, -180, -180),
        ('Antarctica/Syowa', -69.0061, 39.59, 180, 180),
        ('Antarctica/Troll', -72.0114, 2.535, 0, 120),
        ('Antarctica/Vostok', -78.4, 106.9, 300, 300),
    ),
    'AR': (
        ('America/Argentina/Buenos_Aires', -34.6, -58.45, -180, -180),
        ('America/Argentina/Cordoba', -31.4, -64.1833, -180, -180),
        ('America/Argentina/Salta', -24.7833, -65.4167, -180, -180),
        ('America/Argentina/Jujuy', -24.1833, -65.3, -180, -180),
        ('America/Argentina/Tucuman', -26.8167, -65.2167, -180, -180),
        ('America/Argentina/Catamarca', -28.4667, -65.7833, -180, -180),
        ('America/Argentina/La_Rioja', -29.4333, -66.85, -180, -180),
        ('America/Argentina/San_Juan', -31.5333, -68.5167, -180, -180),
        ('America/Argentina/Mendoza', -32.8833, -68.8167, -180, -180),
        ('America/Argentina/San_Luis', -33.3167, -66.35, -180, -180),
        ('America/Argentina/Rio_Gallegos', -51.6333, -69.2167, -180, -180),
        ('America/Argentina/Ushuaia', -54.8, -68.3, -180, -180),
    ),
    'AS': (('Pacific/Pago_Pago', -14.2667, -170.7, -660, -660),),
    'AT': (('Europe/Vienna', 48.2167, 16.3333, 60, 120),),
    'AU': (
        ('Australia/Lord_Howe', -31.55, 159.0833, 660, 630),
        ('Antarctica/Macquarie', -54.5, 158.95, 660, 600),
        ('Australia/Hobart', -42.8833, 147.3167, 660, 600),
        ('Australia/Melbourne', -37.8167, 144.9667, 660, 600),
        ('Australia/Sydney', -33.8667, 151.2167, 660, 600),
        ('Australia/Broken_Hill', -31.95, 141.45, 630, 570),
        ('Australia/Brisbane', -27.4667, 153.0333, 600, 600),
        ('Australia/Lindeman', -20.2667, 149.0, 600, 600),
        ('Australia/Adelaide', -34.9167, 138.5833, 630, 570),
        ('Australia/Darwin', -12.4667, 130.8333, 570, 570),
        ('Australia/Perth', -31.95, 115.85, 480, 480),
        ('Australia/Eucla', -31.7167, 128.8667, 525, 525),
        ('Australia/Sydney', -33.8688, 151.2093, 660, 600),  # Sydney
        ('Australia/Sydney', -35.2809, 149.13, 660, 600),  # Canberra
        ('Australia/Melbourne', -37.8136, 144.9631, 660, 600),  # Melbourne
        ('Australia/Brisbane', -27.4698, 153.0251, 600, 600),  # Brisbane
        ('Australia/Brisbane', -28.0167, 153.4, 600, 600),  # Gold Coast
        ('Australia/Brisbane', -16.9186, 145.7781, 600, 600),  # Cairns
        ('Australia/Adelaide', -34.9285, 138.6007, 630, 570),  # Adelaide
        ('Australia/Perth', -31.9505, 115.8605, 480, 480),  # Perth
        ('Australia/Darwin', -12.4634, 130.8456, 570, 570),  # Darwin
        ('Australia/Darwin', -23.698, 133.8807, 570, 570),  # Alice Springs
        ('Australia/Hobart', -42.8821, 147.3272, 660, 600),  # Hobart
        ('Australia/Sydney', -32.9283, 151.7817, 660, 600),  # Newcastle
        ('Australia/Sydney', -34.4278, 150.8931, 660, 600),  # Wollongong
        ('Australia/Melbourne', -38.1499, 144.3617, 660, 600),  # Geelong
        ('Australia/Brisbane', -27.5598, 151.9507, 600, 600),  # Toowoomba
        ('Australia/Hobart', -41.4332, 147.1441, 660, 600),  # Launceston
        ('Australia/Perth', -30.749, 121.466, 480, 480),  # Kalgoorlie
        ('Australia/Darwin', -14.4652, 132.2635, 570, 570),  # Katherine
        ('Australia/Adelaide', -37.8318, 140.7792, 630, 570),  # Mount Gambier
        ('Australia/Sydney', -36.0737, 146.9135, 660, 600),  # Albury
        ('Australia/Melbourne', -34.2068, 142.1367, 660, 600),  # Mildura
    ),
    'AW': (('America/Aruba', 12.5, -69.9667, -240, -240),),
    'AX': (('Europe/Mariehamn', 60.1, 19.95, 120, 180),),
    'AZ': (('Asia/Baku', 40.3833, 49.85, 240, 240),),
    'BA': (('Europe/Sarajevo', 43.8667, 18.4167, 60, 120),),
    'BB': (('America/Barbados', 13.1, -59.6167, -240, -240),),
    'BD': (('Asia/Dhaka', 23.7167, 90.4167, 360, 360),),
    'BE': (('Europe/Brussels', 50.8333, 4.3333, 60, 120),),
    'BF': (('Africa/Ouagadougou', 12.3667, -1.5167, 0, 0),),
    'BG': (('Europe/Sofia', 42.6833, 23.3167, 120, 180),),
    'BH': (('Asia/Bahrain', 26.3833, 50.5833, 180, 180),),
    'BI': (('Africa/Bujumbura', -3.3833, 29.3667, 120, 120),),
    'BJ': (('Africa/Porto-Novo', 6.4833, 2.6167, 60, 60),),
    'BL': (('America/St_Barthelemy', 17.8833, -62.85, -240, -240),),
    'BM': (('Atlantic/Bermuda', 32.2833, -64.7667, -240, -180),),
    'BN': (('Asia/Brunei', 4.9333, 114.9167, 480, 480),),
    'BO': (('America/La_Paz', -16.5, -68.15, -240, -240),),
    'BQ': (('America/Kralendijk', 12.1508, -68.2767, -240, -240),),
    'BR': (
        ('America/Noronha', -3.85, -32.4167, -120, -120),
        ('America/Belem', -1.45, -48.4833, -180, -180),
        ('America/Fortaleza', -3.7167, -38.5, -180, -180),
        ('America/Recife', -8.05, -34.9, -180, -180),
        ('America/Araguaina', -7.2, -48.2, -180, -180),
        ('America/Maceio', -9.6667, -35.7167, -180, -180),
        ('America/Bahia', -12.9833, -38.5167, -180, -180),
        ('America/Sao_Paulo', -23.5333, -46.6167, -180, -180),
        ('America/Campo_Grande', -20.45, -54.6167, -240, -240),
        ('America/Cuiaba', -15.5833, -56.0833, -240, -240),
        ('America/Santarem', -2.4333, -54.8667, -180, -180),
        ('America/Porto_Velho', -8.7667, -63.9, -240, -240),
        ('America/Boa_Vista', 2.8167, -60.6667, -240, -240),
        ('America/Manaus', -3.1333, -60.0167, -240, -240),
        ('America/Eirunepe', -6.6667, -69.8667, -300, -300),
        ('America/Rio_Branco', -9.9667, -67.8, -300, -300),
        ('America/Sao_Paulo', -23.5505, -46.6333, -180, -180),  # Sao Paulo
        ('America/Sao_Paulo', -22.9068, -43.1729, -180, -180),  # Rio de Janeiro
        ('America/Sao_Paulo', -15.7975, -47.8919, -180, -180),  # Brasilia
        ('America/Bahia', -12.9777, -38.5016, -180, -180),  # Salvador
        ('America/Recife', -8.0476, -34.877, -180, -180),  # Recife
        ('America/Manaus', -3.119, -60.0217, -240, -240),  # Manaus
        ('America/Belem', -1.4558, -48.4902, -180, -180),  # Belem
        ('America/Sao_Paulo', -30.0346, -51.2177, -180, -180),  # Porto Alegre
        ('America/Cuiaba', -15.6014, -56.0979, -240, -240),  # Cuiaba
        ('America/Rio_Branco', -9.9754, -67.8249, -300, -300),  # Rio Branco
        ('America/Sao_Paulo', -25.4284, -49.2733, -180, -180),  # Curitiba
        ('America/Sao_Paulo', -19.9167, -43.9345, -180, -180),  # Belo Horizonte
        ('America/Campo_Grande', -20.4697, -54.6201, -240, -240),  # Campo Grande
        ('America/Porto_Velho', -8.7612, -63.9004, -240, -240),  # Porto Velho
        ('America/Fortaleza', -5.7945, -35.211, -180, -180),  # Natal
    ),
    'BS': (('America/Nassau', 25.0833, -77.35, -300, -240),),
    'BT': (('Asia/Thimphu', 27.4667, 89.65, 360, 360),),
    'BW': (('Africa/Gaborone', -24.65, 25.9167, 120, 120),),
    'BY': (('Europe/Minsk', 53.9, 27.5667, 180, 180),),
    'BZ': (('America/Belize', 17.5, -88.2, -360, -360),),
    'CA': (
        ('America/St_Johns', 47.5667, -52.7167, -210, -150),
        ('America/Halifax', 44.65, -63.6, -240, -180),
        ('America/Glace_Bay', 46.2, -59.95, -240, -180),
        ('America/Moncton', 46.1, -64.7833, -240, -180),
        ('America/Goose_Bay', 53.3333, -60.4167, -240, -180),
        ('America/Blanc-Sablon', 51.4167, -57.1167, -240, -240),
        ('America/Toronto', 43.65, -79.3833, -300, -240),
        ('America/Iqaluit', 63.7333, -68.4667, -300, -240),
        ('America/Atikokan', 48.7586, -91.6217, -300, -300),
        ('America/Winnipeg', 49.8833, -97.15, -360, -300),
        ('America/Resolute', 74.6956, -94.8292, -360, -300),
        ('America/Rankin_Inlet', 62.8167, -92.0831, -360, -300),
        ('America/Regina', 50.4, -104.65, -360, -360),
        ('America/Swift_Current', 50.2833, -107.8333, -360, -360),
        ('America/Edmonton', 53.55, -113.4667, -420, -360),
        ('America/Cambridge_Bay', 69.1139, -105.0528, -420, -360),
        ('America/Inuvik', 68.3497, -133.7167, -420, -360),
        ('America/Vancouver', 49.2667, -123.1167, -480, -420),
        ('America/Creston', 49.1, -116.5167, -420, -420),
        ('America/Dawson_Creek', 55.7667, -120.2333, -420, -420),
        ('America/Fort_Nelson', 58.8, -122.7, -420, -420),
        ('America/Whitehorse', 60.7167, -135.05, -420, -420),
        ('America/Dawson', 64.0667, -139.4167, -420, -420),
        ('America/Vancouver', 49.2827, -123.1207, -480, -420),  # Vancouver
        ('America/Vancouver', 49.888, -119.496, -480, -420),  # Kelowna
        ('America/Edmonton', 51.0447, -114.0719, -420, -360),  # Calgary
        ('America/Edmonton', 53.5461, -113.4938, -420, -360),  # Edmonton
        ('America/Regina', 52.1332, -106.67, -360, -360),  # Saskatoon
        ('America/Regina', 50.4452, -104.6189, -360, -360),  # Regina
        ('America/Winnipeg', 49.8951, -97.1384, -360, -300),  # Winnipeg
        ('America/Toronto', 48.3809, -89.2477, -300, -240),  # Thunder Bay
        ('America/Toronto', 43.6532, -79.3832, -300, -240),  # Toronto
        ('America/Toronto', 45.4215, -75.6972, -300, -240),  # Ottawa
        ('America/Toronto', 45.5017, -73.5673, -300, -240),  # Montreal
        ('America/Toronto', 46.8139, -71.208, -300, -240),  # Quebec City
        ('America/Halifax', 44.6488, -63.5752, -240, -180),  # Halifax
        ('America/St_Johns', 47.5615, -52.7126, -210, -150),  # St. John's
        ('America/Whitehorse', 60.7212, -135.0568, -420, -420),  # Whitehorse
        ('America/Vancouver', 50.6745, -120.3273, -480, -420),  # Kamloops
        ('America/Vancouver', 53.9171, -122.7497, -480, -420),  # Prince George
        ('America/Edmonton', 49.6956, -112.8451, -420, -360),  # Lethbridge
        ('America/Edmonton', 52.269, -113.8116, -420, -360),  # Red Deer
        ('America/Winnipeg', 49.8485, -99.9501, -360, -300),  # Brandon
        ('America/Winnipeg', 49.767, -94.4894, -360, -300),  # Kenora
        ('America/Toronto', 46.4917, -80.993, -300, -240),  # Sudbury
        ('America/Toronto', 42.3149, -83.0364, -300, -240),  # Windsor
        ('America/Toronto', 45.4042, -71.8929, -300, -240),  # Sherbrooke
        ('America/Moncton', 45.9636, -66.6431, -240, -180),  # Fredericton
        ('America/Halifax', 46.2382, -63.1311, -240, -180),  # Charlottetown
    ),
    'CC': (('Indian/Cocos', -12.1667, 96.9167, 390, 390),),
    'CD': (
        ('Africa/Kinshasa', -4.3, 15.3, 60, 60),
        ('Africa/Lubumbashi', -11.6667, 27.4667, 120, 120),
        ('Africa/Kinshasa', -4.4419, 15.2663, 60, 60),  # Kinshasa
        ('Africa/Lubumbashi', -11.6876, 27.5026, 120, 120),  # Lubumbashi
    ),
    'CF': (('Africa/Bangui', 4.3667, 18.5833, 60, 60),),
    'CG': (('Africa/Brazzaville', -4.2667, 15.2833, 60, 60),),
    'CH': (('Europe/Zurich', 47.3833, 8.5333, 60, 120),),
    'CI': (('Africa/Abidjan', 5.3167, -4.0333, 0, 0),),
    'CK': (('Pacific/Rarotonga', -21.2333, -159.7667, -600, -600),),
    'CL': (
        ('America/Santiago', -33.45, -70.6667, -180, -240),
        ('America/Coyhaique', -45.5667, -72.0667, -180, -180),
        ('America/Punta_Arenas', -53.15, -70.9167, -180, -180),
        ('Pacific/Easter', -27.15, -109.4333, -300, -360),
        ('America/Santiago', -33.4489, -70.6693, -180, -240),  # Santiago
        ('America/Punta_Arenas', -53.1638, -70.9171, -180, -180),  # Punta Arenas
    ),
    'CM': (('Africa/Douala', 4.05, 9.7, 60, 60),),
    'CN': (
        ('Asia/Shanghai', 31.2333, 121.4667, 480, 480),
        ('Asia/Urumqi', 43.8, 87.5833, 360, 360),
    ),
    'CO': (('America/Bogota', 4.6, -74.0833, -300, -300),),
    'CR': (('America/Costa_Rica', 9.9333, -84.0833, -360, -360),),
    'CU': (('America/Havana', 23.1333, -82.3667, -300, -240),),
    'CV': (('Atlantic/Cape_Verde', 14.9167, -23.5167, -60, -60),),
    'CW': (('America/Curacao', 12.1833, -69.0, -240, -240),),
    'CX': (('Indian/Christmas', -10.4167, 105.7167, 420, 420),),
    'CY': (
        ('Asia/Nicosia', 35.1667, 33.3667, 120, 180),
        ('Asia/Famagusta', 35.1167, 33.95, 120, 180),
    ),
    'CZ': (('Europe/Prague', 50.0833, 14.4333, 60, 120),),
    'DE': (
        ('Europe/Berlin', 52.5, 13.3667, 60, 120),
        ('Europe/Busingen', 47.7, 8.6833, 60, 120),
    ),
    'DJ': (('Africa/Djibouti', 11.6, 43.15, 180, 180),),
    'DK': (('Europe/Copenhagen', 55.6667, 12.5833, 60, 120),),
    'DM': (('America/Dominica', 15.3, -61.4, -240, -240),),
    'DO': (('America/Santo_Domingo', 18.4667, -69.9, -240, -240),),
    'DZ': (('Africa/Algiers', 36.7833, 3.05, 60, 60),),
    'EC': (
        ('America/Guayaquil', -2.1667, -79.8333, -300, -300),
        ('Pacific/Galapagos', -0.9, -89.6, -360, -360),
        ('America/Guayaquil', -0.1807, -78.4678, -300, -300),  # Quito
    ),
    'EE': (('Europe/Tallinn', 59.4167, 24.75, 120, 180),),
    'EG': (('Africa/Cairo', 30.05, 31.25, 120, 180),),
    'EH': (('Africa/El_Aaiun', 27.15, -13.2, 60, 60),),
    'ER': (('Africa/Asmara', 15.3333, 38.8833, 180, 180),),
    'ES': (
        ('Europe/Madrid', 40.4, -3.6833, 60, 120),
        ('Africa/Ceuta', 35.8833, -5.3167, 60, 120),
        ('Atlantic/Canary', 28.1, -15.4, 0, 60),
        ('Atlantic/Canary', 28.1235, -15.4363, 0, 60),  # Las Palmas
        ('Europe/Madrid', 40.4168, -3.7038, 60, 120),  # Madrid
    ),
    'ET': (('Africa/Addis_Ababa', 9.0333, 38.7, 180, 180),),
    'FI': (('Europe/Helsinki', 60.1667, 24.9667, 120, 180),),
    'FJ': (('Pacific/Fiji', -18.1333, 178.4167, 720, 720),),
    'FK': (('Atlantic/Stanley', -51.7, -57.85, -180, -180),),
    'FM': (
        ('Pacific/Chuuk', 7.4167, 151.7833, 600, 600),
        ('Pacific/Pohnpei', 6.9667, 158.2167, 660, 660),
        ('Pacific/Kosrae', 5.3167, 162.9833, 660, 660),
    ),
    'FO': (('Atlantic/Faroe', 62.0167, -6.7667, 0, 60),),
    'FR': (('Europe/Paris', 48.8667, 2.3333, 60, 120),),
    'GA': (('Africa/Libreville', 0.3833, 9.45, 60, 60),),
    'GB': (('Europe/London', 51.5083, -0.1253, 0, 60),),
    'GD': (('America/Grenada', 12.05, -61.75, -240, -240),),
    'GE': (('Asia/Tbilisi', 41.7167, 44.8167, 240, 240),),
    'GF': (('America/Cayenne', 4.9333, -52.3333, -180, -180),),
    'GG': (('Europe/Guernsey', 49.4547, -2.5361, 0, 60),),
    'GH': (('Africa/Accra', 5.55, -0.2167, 0, 0),),
    'GI': (('Europe/Gibraltar', 36.1333, -5.35, 60, 120),),
    'GL': (
        ('America/Nuuk', 64.1833, -51.7333, -120, -60),
        ('America/Danmarkshavn', 76.7667, -18.6667, 0, 0),
        ('America/Scoresbysund', 70.4833, -21.9667, -120, -60),
        ('America/Thule', 76.5667, -68.7833, -240, -180),
    ),
    'GM': (('Africa/Banjul', 13.4667, -16.65, 0, 0),),
    'GN': (('Africa/Conakry', 9.5167, -13.7167, 0, 0),),
    'GP': (('America/Guadeloupe', 16.2333, -61.5333, -240, -240),),
    'GQ': (('Africa/Malabo', 3.75, 8.7833, 60, 60),),
    'GR': (('Europe/Athens', 37.9667, 23.7167, 120, 180),),
    'GS': (('Atlantic/South_Georgia', -54.2667, -36.5333, -120, -120),),
    'GT': (('America/Guatemala', 14.6333, -90.5167, -360, -360),),
    'GU': (('Pacific/Guam', 13.4667, 144.75, 600, 600),),
    'GW': (('Africa/Bissau', 11.85, -15.5833, 0, 0),),
    'GY': (('America/Guyana', 6.8, -58.1667, -240, -240),),
    'HK': (('Asia/Hong_Kong', 22.2833, 114.15, 480, 480),),
    'HN': (('America/Tegucigalpa', 14.1, -87.2167, -360, -360),),
    'HR': (('Europe/Zagreb', 45.8, 15.9667, 60, 120),),
    'HT': (('America/Port-au-Prince', 18.5333, -72.3333, -300, -240),),
    'HU': (('Europe/Budapest', 47.5, 19.0833, 60, 120),),
    'ID': (
        ('Asia/Jakarta', -6.1667, 106.8, 420, 420),
        ('Asia/Pontianak', -0.0333, 109.3333, 420, 420),
        ('Asia/Makassar', -5.1167, 119.4, 480, 480),
        ('Asia/Jayapura', -2.5333, 140.7, 540, 540),
        ('Asia/Jakarta', -6.2088, 106.8456, 420, 420),  # Jakarta
        ('Asia/Jakarta', -7.2575, 112.7521, 420, 420),  # Surabaya
        ('Asia/Jakarta', 3.5952, 98.6722, 420, 420),  # Medan
        ('Asia/Makassar', -8.6705, 115.2126, 480, 480),  # Denpasar
        ('Asia/Makassar', -5.1477, 119.4327, 480, 480),  # Makassar
        ('Asia/Jayapura', -2.5916, 140.669, 540, 540),  # Jayapura
        ('Asia/Jakarta', -6.9175, 107.6191, 420, 420),  # Bandung
        ('Asia/Makassar', -1.2379, 116.8529, 480, 480),  # Balikpapan
        ('Asia/Makassar', 1.4748, 124.8421, 480, 480),  # Manado
        ('Asia/Jayapura', -3.6954, 128.1814, 540, 540),  # Ambon
    ),
    'IE': (('Europe/Dublin', 53.3333, -6.25, 0, 60),),
    'IL': (('Asia/Jerusalem', 31.7806, 35.2239, 120, 180),),
    'IM': (('Europe/Isle_of_Man', 54.15, -4.4667, 0, 60),),
    'IN': (('Asia/Kolkata', 22.5333, 88.3667, 330, 330),),
    'IO': (('Indian/Chagos', -7.3333, 72.4167, 360, 360),),
    'IQ': (('Asia/Baghdad', 33.35, 44.4167, 180, 180),),
    'IR': (('Asia/Tehran', 35.6667, 51.4333, 210, 210),),
    'IS': (('Atlantic/Reykjavik', 64.15, -21.85, 0, 0),),
    'IT': (('Europe/Rome', 41.9, 12.4833, 60, 120),),
    'JE': (('Europe/Jersey', 49.1836, -2.1067, 0, 60),),
    'JM': (('America/Jamaica', 17.9681, -76.7933, -300, -300),),
    'JO': (('Asia/Amman', 31.95, 35.9333, 180, 180),),
    'JP': (('Asia/Tokyo', 35.6544, 139.7447, 540, 540),),
    'KE': (('Africa/Nairobi', -1.2833, 36.8167, 180, 180),),
    'KG': (('Asia/Bishkek', 42.9, 74.6, 360, 360),),
    'KH': (('Asia/Phnom_Penh', 11.55, 104.9167, 420, 420),),
    'KI': (
        ('Pacific/Tarawa', 1.4167, 173.0, 720, 720),
        ('Pacific/Kanton', -2.7833, -171.7167, 780, 780),
        ('Pacific/Kiritimati', 1.8667, -157.3333, 840, 840),
    ),
    'KM': (('Indian/Comoro', -11.6833, 43.2667, 180, 180),),
    'KN': (('America/St_Kitts', 17.3, -62.7167, -240, -240),),
    'KP': (('Asia/Pyongyang', 39.0167, 125.75, 540, 540),),
    'KR': (('Asia/Seoul', 37.55, 126.9667, 540, 540),),
    'KW': (('Asia/Kuwait', 29.3333, 47.9833, 180, 180),),
    'KY': (('America/Cayman', 19.3, -81.3833, -300, -300),),
    'KZ': (
        ('Asia/Almaty', 43.25, 76.95, 300, 300),
        ('Asia/Qyzylorda', 44.8, 65.4667, 300, 300),
        ('Asia/Qostanay', 53.2, 63.6167, 300, 300),
        ('Asia/Aqtobe', 50.2833, 57.1667, 300, 300),
        ('Asia/Aqtau', 44.5167, 50.2667, 300, 300),
        ('Asia/Atyrau', 47.1167, 51.9333, 300, 300),
        ('Asia/Oral', 51.2167, 51.35, 300, 300),
    ),
    'LA': (('Asia/Vientiane', 17.9667, 102.6, 420, 420),),
    'LB': (('Asia/Beirut', 33.8833, 35.5, 120, 180),),
    'LC': (('America/St_Lucia', 14.0167, -61.0, -240, -240),),
    'LI': (('Europe/Vaduz', 47.15, 9.5167, 60, 120),),
    'LK': (('Asia/Colombo', 6.9333, 79.85, 330, 330),),
    'LR': (('Africa/Monrovia', 6.3, -10.7833, 0, 0),),
    'LS': (('Africa/Maseru', -29.4667, 27.5, 120, 120),),
    'LT': (('Europe/Vilnius', 54.6833, 25.3167, 120, 180),),
    'LU': (('Europe/Luxembourg', 49.6, 6.15, 60, 120),),
    'LV': (('Europe/Riga', 56.95, 24.1, 120, 180),),
    'LY': (('Africa/Tripoli', 32.9, 13.1833, 120, 120),),
    'MA': (('Africa/Casablanca', 33.65, -7.5833, 60, 60),),
    'MC': (('Europe/Monaco', 43.7, 7.3833, 60, 120),),
    'MD': (('Europe/Chisinau', 47.0, 28.8333, 120, 180),),
    'ME': (('Europe/Podgorica', 42.4333, 19.2667, 60, 120),),
    'MF': (('America/Marigot', 18.0667, -63.0833, -240, -240),),
    'MG': (('Indian/Antananarivo', -18.9167, 47.5167, 180, 180),),
    'MH': (
        ('Pacific/Majuro', 7.15, 171.2, 720, 720),
        ('Pacific/Kwajalein', 9.0833, 167.3333, 720, 720),
    ),
    'MK': (('Europe/Skopje', 41.9833, 21.4333, 60, 120),),
    'ML': (('Africa/Bamako', 12.65, -8.0, 0, 0),),
    'MM': (('Asia/Yangon', 16.7833, 96.1667, 390, 390),),
    'MN': (
        ('Asia/Ulaanbaatar', 47.9167, 106.8833, 480, 480),
        ('Asia/Hovd', 48.0167, 91.65, 420, 420),
        ('Asia/Ulaanbaatar', 47.8864, 106.9057, 480, 480),  # Ulaanbaatar
        ('Asia/Hovd', 48.0056, 91.6419, 420, 420),  # Khovd
    ),
    'MO': (('Asia/Macau', 22.1972, 113.5417, 480, 480),),
    'MP': (('Pacific/Saipan', 15.2, 145.75, 600, 600),),
    'MQ': (('America/Martinique', 14.6, -61.0833, -240, -240),),
    'MR': (('Africa/Nouakchott', 18.1, -15.95, 0, 0),),
    'MS': (('America/Montserrat', 16.7167, -62.2167, -240, -240),),
    'MT': (('Europe/Malta', 35.9, 14.5167, 60, 120),),
    'MU': (('Indian/Mauritius', -20.1667, 57.5, 240, 240),),
    'MV': (('Indian/Maldives', 4.1667, 73.5, 300, 300),),
    'MW': (('Africa/Blantyre', -15.7833, 35.0, 120, 120),),
    'MX': (
        ('America/Mexico_City', 19.4, -99.15, -360, -360),
        ('America/Cancun', 21.0833, -86.7667, -300, -300),
        ('America/Merida', 20.9667, -89.6167, -360, -360),
        ('America/Monterrey', 25.6667, -100.3167, -360, -360),
        ('America/Matamoros', 25.8333, -97.5, -360, -300),
        ('America/Chihuahua', 28.6333, -106.0833, -360, -360),
        ('America/Ciudad_Juarez', 31.7333, -106.4833, -420, -360),
        ('America/Ojinaga', 29.5667, -104.4167, -360, -300),
        ('America/Mazatlan', 23.2167, -106.4167, -420, -420),
        ('America/Bahia_Banderas', 20.8, -105.25, -360, -360),
        ('America/Hermosillo', 29.0667, -110.9667, -420, -420),
        ('America/Tijuana', 32.5333, -117.0167, -480, -420),
        ('America/Mexico_City', 19.4326, -99.1332, -360, -360),  # Mexico City
        ('America/Mexico_City', 20.6597, -103.3496, -360, -360),  # Guadalajara
        ('America/Monterrey', 25.6866, -100.3161, -360, -360),  # Monterrey
        ('America/Tijuana', 32.5149, -117.0382, -480, -420),  # Tijuana
        ('America/Cancun', 21.1619, -86.8515, -300, -300),  # Cancun
        ('America/Hermosillo', 29.0729, -110.9559, -420, -420),  # Hermosillo
        ('America/Chihuahua', 28.6353, -106.0889, -360, -360),  # Chihuahua
        ('America/Mazatlan', 23.2494, -106.4111, -420, -420),  # Mazatlan
        ('America/Merida', 20.9674, -89.5926, -360, -360),  # Merida
        ('America/Mexico_City', 19.0414, -98.2063, -360, -360),  # Puebla
        ('America/Mexico_City', 21.125, -101.686, -360, -360),  # Leon
        ('America/Mexico_City', 20.5888, -100.3899, -360, -360),  # Queretaro
        ('America/Mexico_City', 17.0732, -96.7266, -360, -360),  # Oaxaca
        ('America/Mazatlan', 24.8091, -107.394, -420, -420),  # Culiacan
        ('America/Mazatlan', 24.1426, -110.3128, -420, -420),  # La Paz
        ('America/Tijuana', 32.6245, -115.4523, -480, -420),  # Mexicali
        ('America/Cancun', 20.6296, -87.0739, -300, -300),  # Playa del Carmen
        ('America/Monterrey', 25.4232, -101.0053, -360, -360),  # Saltillo
    ),
    'MY': (
        ('Asia/Kuala_Lumpur', 3.1667, 101.7, 480, 480),
        ('Asia/Kuching', 1.55, 110.3333, 480, 480),
    ),
    'MZ': (('Africa/Maputo', -25.9667, 32.5833, 120, 120),),
    'NA': (('Africa/Windhoek', -22.5667, 17.1, 120, 120),),
    'NC': (('Pacific/Noumea', -22.2667, 166.45, 660, 660),),
    'NE': (('Africa/Niamey', 13.5167, 2.1167, 60, 60),),
    'NF': (('Pacific/Norfolk', -29.05, 167.9667, 720, 660),),
    'NG': (('Africa/Lagos', 6.45, 3.4, 60, 60),),
    'NI': (('America/Managua', 12.15, -86.2833, -360, -360),),
    'NL': (('Europe/Amsterdam', 52.3667, 4.9, 60, 120),),
    'NO': (('Europe/Oslo', 59.9167, 10.75, 60, 120),),
    'NP': (('Asia/Kathmandu', 27.7167, 85.3167, 345, 345),),
    'NR': (('Pacific/Nauru', -0.5167, 166.9167, 720, 720),),
    'NU': (('Pacific/Niue', -19.0167, -169.9167, -660, -660),),
    'NZ': (
        ('Pacific/Auckland', -36.8667, 174.7667, 780, 720),
        ('Pacific/Chatham', -43.95, -176.55, 825, 765),
        ('Pacific/Auckland', -36.8485, 174.7633, 780, 720),  # Auckland
    ),
    'OM': (('Asia/Muscat', 23.6, 58.5833, 240, 240),),
    'PA': (('America/Panama', 8.9667, -79.5333, -300, -300),),
    'PE': (('America/Lima', -12.05, -77.05, -300, -300),),
    'PF': (
        ('Pacific/Tahiti', -17.5333, -149.5667, -600, -600),
        ('Pacific/Marquesas', -9.0, -139.5, -570, -570),
        ('Pacific/Gambier', -23.1333, -134.95, -540, -540),
    ),
    'PG': (
        ('Pacific/Port_Moresby', -9.5, 147.1667, 600, 600),
        ('Pacific/Bougainville', -6.2167, 155.5667, 660, 660),
    ),
    'PH': (('Asia/Manila', 14.5867, 120.9678, 480, 480),),
    'PK': (('Asia/Karachi', 24.8667, 67.05, 300, 300),),
    'PL': (('Europe/Warsaw', 52.25, 21.0, 60, 120),),
    'PM': (('America/Miquelon', 47.05, -56.3333, -180, -120),),
    'PN': (('Pacific/Pitcairn', -25.0667, -130.0833, -480, -480),),
    'PR': (('America/Puerto_Rico', 18.4683, -66.1061, -240, -240),),
    'PS': (
        ('Asia/Gaza', 31.5, 34.4667, 120, 180),
        ('Asia/Hebron', 31.5333, 35.095, 120, 180),
    ),
    'PT': (
        ('Europe/Lisbon', 38.7167, -9.1333, 0, 60),
        ('Atlantic/Madeira', 32.6333, -16.9, 0, 60),
        ('Atlantic/Azores', 37.7333, -25.6667, -60, 0),
        ('Atlantic/Madeira', 32.6669, -16.9241, 0, 60),  # Funchal
        ('Atlantic/Azores', 37.7412, -25.6756, -60, 0),  # Ponta Delgada
    ),
    'PW': (('Pacific/Palau', 7.3333, 134.4833, 540, 540),),
    'PY': (('America/Asuncion', -25.2667, -57.6667, -180, -180),),
    'QA': (('Asia/Qatar', 25.2833, 51.5333, 180, 180),),
    'RE': (('Indian/Reunion', -20.8667, 55.4667, 240, 240),),
    'RO': (('Europe/Bucharest', 44.4333, 26.1, 120, 180),),
    'RS': (('Europe/Belgrade', 44.8333, 20.5, 60, 120),),
    'RU': (
        ('Europe/Kaliningrad', 54.7167, 20.5, 120, 120),
        ('Europe/Moscow', 55.7558, 37.6178, 180, 180),
        ('Europe/Kirov', 58.6, 49.65, 180, 180),
        ('Europe/Volgograd', 48.7333, 44.4167, 180, 180),
        ('Europe/Astrakhan', 46.35, 48.05, 240, 240),
        ('Europe/Saratov', 51.5667, 46.0333, 240, 240),
        ('Europe/Ulyanovsk', 54.3333, 48.4, 240, 240),
        ('Europe/Samara', 53.2, 50.15, 240, 240),
        ('Asia/Yekaterinburg', 56.85, 60.6, 300, 300),
        ('Asia/Omsk', 55.0, 73.4, 360, 360),
        ('Asia/Novosibirsk', 55.0333, 82.9167, 420, 420),
        ('Asia/Barnaul', 53.3667, 83.75, 420, 420),
        ('Asia/Tomsk', 56.5, 84.9667, 420, 420),
        ('Asia/Novokuznetsk', 53.75, 87.1167, 420, 420),
        ('Asia/Krasnoyarsk', 56.0167, 92.8333, 420, 420),
        ('Asia/Irkutsk', 52.2667, 104.3333, 480, 480),
        ('Asia/Chita', 52.05, 113.4667, 540, 540),
        ('Asia/Yakutsk', 62.0, 129.6667, 540, 540),
        ('Asia/Khandyga', 62.6564, 135.5539, 540, 540),
        ('Asia/Vladivostok', 43.1667, 131.9333, 600, 600),
        ('Asia/Ust-Nera', 64.5603, 143.2267, 600, 600),
        ('Asia/Magadan', 59.5667, 150.8, 660, 660),
        ('Asia/Sakhalin', 46.9667, 142.7, 660, 660),
        ('Asia/Srednekolymsk', 67.4667, 153.7167, 660, 660),
        ('Asia/Kamchatka', 53.0167, 158.65, 720, 720),
        ('Asia/Anadyr', 64.75, 177.4833, 720, 720),
        ('Europe/Moscow', 55.7558, 37.6173, 180, 180),  # Moscow
        ('Europe/Moscow', 59.9311, 30.3609, 180, 180),  # St Petersburg
        ('Europe/Kaliningrad', 54.7104, 20.4522, 120, 120),  # Kaliningrad
        ('Europe/Moscow', 55.7887, 49.1221, 180, 180),  # Kazan
        ('Europe/Samara', 53.1959, 50.1002, 240, 240),  # Samara
        ('Asia/Yekaterinburg', 54.7388, 55.9721, 300, 300),  # Ufa
        ('Asia/Yekaterinburg', 58.0105, 56.2502, 300, 300),  # Perm
        ('Asia/Yekaterinburg', 56.8389, 60.6057, 300, 300),  # Yekaterinburg
        ('Asia/Omsk', 54.9885, 73.3242, 360, 360),  # Omsk
        ('Asia/Novosibirsk', 55.0084, 82.9357, 420, 420),  # Novosibirsk
        ('Asia/Krasnoyarsk', 56.0153, 92.8932, 420, 420),  # Krasnoyarsk
        ('Asia/Irkutsk', 52.287, 104.305, 480, 480),  # Irkutsk
        ('Asia/Vladivostok', 43.1198, 131.8869, 600, 600),  # Vladivostok
        ('Europe/Moscow', 43.6028, 39.7342, 180, 180),  # Sochi
        ('Europe/Moscow', 51.672, 39.1843, 180, 180),  # Voronezh
        ('Europe/Moscow', 47.2357, 39.7015, 180, 180),  # Rostov-on-Don
        ('Europe/Moscow', 45.0355, 38.9753, 180, 180),  # Krasnodar
        ('Europe/Moscow', 56.2965, 43.9361, 180, 180),  # Nizhny Novgorod
        ('Europe/Saratov', 51.5331, 46.0342, 240, 240),  # Saratov
        ('Europe/Volgograd', 48.708, 44.5133, 180, 180),  # Volgograd
        ('Asia/Yekaterinburg', 55.1644, 61.4368, 300, 300),  # Chelyabinsk
        ('Asia/Yekaterinburg', 57.1522, 65.5272, 300, 300),  # Tyumen
        ('Asia/Tomsk', 56.4977, 84.9744, 420, 420),  # Tomsk
        ('Asia/Vladivostok', 48.4802, 135.0719, 600, 600),  # Khabarovsk
        ('Europe/Moscow', 68.9585, 33.0827, 180, 180),  # Murmansk
    ),
    'RW': (('Africa/Kigali', -1.95, 30.0667, 120, 120),),
    'SA': (('Asia/Riyadh', 24.6333, 46.7167, 180, 180),),
    'SB': (('Pacific/Guadalcanal', -9.5333, 160.2, 660, 660),),
    'SC': (('Indian/Mahe', -4.6667, 55.4667, 240, 240),),
    'SD': (('Africa/Khartoum', 15.6, 32.5333, 120, 120),),
    'SE': (('Europe/Stockholm', 59.3333, 18.05, 60, 120),),
    'SG': (('Asia/Singapore', 1.2833, 103.85, 480, 480),),
    'SH': (('Atlantic/St_Helena', -15.9167, -5.7, 0, 0),),
    'SI': (('Europe/Ljubljana', 46.05, 14.5167, 60, 120),),
    'SJ': (('Arctic/Longyearbyen', 78.0, 16.0, 60, 120),),
    'SK': (('Europe/Bratislava', 48.15, 17.1167, 60, 120),),
    'SL': (('Africa/Freetown', 8.5, -13.25, 0, 0),),
    'SM': (('Europe/San_Marino', 43.9167, 12.4667, 60, 120),),
    'SN': (('Africa/Dakar', 14.6667, -17.4333, 0, 0),),
    'SO': (('Africa/Mogadishu', 2.0667, 45.3667, 180, 180),),
    'SR': (('America/Paramaribo', 5.8333, -55.1667, -180, -180),),
    'SS': (('Africa/Juba', 4.85, 31.6167, 120, 120),),
    'ST': (('Africa/Sao_Tome', 0.3333, 6.7333, 0, 0),),
    'SV': (('America/El_Salvador', 13.7, -89.2, -360, -360),),
    'SX': (('America/Lower_Princes', 18.0514, -63.0472, -240, -240),),
    'SY': (('Asia/Damascus', 33.5, 36.3, 180, 180),),
    'SZ': (('Africa/Mbabane', -26.3, 31.1, 120, 120),),
    'TC': (('America/Grand_Turk', 21.4667, -71.1333, -300, -240),),
    'TD': (('Africa/Ndjamena', 12.1167, 15.05, 60, 60),),
    'TF': (('Indian/Kerguelen', -49.3528, 70.2175, 300, 300),),
    'TG': (('Africa/Lome', 6.1333, 1.2167, 0, 0),),
    'TH': (('Asia/Bangkok', 13.75, 100.5167, 420, 420),),
    'TJ': (('Asia/Dushanbe', 38.5833, 68.8, 300, 300),),
    'TK': (('Pacific/Fakaofo', -9.3667, -171.2333, 780, 780),),
    'TL': (('Asia/Dili', -8.55, 125.5833, 540, 540),),
    'TM': (('Asia/Ashgabat', 37.95, 58.3833, 300, 300),),
    'TN': (('Africa/Tunis', 36.8, 10.1833, 60, 60),),
    'TO': (('Pacific/Tongatapu', -21.1333, -175.2, 780, 780),),
    'TR': (('Europe/Istanbul', 41.0167, 28.9667, 180, 180),),
    'TT': (('America/Port_of_Spain', 10.65, -61.5167, -240, -240),),
    'TV': (('Pacific/Funafuti', -8.5167, 179.2167, 720, 720),),
    'TW': (('Asia/Taipei', 25.05, 121.5, 480, 480),),
    'TZ': (('Africa/Dar_es_Salaam', -6.8, 39.2833, 180, 180),),
    'UA': (
        ('Europe/Simferopol', 44.95, 34.1, 180, 180),
        ('Europe/Kyiv', 50.4333, 30.5167, 120, 180),
        ('Europe/Kyiv', 50.4501, 30.5234, 120, 180),  # Kyiv
    ),
    'UG': (('Africa/Kampala', 0.3167, 32.4167, 180, 180),),
    'UM': (
        ('Pacific/Midway', 28.2167, -177.3667, -660, -660),
        ('Pacific/Wake', 19.2833, 166.6167, 720, 720),
    ),
    'US': (
        ('America/New_York', 40.7142, -74.0064, -300, -240),
        ('America/Detroit', 42.3314, -83.0458, -300, -240),
        ('America/Kentucky/Louisville', 38.2542, -85.7594, -300, -240),
        ('America/Kentucky/Monticello', 36.8297, -84.8492, -300, -240),
        ('America/Indiana/Indianapolis', 39.7683, -86.1581, -300, -240),
        ('America/Indiana/Vincennes', 38.6772, -87.5286, -300, -240),
        ('America/Indiana/Winamac', 41.0514, -86.6031, -300, -240),
        ('America/Indiana/Marengo', 38.3756, -86.3447, -300, -240),
        ('America/Indiana/Petersburg', 38.4919, -87.2786, -300, -240),
        ('America/Indiana/Vevay', 38.7478, -85.0672, -300, -240),
        ('America/Chicago', 41.85, -87.65, -360, -300),
        ('America/Indiana/Tell_City', 37.9531, -86.7614, -360, -300),
        ('America/Indiana/Knox', 41.2958, -86.625, -360, -300),
        ('America/Menominee', 45.1078, -87.6142, -360, -300),
        ('America/North_Dakota/Center', 47.1164, -101.2992, -360, -300),
        ('America/North_Dakota/New_Salem', 46.845, -101.4108, -360, -300),
        ('America/North_Dakota/Beulah', 47.2642, -101.7778, -360, -300),
        ('America/Denver', 39.7392, -104.9842, -420, -360),
        ('America/Boise', 43.6136, -116.2025, -420, -360),
        ('America/Phoenix', 33.4483, -112.0733, -420, -420),
        ('America/Los_Angeles', 34.0522, -118.2428, -480, -420),
        ('America/Anchorage', 61.2181, -149.9003, -540, -480),
        ('America/Juneau', 58.3019, -134.4197, -540, -480),
        ('America/Sitka', 57.1764, -135.3019, -540, -480),
        ('America/Metlakatla', 55.1269, -131.5764, -540, -480),
        ('America/Yakutat', 59.5469, -139.7272, -540, -480),
        ('America/Nome', 64.5011, -165.4064, -540, -480),
        ('America/Adak', 51.88, -176.6581, -600, -540),
        ('Pacific/Honolulu', 21.3069, -157.8583, -600, -600),
        ('America/Los_Angeles', 47.6062, -122.3321, -480, -420),  # Seattle
        ('America/Los_Angeles', 45.5152, -122.6784, -480, -420),  # Portland
        ('America/Los_Angeles', 47.6588, -117.426, -480, -420),  # Spokane
        ('America/Los_Angeles', 37.7749, -122.4194, -480, -420),  # San Francisco
        ('America/Los_Angeles', 38.5816, -121.4944, -480, -420),  # Sacramento
        ('America/Los_Angeles', 36.1699, -115.1398, -480, -420),  # Las Vegas
        ('America/Los_Angeles', 39.5296, -119.8138, -480, -420),  # Reno
        ('America/Los_Angeles', 32.7157, -117.1611, -480, -420),  # San Diego
        ('America/Boise', 43.615, -116.2023, -420, -360),  # Boise
        ('America/Denver', 40.7608, -111.891, -420, -360),  # Salt Lake City
        ('America/Phoenix', 33.4484, -112.074, -420, -420),  # Phoenix
        ('America/Phoenix', 32.2226, -110.9747, -420, -420),  # Tucson
        ('America/Denver', 35.0844, -106.6504, -420, -360),  # Albuquerque
        ('America/Denver', 31.7619, -106.485, -420, -360),  # El Paso
        ('America/Denver', 39.7392, -104.9903, -420, -360),  # Denver
        ('America/Denver', 45.7833, -108.5007, -420, -360),  # Billings
        ('America/Denver', 44.0805, -103.231, -420, -360),  # Rapid City
        ('America/Chicago', 32.7767, -96.797, -360, -300),  # Dallas
        ('America/Chicago', 29.7604, -95.3698, -360, -300),  # Houston
        ('America/Chicago', 30.2672, -97.7431, -360, -300),  # Austin
        ('America/Chicago', 29.4241, -98.4936, -360, -300),  # San Antonio
        ('America/Chicago', 35.4676, -97.5164, -360, -300),  # Oklahoma City
        ('America/Chicago', 39.0997, -94.5786, -360, -300),  # Kansas City
        ('America/Chicago', 41.2565, -95.9345, -360, -300),  # Omaha
        ('America/Chicago', 44.9778, -93.265, -360, -300),  # Minneapolis
        ('America/Chicago', 41.8781, -87.6298, -360, -300),  # Chicago
        ('America/Chicago', 43.0389, -87.9065, -360, -300),  # Milwaukee
        ('America/Chicago', 38.627, -90.1994, -360, -300),  # St. Louis
        ('America/Chicago', 35.1495, -90.049, -360, -300),  # Memphis
        ('America/Chicago', 36.1627, -86.7816, -360, -300),  # Nashville
        ('America/Chicago', 29.9511, -90.0715, -360, -300),  # New Orleans
        ('America/Chicago', 33.5186, -86.8104, -360, -300),  # Birmingham
        ('America/Chicago', 30.4213, -87.2169, -360, -300),  # Pensacola
        ('America/Chicago', 46.8772, -96.7898, -360, -300),  # Fargo
        ('America/Indiana/Indianapolis', 39.7684, -86.1581, -300, -240),  # Indianapolis
        ('America/Kentucky/Louisville', 38.2527, -85.7585, -300, -240),  # Louisville
        ('America/New_York', 33.749, -84.388, -300, -240),  # Atlanta
        ('America/New_York', 25.7617, -80.1918, -300, -240),  # Miami
        ('America/New_York', 28.5383, -81.3792, -300, -240),  # Orlando
        ('America/New_York', 27.9506, -82.4572, -300, -240),  # Tampa
        ('America/New_York', 35.2271, -80.8431, -300, -240),  # Charlotte
        ('America/New_York', 35.9606, -83.9207, -300, -240),  # Knoxville
        ('America/New_York', 35.0456, -85.3097, -300, -240),  # Chattanooga
        ('America/Detroit', 42.3314, -83.0458, -300, -240),  # Detroit
        ('America/New_York', 41.4993, -81.6944, -300, -240),  # Cleveland
        ('America/New_York', 40.4406, -79.9959, -300, -240),  # Pittsburgh
        ('America/New_York', 38.9072, -77.0369, -300, -240),  # Washington
        ('America/New_York', 40.7128, -74.006, -300, -240),  # New York
        ('America/New_York', 42.3601, -71.0589, -300, -240),  # Boston
        ('America/Anchorage', 61.2181, -149.9003, -540, -480),  # Anchorage
        ('Pacific/Honolulu', 21.3069, -157.8583, -600, -600),  # Honolulu
        ('America/Los_Angeles', 47.2529, -122.4443, -480, -420),  # Tacoma
        ('America/Los_Angeles', 44.0521, -123.0868, -480, -420),  # Eugene
        ('America/Los_Angeles', 44.0582, -121.3153, -480, -420),  # Bend
        ('America/Los_Angeles', 36.7378, -119.7871, -480, -420),  # Fresno
        ('America/Los_Angeles', 35.3733, -119.0187, -480, -420),  # Bakersfield
        ('America/Los_Angeles', 47.6777, -116.7805, -480, -420),  # Coeur d'Alene
        ('America/Boise', 42.563, -114.4609, -420, -360),  # Twin Falls
        ('America/Denver', 46.8721, -113.994, -420, -360),  # Missoula
        ('America/Denver', 38.8339, -104.8214, -420, -360),  # Colorado Springs
        ('America/Denver', 41.14, -104.8202, -420, -360),  # Cheyenne
        ('America/Denver', 35.687, -105.9378, -420, -360),  # Santa Fe
        ('America/Denver', 32.3199, -106.7637, -420, -360),  # Las Cruces
        ('America/Phoenix', 35.1983, -111.6513, -420, -420),  # Flagstaff
        ('America/Chicago', 46.8083, -100.7837, -360, -300),  # Bismarck
        ('America/Chicago', 43.5446, -96.7311, -360, -300),  # Sioux Falls
        ('America/Chicago', 41.5868, -93.625, -360, -300),  # Des Moines
        ('America/Chicago', 37.6872, -97.3301, -360, -300),  # Wichita
        ('America/Chicago', 36.154, -95.9928, -360, -300),  # Tulsa
        ('America/Chicago', 33.5779, -101.8552, -360, -300),  # Lubbock
        ('America/Chicago', 35.222, -101.8313, -360, -300),  # Amarillo
        ('America/Chicago', 27.8006, -97.3964, -360, -300),  # Corpus Christi
        ('America/Chicago', 34.7465, -92.2896, -360, -300),  # Little Rock
        ('America/Chicago', 32.2988, -90.1848, -360, -300),  # Jackson
        ('America/Chicago', 30.6954, -88.0399, -360, -300),  # Mobile
        ('America/Chicago', 34.7304, -86.5861, -360, -300),  # Huntsville
        ('America/Chicago', 43.0731, -89.4012, -360, -300),  # Madison
        ('America/Chicago', 39.7817, -89.6501, -360, -300),  # Springfield IL
        ('America/Chicago', 37.9716, -87.5711, -360, -300),  # Evansville
        ('America/Chicago', 36.9685, -86.4808, -360, -300),  # Bowling Green
        ('America/New_York', 39.9612, -82.9988, -300, -240),  # Columbus OH
        ('America/New_York', 39.1031, -84.512, -300, -240),  # Cincinnati
        ('America/New_York', 38.0406, -84.5037, -300, -240),  # Lexington
        ('America/New_York', 35.7796, -78.6382, -300, -240),  # Raleigh
        ('America/New_York', 30.3322, -81.6557, -300, -240),  # Jacksonville
        ('America/New_York', 30.4383, -84.2807, -300, -240),  # Tallahassee
        ('America/Detroit', 42.9634, -85.6681, -300, -240),  # Grand Rapids
        ('America/Indiana/Indianapolis', 41.6764, -86.252, -300, -240),  # South Bend
        ('America/New_York', 42.8864, -78.8784, -300, -240),  # Buffalo
        ('America/Anchorage', 64.8378, -147.7164, -540, -480),  # Fairbanks
    ),
    'UY': (('America/Montevideo', -34.9092, -56.2125, -180, -180),),
    'UZ': (
        ('Asia/Samarkand', 39.6667, 66.8, 300, 300),
        ('Asia/Tashkent', 41.3333, 69.3, 300, 300),
    ),
    'VA': (('Europe/Vatican', 41.9022, 12.4531, 60, 120),),
    'VC': (('America/St_Vincent', 13.15, -61.2333, -240, -240),),
    'VE': (('America/Caracas', 10.5, -66.9333, -240, -240),),
    'VG': (('America/Tortola', 18.45, -64.6167, -240, -240),),
    'VI': (('America/St_Thomas', 18.35, -64.9333, -240, -240),),
    'VN': (('Asia/Ho_Chi_Minh', 10.75, 106.6667, 420, 420),),
    'VU': (('Pacific/Efate', -17.6667, 168.4167, 660, 660),),
    'WF': (('Pacific/Wallis', -13.3, -176.1667, 720, 720),),
    'WS': (('Pacific/Apia', -13.8333, -171.7333, 780, 780),),
    'YE': (('Asia/Aden', 12.75, 45.2, 180, 180),),
    'YT': (('Indian/Mayotte', -12.7833, 45.2333, 180, 180),),
    'ZA': (('Africa/Johannesburg', -26.25, 28.0, 120, 120),),
    'ZM': (('Africa/Lusaka', -15.4167, 28.2833, 120, 120),),
    'ZW': (('Africa/Harare', -17.8333, 31.05, 120, 120),),
}
