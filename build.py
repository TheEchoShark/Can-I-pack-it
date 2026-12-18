#!/usr/bin/env python3
"""Can I pack it: word matrix and page builder for flights from South Africa.

Run:  python3 build.py
Writes:
  word_matrix.csv   one row per search term (brand, synonym or item name) mapped to an item
  word_matrix.json  the same data plus the item rules, for other apps to reuse
  can-i-pack-it.html   the page, with the matrix and matcher embedded

No third-party packages are needed. Edit ITEMS below to add terms or change a rule.
Each rule must cite at least one key from SOURCES. Reviewed 15 Dec 2026.
"""
import csv, json, re, sys
from pathlib import Path

HERE = Path(__file__).parent

SOURCES = {
    "saa": ("SAA restricted baggage items", "https://www.flysaa.com/en/manage-fly/baggage/restricted-items"),
    "saachart": ("SAA 'May I travel with this' chart", "https://www.flysaa.com/documents/51855150/0/May+I+Travel+with+This/3f7c6b26-893d-418e-bc8a-dfc010a628d3"),
    "saafirearms": ("SAA firearms and special baggage", "https://www.flysaa.com/za/en/manageMyTrip/baggage/firearms.html"),
    "sacaa": ("SACAA dangerous goods infographic", "https://caasanwebsitestorage.blob.core.windows.net/aviation-security/DG%20infographic.pdf"),
    "iata68c": ("IATA DGR 68th ed., table 2.3.C (forbidden items)", "https://www.iata.org/contentassets/6fea26dd84d24b26a7a1fd5788561d6e/dgr-68-en-2.3.c.pdf"),
    "iata68b": ("IATA DGR 68th ed., table 2.3.B (no approval needed)", "https://www.iata.org/contentassets/6fea26dd84d24b26a7a1fd5788561d6e/dgr-68-en-2.3.b.pdf"),
    "ltsa": ("Lithuanian CAA summary of ICAO passenger provisions", "https://ltsa.lrv.lt/en/sector-activities/civil-aviation/transport-of-dangerous-goods/provisions-for-dangerous-goods-carried-by-passengers-or-crew/"),
    "timeout": ("Time Out Durban report on SACAA power bank rules", "https://www.timeout.com/durban/news/can-you-take-a-power-bank-on-your-next-flight-063026"),
    "safair": ("FlySafair packing help", "https://flysafair.zendesk.com/hc/en-us/articles/207329815-Packing"),
    "iata68a": ("IATA DGR 68th ed., table 2.3.A (passengers and crew)", "https://www.iata.org/contentassets/6fea26dd84d24b26a7a1fd5788561d6e/dgr-68-en-2.3.a.pdf"),
    "iatamob": ("IATA guidance on battery-powered mobility aids", "https://www.iata.org/en/programs/cargo/dgr/dgr-guidance/"),
    "etihad": ("Etihad dangerous goods carriage guide (IATA rules)", "https://www.etihad.com/content/dam/eag/etihadairways/etihadcom/2025/pdf/help/dangerous-goods-carriage-guide.pdf"),
    "saaspecial": ("SAA special baggage (instruments and pets)", "https://www.flysaa.com/za/en/manageMyTrip/baggage/firearms.html"),
    "saaanimals": ("SAA animals as checked baggage", "https://www.flysaa.com/manage-fly/baggage/checked-baggage/animals"),
    "saarestrict": ("SAA baggage restrictions page", "https://test.flysaa.com/za/en/flyingSAA/baggage/baggageRestrictions.html"),
    "iolgifts": ("IOL: flying with sports gear and gifts (2019)", "https://iol.co.za/travel/2019-12-04-flying-with-christmas-gifts-we-answer-some-faqs/"),
    "gov": ("South African government: goods you may bring into South Africa", "https://www.gov.za/faq/travel-tourism/what-goods-may-i-bring-south-africa"),
}

PH, BA, FD, TO, MD = "Phones and electronics", "Batteries and power", "Food and drink", "Toiletries and liquids", "Medical and baby"
WP, KT, SP, FF, LG = "Weapons and self-defence", "Knives and tools", "Sports equipment", "Fire and flammables", "Large items"
EV = "Everyday items and animals"
CATEGORIES = [PH, BA, FD, TO, MD, WP, KT, SP, FF, LG, EV]

ITEMS = []

def item(id, name, cat, cabin, hold, note, src, syn="", brands="", route=None):
    """cabin/hold: yes | cond | no | ask.  route: {"dom": (cabin, hold, note), "intl": (...)} overrides them.
    syn and brands are comma separated search terms."""
    split = lambda s: [t.strip() for t in s.split(",") if t.strip()]
    r = None
    if route:
        r = {k: {"cabin": v[0], "hold": v[1], "t": v[2]} for k, v in route.items()}
    ITEMS.append({"id": id, "n": name, "c": cat, "cabin": cabin, "hold": hold, "t": note,
                  "s": src.split(), "syn": split(syn), "brands": split(brands), "route": r})

DEVICE_NOTE = "Carry it in the cabin. SACAA treats devices with lithium batteries as cabin items, so confirm with your airline before packing one in the hold."

# ---------- Phones and electronics ----------
item("phone", "Mobile phone", PH, "yes", "ask", DEVICE_NOTE, "sacaa saa",
     syn="phone, cellphone, cell phone, mobile, smartphone, handset, android phone, foldable phone, feature phone",
     brands="iPhone, iPhone 15, iPhone 16, Apple iPhone, Samsung Galaxy, Samsung Galaxy S24, Samsung Galaxy S25, Galaxy A15, Galaxy A55, Galaxy Z Fold, Galaxy Z Flip, Galaxy Note, Huawei, Huawei Nova, Huawei Pura, Xiaomi, Redmi, Poco, Oppo, Vivo, Realme, OnePlus, Google Pixel, Motorola, Moto G, Nokia, Honor, Tecno, Infinix, ZTE, Sony Xperia, Nothing Phone")
item("laptop", "Laptop, tablet or e-reader", PH, "yes", "ask", DEVICE_NOTE, "sacaa saa",
     syn="laptop, notebook, tablet, e-reader, ereader, computer, chromebook, gaming laptop",
     brands="MacBook, MacBook Air, MacBook Pro, iPad, iPad Pro, iPad Mini, Samsung Galaxy Tab, Lenovo, ThinkPad, Dell, Dell XPS, HP, HP Pavilion, Asus, ASUS ROG, Acer, Microsoft Surface, Kindle, Huawei MatePad, Razer, Alienware, MSI")
item("wearable", "Smartwatch, earbuds or headphones", PH, "yes", "ask", DEVICE_NOTE, "sacaa saa",
     syn="smartwatch, smart watch, earbuds, earphones, headphones, headset, fitness tracker, wireless earbuds, noise cancelling headphones",
     brands="Apple Watch, AirPods, AirPods Pro, Galaxy Buds, Galaxy Watch, Fitbit, Garmin, Bose QuietComfort, Sony WH-1000XM5, Beats, Jabra, Huawei Watch")
item("camera", "Camera or drone", PH, "yes", "ask",
     "Carry it in the cabin. Spare camera and drone batteries go in the cabin only. Batteries between 100 and 160 Wh need airline approval and are limited to two.",
     "sacaa saa",
     syn="camera, dslr, mirrorless, drone, quadcopter, action camera, camcorder, video camera",
     brands="GoPro, GoPro Hero, Canon, Canon EOS, Nikon, Sony Alpha, Fujifilm, DJI, DJI Mini, DJI Mavic, Insta360, Panasonic Lumix")
