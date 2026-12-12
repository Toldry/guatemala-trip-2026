"""Events for public-transport.ics, the car-free alternative.

Same format as calendar.py (local Guatemala time, UTC-6; "Free: ..." events
for free time; "Option 1: ...", "Option 2: ..." for alternatives, with
overlapping times). Anchors point into public-transport/index.html; each day
in Part 2 of src/public-transport.md has a "day's plan" that these events
mirror, so keep the two in step.
"""

GUIDE = "https://toldry.github.io/guatemala-trip-2026/public-transport/"

S21 = "#21-antigua--acatenango-1317-dec"
S22 = "#22-xela--the-trek-to-lake-atitlán-1721-dec"
S23 = "#23-lake-atitlán-2124-dec"
S24 = "#24-lanquín--semuc-champey-2427-dec"
S25 = "#25-flores--tikal-2729-dec"
S26 = "#26-río-dulce--back-to-the-airport-2931-dec"

# One anchor per day, 11–31 Dec (11–12 Dec: early arrival, one of you)
D11 = "#fri-11-dec--early-arrival-land-1100-get-to-antigua-"
D12 = "#sat-12-dec--early-arrival-pacaya-or-real-rock-"
D13 = "#sun-13-dec--land-2125-transfer-to-antigua"
D14 = "#mon-14-dec--antigua-with-a-morning-bike-ride-"
D15 = "#tue-15-dec--acatenango-day-1-hike-up-to-camp-"
D16 = "#wed-16-dec--acatenango-day-2-summit-at-sunrise-back-to-antigua-"
D17 = "#thu-17-dec--shuttle-from-antigua-to-xela"
D18 = "#fri-18-dec--an-easy-day-in-xela-and-the-trek-briefing-at-1800"
D19 = "#sat-19-dec--the-trek-day-1-leave-xela-on-foot-"
D20 = "#sun-20-dec--the-trek-day-2-"
D21 = "#mon-21-dec--the-trek-day-3-sunrise-over-the-lake-finish-in-san-pedro-"
D22 = "#tue-22-dec--a-lake-day-kayak-or-zipline-then-swimming-"
D23 = "#wed-23-dec--san-juan-at-your-own-pace-or-one-more-climb"
D24 = "#thu-24-dec--lake-atitlán--lanquín-by-shuttle-or-driver"
D25 = "#fri-25-dec--christmas-in-lanquín-caves-and-river-tubing-"
D26 = "#sat-26-dec--semuc-champey-"
D27 = "#sun-27-dec--lanquín--flores-by-driver-or-shuttle"
D28 = "#mon-28-dec--tikal-with-or-without-yaxhá"
D29 = "#tue-29-dec--flores--río-dulce-by-shuttle--hot-waterfall-"
D30 = "#wed-30-dec--río-dulce--guatemala-city-by-pullman-fly-at-0230"
D31 = "#thu-31-dec--fly-home-at-0230-"

SLEEP = [
    ("2026-12-11", 2, "Antigua (early arrival, one of you)", "Antigua Guatemala", D11),
    ("2026-12-13", 2, "Antigua", "Antigua Guatemala", S21),
    ("2026-12-15", 1, "Acatenango camp (~3,600 m)", "Volcán Acatenango", S21),
    ("2026-12-16", 1, "Antigua", "Antigua Guatemala", S21),
    ("2026-12-17", 2, "Xela", "Quetzaltenango", S22),
    ("2026-12-19", 2, "Trek homestays (Quetzaltrekkers)", "", S22),
    ("2026-12-21", 3, "San Juan La Laguna", "San Juan La Laguna", S23),
    ("2026-12-24", 3, "Lanquín", "Lanquín, Alta Verapaz", S24),
    ("2026-12-27", 2, "Flores", "Flores, Petén", S25),
    ("2026-12-29", 1, "Río Dulce", "Río Dulce, Izabal", S26),
]