item("speaker", "Bluetooth speaker up to 100 Wh", PH, "yes", "no",
     "SAA allows small battery speakers in cabin baggage only.", "saa",
     syn="speaker, bluetooth speaker, portable speaker, party speaker, boombox, soundbar",
     brands="JBL, JBL Flip, JBL Charge, Bose SoundLink, Sony SRS, Marshall, Ultimate Ears Boom, Anker Soundcore, Sonos Roam")
item("vape", "E-cigarette or vape", PH, "yes", "no",
     "Cabin only. Using one is prohibited on all SAA flights. If your cabin bag is put in the hold, take the device and its lithium-ion batteries out and keep them with you.",
     "saa sacaa",
     syn="vape, vaping, e-cigarette, e cigarette, electronic cigarette, vape pen, heated tobacco, disposable vape",
     brands="Juul, Elf Bar, Vuse, IQOS, Geek Bar, Lost Mary, SMOK, Voopoo")

# ---------- Batteries and power ----------
item("powerbank", "Power bank up to 100 Wh", BA, "yes", "no",
     "Cabin only. SACAA says power banks are never allowed in checked luggage. 100 Wh is about 27,000 mAh. Do not charge it from seat power, do not use it during taxi, take-off or landing, and keep it under the seat, not in the overhead bin.",
     "sacaa timeout saa",
     syn="power bank, powerbank, portable charger, battery pack, external battery, phone charger battery, mAh, jump starter",
     brands="Anker, Anker PowerCore, Xiaomi Mi Power Bank, Baseus, Romoss, Belkin, Ugreen, Samsung power bank, Volt, Mophie, Aukey, INIU, Ravpower")
item("powerbank_big", "Power bank over 100 Wh", BA, "no", "no",
     "The IATA DGR 68th edition, effective 1 January 2027, lists power banks over 100 Wh as forbidden. SAA also sets 100 Wh as the maximum. Portable power stations and rechargeable LED lanterns are not allowed in checked bags.",
     "iata68c saa",
     syn="large power bank, power station, portable power station, 30000 mAh, 40000 mAh, camping battery, solar generator",
     brands="Jackery, EcoFlow, Goal Zero, Bluetti")
item("spare100", "Spare lithium battery up to 100 Wh", BA, "yes", "no",
     "Cabin only. Insulate the terminals. Lithium metal batteries must not exceed 2 g of lithium. Damaged or defective batteries are forbidden.",
     "sacaa saa",
     syn="spare battery, loose battery, lithium battery, lithium ion, lithium-ion, 18650, rechargeable battery, camera battery, phone battery, button cell")
item("spare160", "Spare lithium-ion battery, 100 to 160 Wh", BA, "cond", "no",
     "Cabin only, with airline approval. SAA allows no more than two individually protected spare batteries per passenger.", "saa",
     syn="large battery, drone battery, laptop spare battery, camera battery 160 Wh, e-bike battery")
item("hoverboard", "Hoverboard, e-scooter or similar device", BA, "no", "no",
     "SAA prohibits hoverboards in both hand and checked baggage, and SACAA warns about hoverboards and similar devices with lithium batteries.", "saa sacaa",
     syn="hoverboard, hover board, balance board, self-balancing scooter, electric scooter, e-scooter, segway, electric skateboard",
     brands="Segway, Ninebot, Hover-1, Swagtron, Razor")
item("smartbag", "Smart luggage with a battery", BA, "cond", "cond",
     "The battery must be removable and travel in the cabin. A bag with a built-in battery over 0.3 g lithium metal or 2.7 Wh that cannot be removed is forbidden.",
     "iata68c sacaa",
     syn="smart luggage, smart suitcase, suitcase with battery, connected luggage, bag with charger, motorised luggage",
     brands="Away Carry-On, Bluesmart, Modobag, Cowarobot")
item("secucase", "Security-type case with lithium batteries or pyrotechnics", BA, "no", "no",
     "Totally forbidden.", "iata68c saachart",
     syn="attache case, cash box, cash bag, alarm case, security bag, tamper bag")

# ---------- Food and drink ----------
item("food", "Solid food and snacks", FD, "yes", "yes",
     "Solid food is not on SAA's prohibited items table. What you may bring into another country, and back into South Africa, is set by that country's rules.",
     "saachart gov",
     syn="food, snacks, sandwich, lunch, meal, bread, cake, biscuits, rusks, chocolate, sweets, chips, crisps, nuts, dried fruit, cereal bar, takeaway",
     brands="Ouma Rusks, Simba, Lay's, Cadbury, Lindt, Beacon, Bar One, Peppermint Crisp, Woolworths snacks")
item("meat", "Biltong, meat, dairy, eggs and honey", FD, "ask", "ask",
     "SAA says import and export limits apply to meat. South Africa requires a Department of Agriculture permit (DALRRD) to bring in meat, dairy, honey and eggs, and other countries have their own rules. Check the destination before you pack biltong or droëwors.",
     "saa gov",
     syn="biltong, droewors, dried sausage, boerewors, meat, chicken, beef, pork, cheese, milk, dairy, eggs, animal products, honey, fish, seafood")
item("produce", "Fresh fruit, vegetables, plants and seeds", FD, "ask", "ask",
     "SAA says import and export limits apply to fruit and vegetable products. South Africa requires a DALRRD permit to bring in fresh produce, seeds and wood, and other countries have their own rules.",
     "saa gov",
     syn="fruit, vegetables, avocado, apples, oranges, citrus, bananas, seeds, plants, flowers, bulbs, wood, protea, herbs, potatoes")
item("wetfood", "Sauces, spreads, soups and other wet foods", FD, "yes", "yes",
     "Domestic flights have no cabin liquid limit.", "saachart safair",
     syn="sauce, jam, honey, peanut butter, yoghurt, yogurt, soup, chutney, peri-peri, spread, olive oil, cooking oil, syrup, gravy, dip, pate, hummus, ketchup, mayonnaise, mustard",
     brands="Nando's sauce, Mrs Ball's, Bovril, Marmite, Black Cat, Wilkins, Koo, All Gold, Ina Paarman",
     route={"dom": ("yes", "yes", "Domestic flights have no cabin liquid limit."),
            "intl": ("cond", "yes", "On international departures SAA limits non-essential liquids in the cabin to containers of 100 ml or less in one clear resealable bag of up to 1 litre. Sauces, jam, honey, peanut butter, yoghurt and soups are commonly treated as liquids or gels, so confirm with your airline. Checked bags have no liquid limit apart from dangerous or flammable liquids.")})
item("dryice", "Dry ice for keeping food cold", FD, "ask", "cond",
     "Allowed only for perishables, up to 2.5 kg per person, in packaging that lets the gas escape. Checked bags must be marked 'Dry ice' or 'Carbon dioxide, solid' with the net weight.", "saa",
     syn="dry ice, cooler box, cooler bag, ice pack, perishables, frozen food, carbon dioxide")
item("alc24", "Wine, beer and drinks up to 24% alcohol", FD, "yes", "yes",
     "IATA places no restrictions on drinks of 24% alcohol or less.", "iata68b saachart",
     syn="wine, beer, cider, sparkling wine, champagne, prosecco, lager, rose, liqueur, cream liqueur, duty free, alcohol, drinks",
     brands="Castle Lager, Black Label, Windhoek, Savanna, Hunters Dry, Hunters Gold, Heineken, Corona, Amstel, Carling, Brutal Fruit, Nederburg, Two Oceans, Four Cousins, Kleine Zalze, Amarula",
     route={"dom": ("yes", "yes", "IATA places no restrictions on drinks of 24% alcohol or less."),
            "intl": ("cond", "yes", "IATA sets no dangerous goods limit, but cabin liquid rules apply on international departures. Buy it after security: duty-free purchases go in a sealed security bag with the receipt visible, and connecting passengers must not open it before transfer security.")})
item("alc70", "Spirits over 24% and up to 70% alcohol", FD, "cond", "cond",
     "IATA allows containers up to 5 L in retail packaging, with 5 L total per person. On international departures cabin liquid rules still apply, so spirits usually go in the hold or are bought as sealed duty-free.",
     "iata68b safair",
     syn="whisky, whiskey, brandy, vodka, gin, rum, tequila, spirits, cognac, liquor, schnapps",
     brands="Johnnie Walker, Jack Daniel's, Jameson, Klipdrift, Richelieu, Mainstay, Jagermeister, Hennessy, Smirnoff, Gordon's, Tanqueray, Red Label")

# ---------- Toiletries and liquids ----------
item("toiletries", "Toiletries, perfume and drinks (liquids, gels, aerosols)", TO, "yes", "yes",
     "Liquids are allowed in hand luggage on domestic flights.", "saachart safair",
     syn="liquids, gels, aerosols, shampoo, conditioner, perfume, cologne, deodorant, deodorant spray, hair spray, toothpaste, lotion, moisturiser, sunscreen, sunblock, mouthwash, shower gel, water bottle, water, cold drink, juice, makeup",
     brands="Dove, Nivea, Nivea Sun, Axe, Lynx, Old Spice, Brut, Colgate, Sunsense, Banana Boat, Vaseline, L'Oreal, Chanel, Dior",
     route={"dom": ("yes", "yes", "Liquids are allowed in hand luggage on domestic flights. Flammable or dangerous liquids are still restricted. If your domestic flight connects to an international one, pack non-compliant liquids in checked baggage before check-in."),
            "intl": ("cond", "yes", "Only liquids you need for the trip. Each container must be 100 ml or less, all in one clear resealable plastic bag of up to 1 litre, shown separately at security. Items over the limit are confiscated and cannot be recovered. Checked bags have no liquid limit apart from dangerous or flammable liquids. Flights to Australia and connecting passengers have extra rules.")})
item("solidcosm", "Lipstick, lip balm and solid deodorant", TO, "yes", "yes",
     "Solid cosmetics are exempt from the liquid limits on international departures.", "saachart",
     syn="lipstick, lip balm, solid deodorant, stick deodorant, chapstick, solid perfume, lip gloss stick",
     brands="Chapstick, Carmex, Revlon")
item("powder", "Powders in cabin baggage", TO, "cond", "yes",
     "Some routes limit powders. On SAA flights to the USA from Johannesburg, Accra and Dakar, powders in accessible cabin baggage may not exceed 350 ml, and baby formula and baby powder are exempt but may be inspected. Australian departures have their own limits. Check your destination's rules.",
     "saa saachart",
     syn="powder, protein powder, whey, flour, talc, baby powder, salt, spice, instant coffee, coffee, icing sugar, powdered milk")

# ---------- Medical and baby ----------
item("medicine", "Medicine, eye drops and contact lens solution", MD, "yes", "yes",
     "Prescription medicine (liquid or gel) is exempt from the 100 ml cabin limit on international departures. Non-prescription medicines, saline, eye drops and contact lens solution are exempt up to 100 ml per container. Keep prescriptions with you.",
     "saachart",
     syn="medication, medicine, pills, tablets, painkillers, eye drops, saline, contact lens solution, cough syrup, inhaler, prescription, antibiotics, vitamins, supplements, antihistamine",
     brands="Panado, Disprin, Grand-Pa, Voltaren, Nurofen, Lemsip, Rennie, Strepsils, Allergex")
item("syringe", "Syringes, needles and insulin", MD, "cond", "ask",
     "SAA allows them in the cabin if accompanied by clearly labelled medication such as insulin. Unlabelled substances with syringes may be refused. Liquids for diabetic passengers are exempt from the cabin liquid limit. Keep the prescription or a doctor's letter with you. FlySafair's packing page lists medical needles as checked baggage only, so ask FlySafair before you fly with them.",
     "saachart safair",
     syn="syringe, needle, insulin, injection, diabetic, insulin pen, epipen, lancet, glucose monitor, sharps",
     brands="EpiPen, NovoPen, Lantus, Humalog, OneTouch, Accu-Chek")
item("babyfood", "Baby formula, milk and baby food", MD, "yes", "yes",
     "Baby formula, milk and baby food are exempt from the 100 ml cabin limit when you travel with the child. Formula and baby powder are also exempt from the 350 ml powder limit on USA-bound flights, but may be inspected.",
     "saachart saa",
     syn="baby formula, formula, baby milk, baby food, puree, breast milk, infant milk, toddler milk, bottle",
     brands="NAN, Lactogen, Aptamil, Pelargon, S-26, Purity, Similac, Enfamil, Cerelac")
item("oxygen", "Medical oxygen using liquid oxygen", MD, "no", "no",
     "Personal devices that use liquid oxygen are forbidden. Contact your airline about other oxygen equipment.", "ltsa",
     syn="oxygen, liquid oxygen, oxygen cylinder, oxygen tank, portable oxygen")

# ---------- Weapons and self-defence ----------
item("firearm", "Firearm", WP, "no", "cond",
     "Firearms may not travel as ordinary checked baggage. Declare the firearm at check-in and hand it over at the Firearm Desk. Firearms found in checked baggage cause that bag to be rejected. SAA's page does not set out permit rules, so check with your airline.",
     "saafirearms",
     syn="gun, firearm, pistol, handgun, revolver, rifle, shotgun, hunting rifle, air rifle, pellet gun, bb gun, sidearm",
     brands="Glock, Beretta, Smith & Wesson, Ruger, Taurus, CZ, Walther, Sig Sauer, Remington, Winchester, Mossberg, Colt, Browning")
item("ammo", "Ammunition", WP, "no", "cond",
     "Hold only. Pack it separately from the firearm in a secure, lockable case and check it in at the Firearm Desk. SAA's limit is 5 kg per passenger.",
     "saachart saafirearms",
     syn="ammunition, ammo, bullets, rounds, cartridges, shells, shotgun shells, magazine, clip",
     brands="Federal, Hornady, Fiocchi, PMP, Sellier and Bellot")
item("pepper", "Pepper spray, mace", WP, "no", "no",
     "Disabling devices containing an irritant or incapacitating substance are prohibited on the person, in cabin and in checked bags.", "saachart saa",
     syn="pepper spray, mace, self defence spray, self-defence spray, irritant spray, OC spray, panic spray, defence spray",
     brands="Mace, SABRE, Guardian Angel")
item("teargas", "Tear gas", WP, "no", "no", "Must be handled as dangerous goods.", "saachart",
     syn="tear gas, teargas, CS gas, gas canister, riot gas")
item("stungun", "Stun gun, taser", WP, "no", "ask",
     "The SAA chart lists stun guns as checked baggage only. IATA forbids electroshock weapons that contain batteries or other dangerous goods in all baggage. Treat as forbidden unless your airline confirms in writing.",
     "saachart ltsa",
     syn="stun gun, taser, shocking device, electroshock weapon, electric shock, stun baton",
     brands="Taser, Streetwise")
item("toygun", "Toy weapon", WP, "no", "yes",
     "Checked baggage only. SAA also says toy guns are checked in at the Firearms Desk.", "saachart saa",
     syn="toy gun, toy weapon, replica, airsoft, nerf gun, water pistol, cap gun, toy sword, imitation firearm",
     brands="Nerf, Airsoft")