TIMED = [
    # Fri 11 (early arrival, one of you)
    ("2026-12-11", "11:00", "12:30", "✈ Early arrival (one of you): land at GUA",
     "La Aurora International Airport", "No car until the 13th: Uber, tuk-tuks and tours.", D11),
    ("2026-12-11", "14:30", "16:30", "Option 1: 🚐 Shared shuttle GUA → Antigua (US$18)",
     "Antigua Guatemala", "Guatemala Transportation, 14:30. Book and prepay online.", D11),
    ("2026-12-11", "12:30", "14:00", "Option 2: 🚕 Uber GUA → Antigua (~Q320)",
     "Antigua Guatemala", "Quickest. In-app drivers only.", D11),
    ("2026-12-11", "12:30", "14:00", "Option 3: 🚗 Private transfer or taxi desk → Antigua",
     "Antigua Guatemala", "Ixchel US$55 solo; taxi: agree the price first.", D11),
    ("2026-12-11", "14:00", "15:30", "🛏 Check in, lunch", "Antigua Guatemala", "", D11),
    ("2026-12-11", "16:00", "18:30", "Option 1: 🧗 Bouldering at Tacaná Climbing",
     "Tacaná Climbing, Calle de la Finca El Portal 11, Antigua",
     "Day pass Q85 with shoes. Register online first.", D11),
    ("2026-12-11", "16:00", "18:30", "Option 2: 🚶 Free: rest or wander Antigua",
     "Antigua Guatemala", "", D11),
    ("2026-12-11", "19:00", "21:00", "🍽 Dinner in Antigua", "Antigua Guatemala",
     "Tuk-tuk or Uber after 22:00.", D11),
    # Sat 12 (early arrival, one of you)
    ("2026-12-12", "06:00", "14:00", "Option 1: 🌋 Pacaya volcano tour",
     "Volcán de Pacaya", "Hotel pickup ~06:00. Park entry Q100 if not included.", D12),
    ("2026-12-12", "07:00", "15:00", "Option 2: 🧗 Outdoor climbing at Lake Amatitlán",
     "Lake Amatitlán", "Guided, with Old Town Outfitters. Ask the price.", D12),
    ("2026-12-12", "08:00", "12:00", "Option 3: 🥞 Valhalla pancakes, then Hobbitenango",
     "Valhalla Macadamia Farm, San Miguel Dueñas", "Hobbitenango before the clouds.", D12),
    ("2026-12-12", "14:00", "17:30", "🚶 Free: rest, Tacaná, or rent Acatenango gear",
     "Antigua Guatemala", "Renting gear now frees up 14 Dec.", D12),
    ("2026-12-12", "19:00", "21:00", "🍽 Dinner in Antigua", "Antigua Guatemala", "", D12),
    # Sun 13 daytime (early arrival, one of you)
    ("2026-12-13", "08:30", "12:30", "Option 1: ☕ De La Gente coffee co-op tour",
     "San Miguel Escobar, Sacatepéquez", "~US$38 with shuttle. Book early.", D13),
    ("2026-12-13", "08:30", "12:30", "Option 2: ☕ Finca Filadelfia coffee tour",
     "Finca Filadelfia, Antigua", "~US$20–25 at the farm. Phone +502 7728 0800.", D13),
    ("2026-12-13", "11:00", "13:00", "Option 3: 🍫 ChocoMuseo bean-to-bar workshop",
     "ChocoMuseo, Antigua", "~US$30.", D13),
    ("2026-12-13", "14:00", "18:00", "🚶 Free: Tacaná, Valhalla or rest",
     "Antigua Guatemala", "Early arrival only. Early night helps.", D13),
    ("2026-12-13", "19:45", "21:25", "Option 1: 🛌 Wait at the Antigua hotel",
     "Antigua Guatemala", "Make sure someone opens the door ~midnight.", D13),
    ("2026-12-13", "19:45", "21:25", "Option 2: 🚕 Uber to GUA to meet the flight",
     "La Aurora International Airport", "~1 h. Ride back together in the booked transfer.", D13),
    # Sun 13
    ("2026-12-13", "21:25", "22:30", "✈ Land at GUA, immigration, bags",
     "La Aurora International Airport", "", D13),
    ("2026-12-13", "22:30", "23:45", "Option 1: 🚐 Private transfer GUA → Antigua",
     "Antigua Guatemala", "~US$72 for the car incl. night surcharge. Driver waits in arrivals.", D13),
    ("2026-12-13", "22:30", "23:59", "Option 2: 🚕 Uber or airport taxi desk GUA → Antigua",
     "Antigua Guatemala", "~Q320. No shared shuttle is listed after 19:00.", D13),
    # Mon 14
    ("2026-12-14", "09:00", "12:00", "🚲 Antigua bike ride (Old Town Outfitters)",
     "Old Town Outfitters, 7a Calle Poniente 23, Antigua", "Golden Arches or Las Tierras Altas.", D14),
    ("2026-12-14", "12:00", "13:30", "🍽 Lunch in Antigua", "Antigua Guatemala", "", D14),
    ("2026-12-14", "13:30", "15:30", "🚶 Free: wander Antigua (Arco, La Merced, market)",
     "Arco de Santa Catalina, Antigua", "Pick up any rented Acatenango gear.", D14),
    ("2026-12-14", "15:30", "16:40", "⛰ Cerro de la Cruz viewpoint",
     "Cerro de la Cruz, Antigua",
     "Open ~07:00–18:00 (or 08:00–17:00). Go while others are about. Down in time for the 17:00 meeting.", D14),
    ("2026-12-14", "17:00", "18:00", "📋 Acatenango pre-trip meeting",
     "Antigua Guatemala",
     "Place and length per the booking. Confirm pick-up time and place, gear, "
     "water and warm clothes.", D14),
    ("2026-12-14", "18:30", "21:00", "🍽 Dinner; pack for Acatenango",
     "Antigua Guatemala", "Leave the big bags with the hotel. Tuk-tuk after 22:00.", D14),
    # Tue 15
    ("2026-12-15", "08:00", "15:00", "⛰ Acatenango: pick-up, hike up to camp",
     "Antigua Guatemala", "Operator transport. Pick-up time: check the booking.", D15),
    ("2026-12-15", "15:00", "17:30", "Option 1: 🛌 Rest at camp", "Volcán Acatenango", "", D15),
    ("2026-12-15", "15:00", "17:30", "Option 2: ⛰ Fuego ridge add-on",
     "Volcán Acatenango",
     "Only if booked. The guidebook warns it's within reach of Fuego's volcanic bombs; I'd skip it.", D15),
    ("2026-12-15", "17:30", "21:00", "🌋 Evening at camp: dinner, watch Fuego erupt",
     "Volcán Acatenango", "Early night: summit start ~04:00.", D15),
    # Wed 16
    ("2026-12-16", "04:00", "13:00", "⛰ Acatenango summit at sunrise, ride back to Antigua",
     "Volcán Acatenango", "", D16),
    ("2026-12-16", "13:00", "16:00", "🛌 Free: rest in Antigua (shower, nap, lunch)",
     "Antigua Guatemala", "Nothing planned.", D16),
    ("2026-12-16", "16:00", "17:00", "💵 ATM: some cash; confirm tomorrow's shuttle to Xela",
     "Antigua Guatemala",
     "ATM inside a bank or supermarket; banks close ~17:00. Xela has ATMs too; "
     "San Juan and Santa Clara have none.", D16),
    ("2026-12-16", "18:30", "21:00", "🍽 Easy dinner, early night", "Antigua Guatemala", "", D16),
    # Thu 17
    ("2026-12-17", "08:00", "12:30", "Option 1: 🚐 Morning shuttle Antigua → Xela (~4 h)",
     "Quetzaltenango",
     "~US$45 each. Morning departures from 07:00 listed on Bookaway; confirm with an agency.", D17),
    ("2026-12-17", "08:00", "13:30", "Option 2: ☕ Free: slow breakfast, last walk in Antigua",
     "Antigua Guatemala", "Check out; leave bags at the hotel until the 14:00 pickup.", D17),
    ("2026-12-17", "14:00", "18:00", "Option 2: 🚐 Monte Verde shuttle Antigua → Xela (~4 h)",
     "Quetzaltenango", "~US$30 each. Hotel pickup and drop-off; arrives just after dark.", D17),
    ("2026-12-17", "12:30", "17:30", "Option 1: 🛏 Check in, lunch, first walk round Parque Centro América",
     "Parque Centro América, Quetzaltenango", "", D17),
    ("2026-12-17", "07:00", "09:30", "Option 3: 🚗 Driver Antigua → Chichicastenango (~2.5 h)",
     "Chichicastenango", "≈ US$150–250 for the car for the day (estimate).", D17),
    ("2026-12-17", "09:30", "13:00", "Option 3: 🛍 Chichicastenango Thursday market",
     "Iglesia de Santo Tomás, Chichicastenango",
     "Market Thu & Sun ~06:00–18:00, busiest 09:00–14:00. Large, loud crowds; mid-Dec fiesta with processions, bands and fireworks. "
     "Watch your pockets.", D17),
    ("2026-12-17", "08:00", "09:00", "Option 4: 🐔 Chicken bus Antigua → Chimaltenango",
     "Chimaltenango",
     "Last choice. From the terminal behind the market, ≈ Q5–Q10 each. "
     "Bags on your lap or in sight; phones away.", D17),
    ("2026-12-17", "09:00", "13:00", "Option 4: 🐔 Chicken bus Chimaltenango → Xela (~3–4 h)",
     "Quetzaltenango",
     "Q25–Q40 each on the CA-1; change at Los Encuentros or Cuatro Caminos if no direct bus. "
     "Busy roadside change: watch the bags. Taxi to the hotel.", D17),
    ("2026-12-17", "13:00", "16:30", "Option 3: 🚗 Driver Chichicastenango → Xela (~3 h)",
     "Quetzaltenango", "Arrive before dark; check in.", D17),
    ("2026-12-17", "18:30", "21:00", "🍽 Dinner in Xela", "Quetzaltenango", "Taxi after ~21:00.", D17),
    # Fri 18
    ("2026-12-18", "06:45", "07:45", "Option 1: 🐔 Bus or 🚕 taxi Xela → Laguna Chicabal",
     "San Martín Sacatepéquez",
     "Bus towards Colomba/Coatepeque, Q5–Q15; ask for 'la parada de la laguna'. "
     "Or a taxi that waits, ≈ Q300–Q400 return.", D18),
    ("2026-12-18", "08:00", "12:30", "Option 1: ⛰ Laguna Chicabal",
     "Laguna Chicabal, San Martín Sacatepéquez",
     "Open 08:00–13:00. No swimming (sacred). Q20 each. Keep it gentle.", D18),
    ("2026-12-18", "12:30", "13:30", "Option 1: 🚌 Back to Xela", "Quetzaltenango", "", D18),
    ("2026-12-18", "09:00", "12:30", "Option 2: ♨ Fuentes Georginas by shuttle",
     "Fuentes Georginas, Zunil",
     "Open ~09:00–18:00. Collectivo leaves Xela at 09:00, ~US$25 each incl. entry. "
     "Or Las Cumbres steam sauna by bus to Zunil (hours unpublished: phone ahead).", D18),
    ("2026-12-18", "08:00", "13:30", "Option 3: 🛌 Free: slow morning in Xela",
     "Parque Centro América, Quetzaltenango", "Coffee, the market, nothing planned.", D18),
    ("2026-12-18", "08:30", "09:30", "Option 4: 🐔 Bus or 🚕 taxi Xela → San Andrés Xecul",
     "San Andrés Xecul",
     "Chicken bus signed 'San Andrés' from Minerva, Q10–Q15, leaves when full. "
     "Or a taxi that waits, ≈ Q150–Q250 return.", D18),
    ("2026-12-18", "09:30", "11:00", "Option 4: ⛪ San Andrés Xecul church",
     "Iglesia de San Andrés Xecul", "The yellow folk-art façade. Usually open by day; exact hours unknown; not during Mass.", D18),
    ("2026-12-18", "11:00", "12:00", "Option 4: 🚌 Back to Xela", "Quetzaltenango", "", D18),
    ("2026-12-18", "13:30", "17:30", "🛌 Free: lunch, rest, pack the trek bag",
     "Quetzaltenango", "Snacks, cash in quetzales for the meeting.", D18),
    ("2026-12-18", "18:00", "19:00", "📋 Trek briefing (Quetzaltrekkers, mandatory)",
     "Quetzaltrekkers, 6a Calle 15-57, Zona 1, Quetzaltenango",
     "Pay the balance in cash, Q100 gear deposit, poles Q20 each, "
     "book the bag drop to San Pedro (Q110 a bag).", D18),
    ("2026-12-18", "19:00", "21:00", "🍽 Dinner, early night", "Quetzaltenango",
     "Meet at the office at 06:00.", D18),
    # Sat 19
    ("2026-12-19", "06:00", "17:00", "⛰ Trek day 1: leave Xela on foot",
     "Quetzaltrekkers, 6a Calle 15-57, Zona 1, Quetzaltenango",
     "Meet 06:00 with your packed bag; big bags go in the bag drop. "
     "+502 5258-2313.", D19),
    ("2026-12-19", "17:00", "21:00", "🏠 Evening at the village homestay",
     "", "Dinner included. Sleeping bag on the floor.", D19),
    # Sun 20
    ("2026-12-20", "07:00", "17:00", "⛰ Trek day 2: over the high ground (~3,050 m)",
     "", "Breakfast and lunch included.", D20),
    ("2026-12-20", "17:00", "21:00", "🏠 Evening at the homestay (temascal on one of the nights)",
     "", "Early night: pre-dawn start for the sunrise.", D20),
    # Mon 21
    ("2026-12-21", "04:30", "07:00", "🌄 Trek day 3: sunrise over Lake Atitlán", "", "", D21),
    ("2026-12-21", "07:00", "12:00", "⛰ Descend to San Juan and San Pedro; trek ends",
     "Restaurante El Fondeadero, San Pedro La Laguna", "Tip the guides.", D21),
    ("2026-12-21", "12:00", "14:00", "🍽 Lunch by the lake in San Pedro", "San Pedro La Laguna", "", D21),
    ("2026-12-21", "14:00", "15:00", "🧳 Collect the bags at El Fondeadero",
     "Restaurante El Fondeadero, San Pedro La Laguna", "Bag drop arrives 14:00–15:00.", D21),
    ("2026-12-21", "15:00", "15:30", "🛺 Tuk-tuk to San Juan, check in", "San Juan La Laguna",
     "≈ Q10–Q20. Agree the price first.", D21),
    ("2026-12-21", "15:30", "17:30", "🏊 Free: shower, first swim from the dock",
     "San Juan La Laguna", "", D21),
    ("2026-12-21", "18:00", "21:00", "🍽 Dinner in San Juan", "San Juan La Laguna", "", D21),
    # Tue 22
    ("2026-12-22", "08:00", "12:30", "Option 3: 🛌 Free: long breakfast, slow morning",
     "San Juan La Laguna", "Nothing planned.", D22),
    ("2026-12-22", "09:00", "11:00", "Option 2: 🛶 Kayak or paddleboard on the lake",
     "San Pedro La Laguna", "Mornings are calmer. ~US$10/h single, $20 double.", D22),
    ("2026-12-22", "09:00", "09:45", "Option 1: ⛵ Lancha San Juan → Panajachel",
     "Panajachel dock", "≈ Q25–Q35 each. Then a tuk-tuk (Q10 each) or 15 min walk.", D22),
    ("2026-12-22", "10:30", "12:30", "Option 1: 🪢 Zipline + butterfly dome, Reserva Natural Atitlán",
     "Reserva Natural Atitlán, Panajachel",
     "Check in 10:30 for the 11:00 group. Q310 (1 h 30) or Q450 (2 h) each, entry included.", D22),
    ("2026-12-22", "12:30", "13:30", "Option 1: 🍽 Lunch in Panajachel", "Panajachel", "", D22),
    ("2026-12-22", "13:30", "14:00", "Option 1: ⛵ Lancha Panajachel → San Marcos",
     "San Marcos La Laguna dock", "Then Cerro Tzankujil until 17:00.", D22),
    ("2026-12-22", "12:30", "13:00", "⛵ Lancha San Juan → San Marcos",
     "San Juan La Laguna dock", "Q20–Q25 each. With Option 1, from Panajachel at 13:30 instead.", D22),
    ("2026-12-22", "13:00", "17:00", "🏊 Cerro Tzankujil, swim",
     "Cerro Tzankujil, San Marcos La Laguna", "Q20 each, cash. Last lanchas ~17:00–18:00.", D22),
    ("2026-12-22", "18:00", "21:00", "🍽 Dinner in San Juan", "San Juan La Laguna", "", D22),
    # Wed 23
    ("2026-12-23", "08:00", "16:00", "Option 1: 🚶 Free: wander San Juan La Laguna",
     "San Juan La Laguna",
     "Nothing booked. Ideas: weaving cooperatives, painters' galleries, murals, coffee.", D23),
    ("2026-12-23", "08:00", "14:00", "Option 2: 🚲 Lake-villages bike ride",
     "San Juan La Laguna", "San Juan → San Pablo → San Marcos, swim stop.", D23),
    ("2026-12-23", "06:00", "15:00", "Option 3: ⛰ San Pedro volcano",
     "Volcán San Pedro, San Pedro La Laguna",
     "Only if your legs feel fresh. Tuk-tuk to the park office. Q100 entry + guide Q150–Q200.", D23),
    ("2026-12-23", "16:30", "17:30", "🌅 Sunset at Mirador Kaqasiiwaan",
     "Mirador Kaqasiiwaan, San Juan La Laguna", "Q20–Q30 each. Hours unknown: check the gate is staffed.", D23),
    ("2026-12-23", "18:00", "21:00", "🧳 Dinner, pay the lodge in cash, pack",
     "San Juan La Laguna", "Confirm tomorrow's transport. Early night.", D23),
    # Thu 24
    ("2026-12-24", "06:15", "07:00", "Option 1: ⛵ First lancha San Juan → Panajachel",
     "Panajachel dock", "≈ Q25–Q35 each. Ask the lodge when it leaves.", D24),
    ("2026-12-24", "07:30", "18:30", "🚐 Shuttle Panajachel → Lanquín (~9.5–12 h, booked)",
     "El Retiro Lodge, Lanquín",
     "Booked through El Retiro (in the Q3,255 package). Via Guatemala City and Cobán. "
     "Arrives after dark. Draw cash in Panajachel first if you still need it.", D24),
    ("2026-12-24", "19:00", "23:59", "🎄 Check in at El Retiro, Nochebuena dinner, fireworks",
     "El Retiro Lodge, Lanquín",
     "Pay the Q3,255 package in cash. Kitchen closes 20:30: message them if late.", D24),
    # Fri 25
    ("2026-12-25", "08:00", "12:30", "🛌 Free: slow Christmas breakfast, hammock, river",
     "Lanquín, Alta Verapaz", "No travel today.", D25),
    ("2026-12-25", "12:30", "13:00", "🍽 Lunch", "Lanquín, Alta Verapaz",
     "El Retiro's restaurant is open on Christmas Day (06:00–20:30).", D25),
    ("2026-12-25", "13:00", "16:00", "🏊 River tubing",
     "Río Lanquín", "In the El Retiro package. Ask them for the start time.", D25),
    ("2026-12-25", "17:00", "18:30", "🦇 Grutas de Lanquín: bats at dusk",
     "Grutas de Lanquín", "Meet at El Retiro's reception at 17:00; transport and entry included in the package.", D25),
    ("2026-12-25", "18:30", "21:00", "🍽 Dinner at the lodge", "Lanquín, Alta Verapaz", "", D25),
    # Sat 26
    ("2026-12-26", "08:20", "17:00", "🏊 El Retiro tour: K'anba cave, El Mirador, Semuc pools",
     "El Retiro Lodge, Lanquín",
     "Meet at reception 08:20, leave 08:30. K'anba 09:15, lunch box 12:30, Semuc 13:30, "
     "Mirador 14:30, pools 15:30, back ~17:00. Entry fees included. Water shoes.", D26),
    ("2026-12-26", "17:00", "21:00", "🛌 Free: evening at the lodge, pack",
     "El Retiro Lodge, Lanquín", "Shuttle to Flores at 07:30 tomorrow, from the lodge.", D26),
    # Sun 27
    ("2026-12-27", "07:30", "15:30", "🚐 Shuttle Lanquín → Flores (~8 h, booked)",
     "Flores, Petén",
     "From El Retiro at 07:30 (in the package). "
     "Ask about bloqueos on the Sayaxché road the evening before.", D27),
    ("2026-12-27", "15:30", "16:30", "🛺 Tuk-tuk to the island, check in", "Flores, Petén",
     "", D27),
    ("2026-12-27", "16:30", "17:45", "🚶 Free: sunset walk round Flores island, ATM",
     "Flores, Petén",
     "Draw cash for Tikal (no ATMs there). Sunday: banks shut, use a mall or supermarket ATM.", D27),
    ("2026-12-27", "18:00", "21:00", "🍽 Dinner in Flores", "Flores, Petén",
     "Confirm tomorrow's pickup time. Early night.", D27),
    # Mon 28
    ("2026-12-28", "07:00", "19:30", "Option 1: 🏛 Tikal + 🌅 Yaxhá sunset day tour",
     "Tikal National Park", "~US$55 each with transport and guide; entries extra. Times per operator.", D28),
    ("2026-12-28", "04:30", "06:00", "Option 2: 🚐 Early shuttle Flores → Tikal",
     "Tikal National Park",
     "Flores departures 04:30, 06:00, 08:00, 10:00. Ticket bought online in advance.", D28),
    ("2026-12-28", "06:00", "12:30", "Option 2: 🏛 Tikal (gate opens 06:00)",
     "Tikal National Park", "Hire a guide at the gate.", D28),
    ("2026-12-28", "12:30", "14:00", "Option 2: 🚐 Shuttle Tikal → Flores", "Flores, Petén",
     "Return times unconfirmed: agree yours when you book.", D28),
    ("2026-12-28", "14:00", "17:30", "Option 2: 🏊 Free: San Miguel, Tayasal lookout, rope swing",
     "San Miguel, Petén",
     "Lancha ~10 min from Flores; Jorge's Rope Swing over deep water (~Q20–Q25). "
     "Tayasal lookout may still be closed for works: ask first. Or a swim off a dock in Flores.", D28),
    ("2026-12-28", "19:30", "21:30", "🍽 Dinner in Flores, early night", "Flores, Petén",
     "Shuttle to Río Dulce at 06:00.", D28),
    # Tue 29
    ("2026-12-29", "06:00", "10:00", "🚐 Shuttle Flores → Río Dulce (~4 h)",
     "Río Dulce, Izabal",
     "Daily 06:00 (one listing says 12:00). US$23–36 each. Drop-off: Colifato, Mirador del Río mall. "
     "Alternative: a Petén–capital pullman from the Santa Elena terminal, US$12–24 each, times unconfirmed.", D29),
    ("2026-12-29", "10:00", "10:30", "Option 1: ⛵ Boat or tuk-tuk to the lodge", "Río Dulce, Izabal", "", D29),
    ("2026-12-29", "10:30", "12:00", "Option 1: 🛏 Check in, lunch", "Río Dulce, Izabal", "", D29),
    ("2026-12-29", "12:00", "12:30", "Option 1: 🎫 Buy tomorrow's Litegua ticket in town",
     "Río Dulce, Izabal", "Confirm the departure time (~09:30).", D29),
    ("2026-12-29", "12:30", "13:30", "Option 1: 🚐 Colectivo towards El Estor, to Finca El Paraíso",
     "Finca El Paraíso, El Estor road", "From below the bridge, ~Q15 each.", D29),
    ("2026-12-29", "13:30", "15:45", "Option 1: 🏊 Finca El Paraíso hot waterfall",
     "Finca El Paraíso, El Estor road",
     "Q15–Q20, cash. Closes 16:00 or 17:00 (sources differ). No changing rooms; water shoes for the sharp rocks.", D29),
    ("2026-12-29", "15:45", "16:45", "Option 1: 🚐 Colectivo back to Río Dulce",
     "Río Dulce, Izabal", "Last one passes ~16:30–17:00. Don't cut it fine.", D29),
    ("2026-12-29", "17:00", "21:00", "Option 1: 🛌 Free: evening at the river lodge",
     "Río Dulce, Izabal", "Swim from the dock, dinner on the river.", D29),
    ("2026-12-29", "10:00", "14:00", "Option 2: 🍽 Free: lunch in Río Dulce, keep your bags",
     "Río Dulce, Izabal", "", D29),
    ("2026-12-29", "14:30", "16:30", "Option 2: ⛵ Public lancha Río Dulce → Livingston (1.5–2 h)",
     "Livingston, Izabal",
     "Municipal dock. ~Q125 each (Q115–Q200). Through the gorge; ask about the "
     "Isla de Pájaros and hot-spring stops. No boat back tonight.", D29),
    ("2026-12-29", "16:30", "17:30", "Option 2: 🛏 Check in, walk the main street",
     "Livingston, Izabal", "", D29),
    ("2026-12-29", "18:00", "21:00", "Option 2: 🍽 Garifuna dinner in Livingston",
     "Livingston, Izabal",
     "Tapado at Buga Mama or Las Tres Garífunas. Ask about tomorrow's first boat "
     "to Puerto Barrios. Stay on the main street after dark.", D29),
    # Wed 30
    ("2026-12-30", "07:30", "09:00", "Option 1: 🏊 Free: morning swim from the dock",
     "Río Dulce, Izabal", "", D30),
    ("2026-12-30", "08:00", "09:00", "Option 2: 🏰 Free: Castillo de San Felipe",
     "Castillo de San Felipe de Lara, Río Dulce",
     "Open 08:00–16:00/17:00. Tuk-tuk, 3 km. The lake bank by the fort is fine for a swim.", D30),
    ("2026-12-30", "09:00", "09:30", "⛵ To the Litegua stop in town", "Río Dulce, Izabal",
     "Not if you slept in Livingston (Option 3).", D30),
    ("2026-12-30", "09:30", "15:30", "🚌 Litegua pullman Río Dulce → Guatemala City (~6 h)",
     "Guatemala City",
     "Q120–Q145 each. Fuente del Norte if Litegua is full. "
     "Not if you slept in Livingston (Option 3).", D30),
    ("2026-12-30", "07:00", "07:45", "Option 3: ⛵ Lancha Livingston → Puerto Barrios",
     "Puerto Barrios, Izabal",
     "If you slept in Livingston. ~30–45 min; leaves when full; ask the evening before.", D30),
    ("2026-12-30", "08:30", "14:30", "Option 3: 🚌 Litegua Puerto Barrios → Guatemala City (~5–6 h)",
     "Guatemala City",
     "~US$22–35 each; several departures a day; timetables online disagree. "
     "Then the day room.", D30),
    ("2026-12-30", "15:30", "16:15", "Option 1: 🚕 Uber to the Hilton Garden Inn (Zona 9)",
     "Hilton Garden Inn, Zona 9, Guatemala City", "≈ Q60.", D30),
    ("2026-12-30", "16:15", "22:30", "Option 1: 🛏 Day room and dinner, Hilton Garden Inn",
     "Hilton Garden Inn, Zona 9, Guatemala City", "Bookable by the hour on HotelsByDay.", D30),
    ("2026-12-30", "22:30", "23:00", "Option 1: 🚕 Uber to the airport",
     "La Aurora International Airport", "≈ Q40–Q80.", D30),
    ("2026-12-30", "15:30", "16:30", "Option 2: 🚕 Uber to an airport guesthouse (Zona 13)",
     "Zona 13, Guatemala City", "E.g. L'Aurora Inn or Casa Aurora.", D30),
    ("2026-12-30", "16:30", "23:00", "Option 2: 🛏 Rest and dinner at the guesthouse",
     "Zona 13, Guatemala City", "Free airport shuttle at ~23:00 (L'Aurora Inn).", D30),
    ("2026-12-30", "23:30", "23:59", "✈ Be at the terminal",
     "La Aurora International Airport", "", D30),
    # Thu 31
    ("2026-12-31", "00:00", "02:30", "✈ Airside, wait at the gate",
     "La Aurora International Airport", "", D31),
    ("2026-12-31", "02:30", "03:00", "✈ Flight departs",
     "La Aurora International Airport", "Nothing else planned in Guatemala.", D31),
]

_uids = [(e[0], e[1], e[3].split(":")[0] if e[3].startswith("Option") else "")
         for e in TIMED]
assert len(_uids) == len(set(_uids)), "two events share a date, start time and option"