item("martial", "Throwing stars, brass knuckles and martial arts devices", WP, "no", "yes",
     "Checked baggage only.", "saachart",
     syn="throwing star, shuriken, ninja star, brass knuckles, knuckle duster, knuckledusters, nunchucks, nunchaku, blackjack, cosh, baton, truncheon, club, martial arts weapon")
item("sword", "Sword", WP, "no", "yes", "Checked baggage only.", "saachart",
     syn="sword, katana, sabre, rapier, ceremonial sword, fencing sword")
item("flarepistol", "Flare pistol", WP, "no", "no",
     "Not permitted in either bag on the SAA chart, though unarmed flare pistols will be allowed.", "saachart",
     syn="flare pistol, flare gun, signal pistol, marine flare, distress flare")

# ---------- Knives and tools ----------
item("knife", "Knife (pocket, kitchen, Swiss Army or multi-tool)", KT, "ask", "yes",
     "Not named individually on the SAA chart. Every bladed item the chart does name is checked baggage only, so pack knives in the hold and check with your airline before taking one in the cabin.",
     "saachart",
     syn="knife, knives, pocket knife, penknife, kitchen knife, steak knife, bread knife, chef knife, butter knife, cutlery, multi-tool, multitool, blade, sharp object, cleaver, letter opener, fruit knife, braai tongs",
     brands="Victorinox, Swiss Army, Leatherman, Opinel, Gerber, Wusthof, Zwilling, Tramontina, Okapi, Tefal")
item("huntknife", "Hunting knife", KT, "no", "yes", "Checked baggage only.", "saachart",
     syn="hunting knife, skinning knife, bowie knife, survival knife, fixed blade knife, bushcraft knife, machete, panga, bush knife",
     brands="Buck, Gerber, Ka-Bar, Morakniv")
item("kirpan", "Religious knife", KT, "no", "yes", "Checked baggage only.", "saachart",
     syn="religious knife, kirpan, ceremonial knife, ritual knife")
item("scissors", "Metal scissors with pointed tips", KT, "no", "yes",
     "Checked baggage only. FlySafair's packing page says scissors of any kind are not allowed in hand luggage. The SAA chart does not mention blunt-tipped or plastic scissors, so ask your airline about those.", "saachart safair",
     syn="scissors, shears, pair of scissors, craft scissors, nail scissors, sewing scissors, pointed scissors",
     brands="Fiskars, Singer")
item("boxcutter", "Box cutter", KT, "no", "yes", "Checked baggage only.", "saachart",
     syn="box cutter, stanley knife, utility knife, craft knife, snap-off blade, scalpel",
     brands="Stanley, X-Acto, Olfa")
item("razorblade", "Razor with a loose blade", KT, "no", "yes",
     "Razor blades that are not in a cartridge are checked baggage only. Cartridge razors are not on the chart.", "saachart",
     syn="razor, safety razor, straight razor, shaving blade, razor blade, loose blade, disposable razor",
     brands="Gillette, Wilkinson Sword")
item("handtools", "Hand tools (screwdriver, hammer, wrench, pliers, crowbar)", KT, "no", "yes",
     "Checked baggage only. This covers screwdrivers, hammers, crowbars and large heavy tools such as wrenches and pliers.", "saachart",
     syn="screwdriver, hammer, wrench, spanner, pliers, crowbar, pry bar, mallet, toolbox, tool kit, socket set, tools, hand tools",
     brands="Stanley, Bosch, DeWalt, Makita, Black+Decker, Hilti, Ryobi")
item("drill", "Portable power drill", KT, "no", "cond",
     "Checked baggage only. Battery rules still apply to the drill's lithium battery, so ask your airline how to pack it.", "saachart sacaa",
     syn="drill, power drill, cordless drill, power tool, electric drill, impact driver",
     brands="Bosch, DeWalt, Makita, Black+Decker, Hilti, Ryobi, Milwaukee")
item("corkscrew", "Corkscrew", KT, "no", "yes", "Checked baggage only.", "saachart",
     syn="corkscrew, wine opener, sommelier knife, waiter's friend")
item("axe", "Axe, ice axe or ice pick", KT, "no", "yes", "Checked baggage only.", "saachart",
     syn="axe, hatchet, tomahawk, ice axe, ice pick, camping axe, splitting axe",
     brands="Fiskars, Estwing, Petzl, Gransfors")

# ---------- Sports equipment ----------
item("golf", "Golf clubs", SP, "no", "yes", "Checked baggage only.", "saachart",
     syn="golf clubs, golf bag, golf, driver, putter, irons, wedge, golf set",
     brands="Titleist, Callaway, TaylorMade, Ping, Cobra, Srixon, Mizuno, Cleveland, Honma")
item("golfball", "Golf balls", SP, "ask", "ask",
     "SAA's restricted items page lists golf balls among items that may not be carried in hand or checked baggage. Confirm with your airline before packing any.", "saa",
     syn="golf balls, golf ball, practice balls", brands="Titleist Pro V1, Callaway Chrome Soft")
item("bat", "Cricket bat or baseball bat", SP, "no", "yes", "Checked baggage only.", "saachart",
     syn="cricket bat, baseball bat, bat, cricket, baseball, softball bat, willow",
     brands="Gray-Nicolls, Kookaburra, Gunn and Moore, Slazenger, Louisville Slugger, Easton")
item("sticks", "Hockey stick, pool cue or ski pole", SP, "no", "yes", "Checked baggage only.", "saachart",
     syn="hockey stick, pool cue, snooker cue, ski pole, ski poles, walking pole, hiking pole, lacrosse stick",
     brands="Grays, Rossignol, Atomic, Salomon, Cuetec")
item("bow", "Bow and arrows", SP, "no", "yes", "Checked baggage only.", "saachart",
     syn="bow and arrow, bows and arrows, archery, crossbow, arrows, compound bow, recurve bow",
     brands="Hoyt, Bear Archery, PSE, Mathews")
item("speargun", "Spear gun", SP, "no", "yes", "Checked baggage only.", "saachart",
     syn="spear gun, speargun, spearfishing, fishing gun, harpoon",
     brands="Cressi, Beuchat, Omer, Riffe")

# ---------- Fire and flammables ----------
item("lighter", "Lighter", FF, "yes", "no",
     "Cabin only, and subject to dangerous goods rules. Battery lighters without a safety cap or protection against accidental activation are forbidden.", "saachart saa ltsa",
     syn="lighter, cigarette lighter, cigar lighter, torch lighter, electric lighter, usb lighter, arc lighter, flint",
     brands="Zippo, Bic, Clipper, Ronson")
item("lighterfuel", "Lighter fuel and refills", FF, "no", "no", "Forbidden in all baggage.", "ltsa",
     syn="lighter fuel, lighter fluid, butane refill, refill, zippo fluid", brands="Ronson, Zippo fluid")
item("strikematch", "Strike-anywhere matches", FF, "no", "no", "Forbidden in all baggage.", "ltsa",
     syn="strike anywhere matches, strike-anywhere matches, matches, matchbox")
item("safematch", "Safety matches", FF, "ask", "ask",
     "The sources used here only name strike-anywhere matches as forbidden. Ask your airline about safety matches.", "ltsa",
     syn="safety matches, matches, matchbox, matchstick, braai matches", brands="Lion Matches, Swan Vestas")
item("flammable", "Flammable liquids, solids and gases", FF, "no", "no",
     "SAA lists flammable liquids, solids and gases as prohibited in hand and checked baggage. That includes petrol, paraffin, thinners, firelighters and gas canisters.", "saa saachart",
     syn="petrol, paraffin, methylated spirits, thinners, paint thinner, firelighters, braai firelighters, fire starter, kerosene, diesel, gas bottle, camping gas, butane canister, gas cylinder, propane, spray paint, aerosol paint, flammable",
     brands="Cadac, Campingaz, Primus, Coleman, Plascon, Dulux, Rust-Oleum")
item("extinguisher", "Fire extinguisher", FF, "no", "no", "Must be handled as dangerous goods.", "saachart",
     syn="fire extinguisher, extinguisher, fire blanket", brands="Chubb")
item("fireworks", "Fireworks and explosives", FF, "no", "no",
     "Explosives, fireworks, detonators, fuses, smoke canisters and gunpowder are prohibited in hand and checked baggage.", "saa",
     syn="fireworks, sparklers, bangers, explosives, gunpowder, dynamite, detonators, fuses, smoke canister, smoke bomb, firecrackers")
item("crackers", "Christmas crackers", FF, "no", "cond",
     "Checked baggage only: one standard packet of up to 12 commercially made crackers in original sealed packaging. Homemade crackers are forbidden.", "saa",
     syn="christmas crackers, christmas cracker, xmas crackers, bon bon, party crackers")

# ---------- Large items ----------
item("tv", "Televisions and plasma screens", LG, "no", "no", "SAA refuses these as baggage. Send them as cargo.", "saa",
     syn="tv, television, plasma, flat screen, monitor, smart tv, oled, led tv, screen",
     brands="Samsung TV, LG TV, Hisense, Sony Bravia, TCL, Panasonic")
item("carparts", "Car and motorcycle parts", LG, "no", "no", "SAA refuses these as baggage. Send them as cargo.", "saa",
     syn="car parts, motorcycle parts, engine, exhaust, gearbox, alternator, brake pads, rims, mag wheels, tyre, spares")

# ---------- Added 18 Dec 2026: more items, each with a source ----------
item("hairgas", "Gas-powered curling iron or hair styler", TO, "cond", "cond",
     "Allowed one per passenger, with the safety cover fitted over the heating element. Do not use it on board. Spare gas cartridges are not allowed in any bag.", "iata68b etihad",
     syn="cordless curling iron, gas curling iron, butane hair styler, gas hair straightener, cordless hair curler, gas curler",
     brands="Babyliss gas, Wahl gas, Conair gas, Ronson gas styler, Tresemme gas")
item("campstove", "Camping stove or fuel bottle", FF, "cond", "cond",
     "Only allowed if the fuel tank or bottle is completely drained of liquid fuel and made safe. Gas canisters and anything holding fuel are forbidden, because SAA lists flammable liquids and gases as prohibited. Ask your airline before you pack one.", "etihad saa",
     syn="camping stove, camp stove, gas stove, portable stove, fuel bottle, jetboil, trangia, cooking stove, braai gas, gas cooker, camping gas",
     brands="Primus, MSR, Jetboil, Coleman, Campmaster, Gelert, Trangia, Optimus, Snow Peak, Kovea, Gaz")
item("mobility", "Battery-powered wheelchair or mobility aid", MD, "ask", "cond",
     "IATA allows them with conditions: the battery must be protected and secured, and the airline must be told in advance. Lithium-ion mobility aids have extra rules. Contact your airline before you book.", "iata68a iatamob",
     syn="wheelchair, electric wheelchair, power chair, mobility scooter, mobility aid, motorised wheelchair, walker with battery, scooter for disabled, e-wheelchair",
     brands="Invacare, Pride Mobility, Permobil, Quickie, Drive Medical, Sunrise Medical, Ottobock, Whill")
item("pet", "Pets and other animals", EV, "ask", "ask",
     "SAA's pages differ. One says domestic flights take pets as checked baggage. Another says all animals must travel as manifested cargo. Service dogs are the exception and are carried free. Contact your airline before you book. Other countries have their own import rules.", "saaspecial saaanimals",
     syn="dog, cat, pet, puppy, kitten, animal, bird, parrot, rabbit, hamster, guinea pig, reptile, snake, lizard, tortoise, fish, service dog, guide dog, emotional support animal, pet carrier",
     brands="Labrador, German Shepherd, Boerboel, Rottweiler, Staffie, Jack Russell, Poodle, Pug, Chihuahua, Husky, Siamese, Persian cat, Budgie, African grey")
item("instrument_small", "Flute, clarinet or oboe", EV, "yes", "ask",
     "SAA lists these as hand baggage if they fit the size and weight limits. An instrument counts as your hand baggage item.", "saaspecial",
     syn="flute, clarinet, oboe, piccolo, recorder, harmonica, small instrument, woodwind, ukulele, penny whistle, saxophone case",
     brands="Yamaha flute, Buffet Crampon, Selmer, Jupiter, Pearl flute, Gemeinhardt")
item("instrument_large", "Guitar, French horn or contrabassoon", EV, "cond", "yes",
     "SAA lists these as checked or additional baggage, or you can buy an extra seat to carry one in the cabin.", "saaspecial",
     syn="guitar, acoustic guitar, electric guitar, bass guitar, french horn, contrabassoon, banjo, mandolin, cello, trumpet case, trombone, tuba, bassoon, violin, viola, keyboard, piano keyboard, drum, drums, bongo, djembe",
     brands="Fender, Gibson, Ibanez, Yamaha guitar, Taylor guitar, Martin guitar, Epiphone, Takamine, Cort, Roland keyboard, Casio keyboard, Korg, Stentor, Tama, Pearl drums")
item("doublebass", "Double bass", EV, "no", "yes",
     "SAA lists a double bass as checked or additional baggage only.", "saaspecial",
     syn="double bass, upright bass, contrabass, bass fiddle, string bass")
item("sewing", "Sewing kit, nail file, nail clippers or knitting needles", KT, "no", "yes",
     "FlySafair says these are not allowed in hand luggage but can go in checked luggage.", "safair",
     syn="sewing kit, nail file, nail clippers, nail clipper, knitting needles, knitting needle, sewing needle, crochet hook, needle and thread, pins, tweezers, manicure set, nail scissors, cuticle cutter, hair clippers",
     brands="Singer, Prym, Clover, Addi, Tweezerman, Wahl clippers, Philips clippers")
item("sanitiser", "Hand sanitiser (alcohol-based)", TO, "yes", "yes",
     "SAA allows alcohol-based hand sanitiser in reasonable quantities for your own use, in cabin and checked baggage.", "saa",
     syn="hand sanitiser, hand sanitizer, sanitiser, sanitizer, alcohol gel, hand gel, antibacterial gel, wet wipes, disinfectant wipes",
     brands="Dettol, Purell, Sanex, Handy Andy, Savlon, Domestos, Medi-Clean",
     route={"dom": ("yes", "yes", "SAA allows alcohol-based hand sanitiser in reasonable quantities for your own use, in cabin and checked baggage."),
            "intl": ("cond", "yes", "SAA allows it in reasonable quantities, but on international departures cabin containers must be 100 ml or less and fit in a clear resealable bag.")})
item("note7", "Samsung Galaxy Note 7", PH, "no", "no",
     "SAA prohibits this phone on your person, in cabin baggage, in checked baggage and as cargo.", "saarestrict",
     syn="note 7, galaxy note7, note seven, samsung note 7, recalled phone")
item("alc_over70", "Alcohol over 70%", FD, "no", "no",
     "IATA's allowed list stops at 70% alcohol by volume. Stronger drinks, such as some absinthe and overproof spirits, are not covered, so treat them as not allowed.", "iata68b",
     syn="overproof rum, absinthe, everclear, grain alcohol, pure alcohol, 95 percent alcohol, 96 percent alcohol, ethanol, methylated spirits, rubbing alcohol bottle, moonshine, pure spirit",
     brands="Everclear, Bacardi 151, Wray and Nephew overproof, Stroh 80, Sailor Jerry overproof")
item("fishing", "Fishing rod and tackle", SP, "ask", "yes",
     "IOL reports that fishing equipment is allowed when safely packed in a proper bag. Hooks, knives and lures are sharp items, so pack those in checked baggage.", "iolgifts safair",
     syn="fishing rod, fishing reel, fishing tackle, tackle box, fishing hooks, lures, fishing line, fly rod, spinning rod, landing net, harpoon",
     brands="Shimano, Daiwa, Penn, Abu Garcia, Okuma, Rapala, Sage, Fenwick, Kingfisher, Rovex")
item("sportsgear", "Tennis racket, skis, surfboard or bowling ball", SP, "ask", "yes",
     "IOL reports that golf, ski, fishing, hockey, surfing, tennis and tenpin bowling equipment is allowed when safely packed in a proper bag. Large or heavy pieces usually go in the hold. Ask your airline about size and weight limits.", "iolgifts",
     syn="tennis racket, tennis racquet, squash racket, badminton racket, skis, ski, snowboard, surfboard, bodyboard, paddle board, skateboard, bowling ball, rugby ball, football, soccer ball, basketball, netball, helmet, cycling helmet, yoga mat, dumbbell, kettlebell, skipping rope, gym equipment, boxing gloves, shin guards, scuba gear, snorkel, wetsuit",
     brands="Wilson, Head, Babolat, Prince, Yonex, Slazenger, Gilbert, Adidas ball, Nike ball, Rossignol, Burton, Billabong, Quiksilver, Rip Curl")
item("everyday", "Clothing, shoes, bags, books and everyday personal items", EV, "yes", "yes",
     "These are not named on SAA's prohibited items chart. If the item has a battery, a liquid, an aerosol or a sharp part, that part has its own rule, so search for it.", "saachart",
     syn="clothes, clothing, shirt, t-shirt, jeans, trousers, pants, shorts, dress, skirt, jacket, coat, jersey, hoodie, socks, underwear, shoes, sneakers, boots, sandals, flip flops, hat, cap, scarf, gloves, belt, bag, backpack, handbag, wallet, purse, sunglasses, glasses, spectacles, jewellery, jewelry, ring, necklace, bracelet, umbrella, book, magazine, notebook, pen, pencil, passport, towel, blanket, pillow, teddy bear, toy, soft toy, doll, lego, board game, playing cards, cards, travel pillow, eye mask, earplugs, charger cable, usb cable, adapter, plug adapter, toothbrush, hairbrush, comb, makeup bag, suitcase, luggage, laptop bag, gift, gift wrap, souvenir",
     brands="Nike, Adidas, Puma, Levi's, Zara, H&M, Woolworths clothing, Mr Price, Truworths, Edgars, Pep, Ackermans, Cotton On, Billabong clothing, Jeep, Samsonite, American Tourister, Kathmandu, The North Face, Columbia, Rayban, Oakley, Casio watch, Rolex, Fossil, Pandora")


def validate():
    ids = set()
    for it in ITEMS:
        assert it["id"] not in ids, "duplicate id " + it["id"]
        ids.add(it["id"])
        assert it["c"] in CATEGORIES, it["id"]
        assert it["s"], "no source for " + it["id"]
        for k in it["s"]:
            assert k in SOURCES, "unknown source %s in %s" % (k, it["id"])
        for st in (it["cabin"], it["hold"]):
            assert st in ("yes", "cond", "no", "ask"), it["id"]
        if it["route"]:
            assert set(it["route"]) == {"dom", "intl"}, it["id"]


def build_terms():
    terms, seen = [], set()
    def add(t, iid, kind):
        key = (re.sub(r"[^a-z0-9]+", " ", t.lower()).strip(), iid)
        if key in seen or not key[0]:
            return
        seen.add(key)
        terms.append({"t": t, "i": iid, "k": kind})
    for it in ITEMS:
        add(it["n"], it["id"], "item")
        for t in it["syn"]:
            add(t, it["id"], "synonym")
        for t in it["brands"]:
            add(t, it["id"], "brand")
    # Generated brand and product terms. First assignment of a term wins, so the hand-written items above
    # always take priority, and each term points to only one item.
    import termgen_electronics, termgen_food, termgen_misc
    ids = {it["id"] for it in ITEMS}
    taken = {k[0] for k in seen}
    for mod in (termgen_electronics, termgen_food, termgen_misc):
        for t, iid, kind in mod.terms():
            if iid not in ids:
                continue
            norm = re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()
            if not norm or norm in taken or len(norm) < 2:
                continue
            taken.add(norm)
            add(t, iid, kind)
    return terms


APP_HEAD = """<!doctype html>
<html lang="en-ZA"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="description" content="Can I pack it? Check what you can take in cabin and hold baggage on flights from South Africa. Works offline.">
<meta name="theme-color" content="#eef1f4" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0e1923" media="(prefers-color-scheme: dark)">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Can I pack it">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" type="image/png" sizes="32x32" href="icons/favicon-32.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<style>
:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px);-webkit-text-size-adjust:100%}
body{margin:0}
[hidden]{display:none!important}
button{-webkit-tap-highlight-color:transparent}
.drag{display:none}
@media (display-mode: window-controls-overlay){
  :root{padding-top:env(titlebar-area-height,33px)}
  .drag{display:flex;align-items:center;position:fixed;top:0;left:0;right:0;height:env(titlebar-area-height,33px);padding-left:max(12px,env(titlebar-area-x,0px));background:var(--bg);color:var(--muted);font:12px/1 var(--body);letter-spacing:.02em;z-index:40;-webkit-app-region:drag;app-region:drag;user-select:none}
  html .bar{top:env(titlebar-area-height,33px)}
}
.install{background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:12px 14px;margin-top:20px;font-size:14px;display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center}
.install button{font:inherit;font-size:14px;font-weight:600;padding:8px 14px;border:0;border-radius:6px;background:var(--accent);color:var(--accent-fg);cursor:pointer}
</style>
"""


ADS_CFG = json.loads((HERE / "ads_config.json").read_text()) if (HERE / "ads_config.json").exists() else {}
ADS_CLIENT = bool(ADS_CFG.get("client"))
ADS_ON = ADS_CLIENT and bool(ADS_CFG.get("slot_bottom") and ADS_CFG.get("slot_feed"))
ADS_TAG = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-%s" crossorigin="anonymous"></script>\n' % ADS_CFG.get("client", "")

ADS_CSS = """
.ad{margin:20px 0;padding:0;text-align:center;list-style:none}
.ad small{display:block;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted,#5b6b7a);margin-bottom:4px}
.ad ins{display:block;min-height:0}
.ad.off{height:0;overflow:hidden;margin:0}
.noads .ad,.noads .adsbygoogle{display:none!important}
.adfree{margin:16px 0;padding:12px 14px;border:1px solid var(--line,#d3dbe3);border-radius:8px;font-size:13.5px;line-height:1.5;background:var(--surface,#fff)}
.adfree b{display:block;margin-bottom:4px}
.adfree .af-row{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:8px}
.adfree input{flex:1 1 160px;min-width:0;padding:8px 10px;border:1px solid var(--line,#d3dbe3);border-radius:6px;font:inherit;background:var(--bg,#fff);color:inherit}
.adfree button,.adfree a.af-pay{padding:8px 12px;border:1px solid var(--accent,#0b4f8a);border-radius:6px;background:var(--accent,#0b4f8a);color:var(--accent-fg,#fff);font:inherit;font-weight:600;text-decoration:none;cursor:pointer}
.adfree button.af-apply{background:none;color:var(--accent,#0b4f8a)}
.adfree #af-msg{margin:6px 0 0;color:var(--muted,#5b6b7a)}
"""

ADS_BOTTOM = """<div class="ad off" id="ad-bottom"><small>Advertisement</small><ins class="adsbygoogle" style="display:block" data-ad-client="ca-%(client)s" data-ad-slot="%(slot_bottom)s" data-ad-format="auto" data-full-width-responsive="true"></ins></div>
"""

ADS_FREE = """<section class="adfree" id="adfree">
  <b>Remove ads for %(months)s months</b>
  <span id="af-text">%(pay_line)sIf you already paid, enter your code.</span>
  <div class="af-row">%(pay_btn)s<input id="af-code" type="text" placeholder="Your code" autocomplete="off" autocapitalize="characters" spellcheck="false" aria-label="Ad-free code"><button class="af-apply" id="af-apply" type="button">Apply</button></div>
  <p id="af-msg" role="status"></p>
</section>
"""

ADS_FREE_JS = """<script>
(function(){
  var C=%(cfg)s,KEY="noads_until",box=document.getElementById("adfree");if(!box)return;
  var msg=document.getElementById("af-msg");
  function until(){try{return +localStorage.getItem(KEY)||0}catch(e){return 0}}
  function show(){var u=until();
    if(u>Date.now()){document.documentElement.classList.add("noads");
      box.innerHTML="<b>Ads are off</b>Thank you. They stay off until "+new Date(u).toLocaleDateString(undefined,{day:"numeric",month:"long",year:"numeric"})+" on this device.";}
  }
  function hex(buf){return Array.prototype.map.call(new Uint8Array(buf),function(b){return("0"+b.toString(16)).slice(-2)}).join("")}
  document.getElementById("af-apply").addEventListener("click",function(){
    var code=document.getElementById("af-code").value.trim().toUpperCase().replace(/[^A-Z0-9]/g,"");
    if(!code){msg.textContent="Enter your code first.";return}
    if(!(window.crypto&&crypto.subtle)){msg.textContent="This browser cannot check codes. Open the site in Chrome.";return}
    crypto.subtle.digest("SHA-256",new TextEncoder().encode(code)).then(function(h){
      if(C.codes.indexOf(hex(h))>-1){
        try{localStorage.setItem(KEY,String(Date.now()+C.months*30.5*864e5))}catch(e){msg.textContent="Could not save on this device.";return}
        show();
      }else msg.textContent="That code is not valid. Check it and try again."});
  });
  show();
})();
</script>
"""

ADS_JS = """<script>
(function(){
  var C=%(cfg)s,MAX_FEED=3,EVERY=4,pool=[];
  function watch(li){
    var ins=li.querySelector("ins");
    new MutationObserver(function(){li.classList.toggle("off",ins.getAttribute("data-ad-status")!=="filled")}).observe(ins,{attributes:true,attributeFilter:["data-ad-status"]});
  }
  function mk(slot){
    var li=document.createElement("li");li.className="ad off";
    li.innerHTML='<small>Advertisement</small><ins class="adsbygoogle" style="display:block" data-ad-client="ca-'+C.client+'" data-ad-slot="'+slot+'" data-ad-format="auto" data-full-width-responsive="true"></ins>';
    watch(li);return li;
  }
  function fill(el){
    if(el._f)return;el._f=1;
    try{(window.adsbygoogle=window.adsbygoogle||[]).push({})}catch(e){}
  }
  var b=$("ad-bottom");if(b)watch(b);
  if(b)fill(b);
  var t;
  window.PackAds={place:function(list){
    var items=list.querySelectorAll("li.item");
    Array.prototype.forEach.call(list.querySelectorAll("li.ad"),function(a){a.remove()});
    if(items.length<EVERY)return;
    var n=0;
    for(var i=EVERY;i<=items.length&&n<MAX_FEED;i+=EVERY,n++){
      if(!pool[n])pool[n]=mk(C.slot_feed);
      items[i-1].after(pool[n]);
    }
    clearTimeout(t);t=setTimeout(function(){pool.slice(0,n).forEach(fill)},1200);
  }};
  window.PackAds.place($("list"));
})();
</script>
"""

INSTALL_HTML = """<section class="install" id="install" hidden>
  <span><strong>Use it at the airport.</strong> <span id="ins-txt"></span></span>
  <button id="ins-btn" type="button" hidden>Install app</button>
</section>
"""

APP_JS = """<script>
(function(){
  if("serviceWorker" in navigator){var had=!!navigator.serviceWorker.controller,rl=false;navigator.serviceWorker.addEventListener("controllerchange",function(){if(had&&!rl){rl=true;location.reload()}});window.addEventListener("load",function(){navigator.serviceWorker.register("sw.js").then(function(r){r.update()}).catch(function(){})})}
  var standalone=(window.matchMedia&&matchMedia("(display-mode: standalone)").matches)||navigator.standalone;
  if(standalone)return;
  var box=document.getElementById("install"),txt=document.getElementById("ins-txt"),btn=document.getElementById("ins-btn"),dp=null;
  var ios=/iphone|ipad|ipod/i.test(navigator.userAgent);
  txt.textContent=ios?"In Safari, tap the Share button, then Add to Home Screen. It then works without a signal.":"Add it to your home screen and it works without a signal.";
  box.hidden=false;
  window.addEventListener("beforeinstallprompt",function(e){e.preventDefault();dp=e;btn.hidden=false;txt.textContent="Install it and it works without a signal."});
  btn.addEventListener("click",function(){if(!dp)return;dp.prompt();dp.userChoice.then(function(){dp=null;btn.hidden=true})});
  window.addEventListener("appinstalled",function(){box.hidden=true});
})();
</script>
"""

SW = """/* Offline cache for Can I pack it. Version changes whenever index.html changes. */
const VERSION = "%(version)s";
const CACHE = "pack-check-" + VERSION;
const SHELL = ["./", "index.html", "manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png",
               "icons/icon-maskable-512.png", "icons/apple-touch-icon.png", "icons/favicon-32.png"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith("pack-check-") && k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  const isPage = req.mode === "navigate" || url.pathname.endsWith("/") || url.pathname.endsWith("index.html");
  if (isPage) {
    // Pages: try the network first so updates show straight away, fall back to the saved copy when offline.
    e.respondWith(
      fetch(req, { cache: "no-cache" })
        .then((res) => {
          if (res && res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => { c.put("index.html", copy.clone()); c.put(req, copy); }); }
          return res;
        })
        .catch(() => caches.match(req, { ignoreSearch: true }).then((hit) => hit || caches.match("index.html")))
    );
    return;
  }
  e.respondWith(
    caches.match(req, { ignoreSearch: true }).then((hit) => hit || fetch(req).then((res) => {
      if (res && res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); }
      return res;
    }))
  );
});
"""

MANIFEST = {
    "name": "Can I pack it",
    "short_name": "Can I pack it",
    "description": "Can I pack it? Check what you can take in cabin and hold baggage on flights from South Africa.",
    "lang": "en-ZA",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "display_override": ["window-controls-overlay", "standalone"],
    "orientation": "portrait",
    "background_color": "#eef1f4",
    "theme_color": "#0b4f8a",
    "categories": ["travel", "utilities"],
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}


DOMAIN = "canipackit.co.za"

PRIVACY = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Privacy policy - Can I pack it</title>
<style>body{font:16px/1.6 system-ui,sans-serif;max-width:42rem;margin:0 auto;padding:1.5rem 1rem;color:#1c2630;background:#eef1f4}
h1{font-size:1.6rem}h2{font-size:1.1rem;margin-top:1.6rem}a{color:#0b4f8a}</style></head><body>
<p><a href="./">&larr; Back to Can I pack it</a></p>
<h1>Privacy policy</h1>
<p>Last updated 17 December 2026.</p>
<h2>What we collect</h2>
<p>Can I pack it does not collect, store or share any personal information. There are no accounts, no sign-in and no analytics. What you type into the search box stays on your device and is never sent to us.</p>
<h2>What is stored on your device</h2>
<p>The app saves its own pages and data on your device so it works offline. This is not personal information and you can remove it by uninstalling the app or clearing site data.</p>
<h2>Third parties</h2>
<p>The app loads no third-party scripts, trackers or fonts. If the links in the Sources section are opened, those websites have their own privacy policies.</p>
<p>If you tap the link that offers a Google search, your browser opens Google in a new tab with the words you typed. That is Google\u2019s service and has its own privacy policy. Nothing is sent unless you tap the link.</p>
<h2>Advertising</h2>
<p>The app currently shows no ads. If ads are added later, this policy will be updated first to describe what the ad provider collects.</p>
<h2>Not an official list</h2>
<p>The app is an information aid and not an official list of prohibited items. Check with your airline before you travel.</p>
<h2>Contact</h2>
<p>Questions about this policy: <a href="https://github.com/TheEchoShark/Can-I-pack-it/issues">open an issue on GitHub</a>.</p>
</body></html>
"""


PRIVACY_ADS = PRIVACY.replace(
    "<p>The app currently shows no ads. If ads are added later, this policy will be updated first to describe what the ad provider collects.</p>",
    "<p>The app shows ads served by Google AdSense. Google and its partners may use cookies or similar identifiers on your device to show and measure ads and to limit how often you see the same ad. They may show ads based on your earlier visits to this and other websites. We do not receive this information and do not share anything about you with advertisers. You can manage personalised ads at <a href=\"https://adssettings.google.com\">adssettings.google.com</a> and read how Google uses data at <a href=\"https://policies.google.com/technologies/partner-sites\">policies.google.com/technologies/partner-sites</a>.</p>",
).replace("<h2>Not an official list</h2>", "<h2>Ad-free option</h2>\n<p>If you buy the ad-free option, payment is handled by our payment provider, which has its own privacy policy. We do not receive your card details. After payment you are given a code. The code and the date your ad-free period ends are stored only on your device.</p>\n<h2>Not an official list</h2>").replace("does not collect, store or share any personal information.", "does not collect, store or share any personal information itself.").replace(
    "<p>The app loads no third-party scripts, trackers or fonts. If the links",
    "<p>Apart from the ad scripts described below, the app loads no third-party scripts, trackers or fonts. If the links",
)


def build_app(page):
    """Wrap the page fragment as a standalone installable web app in ./app."""
    import hashlib
    app = HERE / "docs"
    app.mkdir(exist_ok=True)
    marker = '<div class="wrap">'
    head, body = page.split(marker, 1)
    head = re.sub(r'<meta name="claude:[^>]*>\n?', "", head)
    body = marker + body
    bottom = ADS_BOTTOM % ADS_CFG if ADS_ON else ""
    free_cfg = {"months": ADS_CFG.get("months", 6), "codes": ADS_CFG.get("codes", [])}
    pay = ADS_CFG.get("pay_url", "")
    free = ""
    if ADS_ON and (pay or free_cfg["codes"]):
        free = ADS_FREE % {"months": free_cfg["months"],
                           "pay_line": ("%s for %s months with no ads. " % (ADS_CFG.get("price_text", "$5"), free_cfg["months"])) if pay else "",
                           "pay_btn": ('<a class="af-pay" href="%s" target="_blank" rel="noopener noreferrer">Pay and get a code</a>' % pay) if pay else ""}
        bottom = free + bottom
    body = body.replace("<footer>", INSTALL_HTML + bottom + "<footer>", 1)
    body = body.rsplit("</script>", 1)
    ads_css = (ADS_TAG if ADS_CLIENT else "") + ("<style>" + ADS_CSS + "</style>\n" if ADS_ON else "")
    ads_js = ADS_JS % {"cfg": json.dumps({k: ADS_CFG[k] for k in ("client", "slot_feed")})} if ADS_ON else ""
    if free:
        ads_js += ADS_FREE_JS % {"cfg": json.dumps(free_cfg)}
    html = APP_HEAD + ads_css + head + "</head><body>\n" + '<div class="drag" aria-hidden="true">Can I pack it</div>\n' + body[0] + "</script>\n" + APP_JS + ads_js + "</body></html>\n"
    (app / "index.html").write_text(html, encoding="utf-8")
    version = hashlib.sha256(html.encode("utf-8")).hexdigest()[:10]
    (app / ".nojekyll").write_text("", encoding="utf-8")
    (app / "CNAME").write_text(DOMAIN + "\n", encoding="utf-8")
    (app / "privacy.html").write_text(PRIVACY_ADS if ADS_CLIENT else PRIVACY, encoding="utf-8")
    if ADS_CLIENT:
        (app / "ads.txt").write_text("google.com, %s, DIRECT, f08c47fec0942fa0\n" % ADS_CFG["client"], encoding="utf-8")
    elif (app / "ads.txt").exists():
        (app / "ads.txt").unlink()
    wk = app / ".well-known"
    wk.mkdir(exist_ok=True)
    if not (wk / "assetlinks.json").exists():
        (wk / "assetlinks.json").write_text("[]\n", encoding="utf-8")
    (app / "sw.js").write_text(SW % {"version": version}, encoding="utf-8")
    (app / "manifest.webmanifest").write_text(json.dumps(MANIFEST, indent=2), encoding="utf-8")
    if not (app / "icons" / "icon-512.png").exists():
        print("icons missing: run  python3 make_icons.py")
    print("site written to", app, "version", version)


def main():
    validate()
    terms = build_terms()
    items = [{k: v for k, v in it.items() if k not in ("syn", "brands")} for it in ITEMS]
    used = sorted({k for it in ITEMS for k in it["s"]})
    sources = {k: SOURCES[k] for k in used}
    data = {"SRC": sources, "CATS": CATEGORIES, "ITEMS": items, "TERMS": terms}

    (HERE / "word_matrix.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    by_id = {it["id"]: it for it in ITEMS}
    with open(HERE / "word_matrix.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["term", "kind", "item_id", "item_name", "category", "cabin", "hold", "cabin_international", "hold_international"])
        for t in terms:
            it = by_id[t["i"]]
            intl = (it["route"] or {}).get("intl", it)
            w.writerow([t["t"], t["k"], it["id"], it["n"], it["c"], it["cabin"], it["hold"], intl["cabin"], intl["hold"]])

    html = (HERE / "template.html").read_text(encoding="utf-8")
    matcher = (HERE / "matcher.js").read_text(encoding="utf-8")
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = html.replace("/*MATCHER*/", matcher).replace("/*DATA*/", "var DATA=" + blob + ";")
    (HERE / "can-i-pack-it.html").write_text(html, encoding="utf-8")
    print("items:", len(ITEMS), "terms:", len(terms), "categories:", len(CATEGORIES), "html bytes:", len(html.encode("utf-8")))
    build_app(html)


if __name__ == "__main__":
    sys.exit(main())
