"""Sixty resolved historical cases for the MB-230 lab (episode 8: intelligent skill finder training data; episodes 3 and 5:
similar cases and Copilot context). Deterministic: the same 60 cases every time, 15 per skill, descriptions of more than
40 words, a resolution for each. Fictional data only. `python3 mb230_lab.py export-historical` writes
data/historical-cases.json from this module."""
from __future__ import annotations

SKILLS = ["Warranty", "Repairs", "E-bike electrical", "Orders"]

CUSTOMERS = [
    ("Contoso Retail", "Ana Costa", "the Lisbon store"),
    ("Contoso Retail", "Rui Almeida", "the Lisbon workshop"),
    ("Contoso Cycle Hire", "Marta Sousa", "the Porto fleet"),
    ("Contoso Cycle Hire", "Daniel Ferreira", "the rental workshop"),
    ("Contoso Cycle Hire", "Ines Rocha", "fleet operations"),
]

# (title, product, symptom sentence, detail sentence, resolution) per skill: 15 each.
PROBLEMS = {
    "Warranty": [
        ("Cracked weld on City 3 rear rack", "Contoso City 3", "the rear rack cracked at the left weld under a normal load", "the bike is fourteen months old and was registered on time", "Rack replaced under warranty; registration confirmed."),
        ("Frame paint bubbling near the head tube", "Contoso City 3", "the paint is bubbling around the head tube after one winter", "there is no crash damage and the frame was registered", "Frame inspected and repainted under the five-year frame warranty."),
        ("E-Bike X1 battery lost half its range", "Contoso E-Bike X1", "the battery range dropped from 80 to 40 kilometres in a year", "the battery shows 310 charge cycles in the service tool", "Battery replaced: under 500 cycles and within two years."),
        ("Warranty registration rejected for a missing date", "Contoso City 3", "the online registration refused the purchase date", "the invoice shows the date in a different format", "Registration completed by support with the invoice date."),
        ("Kids 20 crank arm came loose", "Contoso Kids 20", "the left crank arm came loose twice in two weeks", "the store tightened it each time but it loosens again", "Crank arm and bolt replaced under the component warranty."),
        ("Motor noise on a new E-Bike X1", "Contoso E-Bike X1", "the hub motor makes a grinding noise at low assistance", "the bike was delivered three weeks ago", "Motor exchanged under warranty after a workshop test."),
        ("Warranty claim for a stolen bike", "Contoso City 3", "the customer asks for a warranty replacement after a theft", "theft isn't a defect and the bike was insured privately", "Information provided: theft isn't covered; insurance contact given."),
        ("Fork creaks when braking", "Contoso City 3", "the fork creaks loudly every time the front brake is used", "the headset was adjusted once without success", "Fork crown defect confirmed; fork replaced under the frame warranty."),
        ("Third-party charger damaged the battery", "Contoso E-Bike X1", "the battery stopped working after charging with a third-party charger", "the customer bought the charger online", "Information provided: third-party chargers void the battery warranty."),
        ("Display screen cracked in the box", "Contoso E-Bike X1", "the display screen was cracked when the box was opened", "the outer box had no visible damage", "Display replaced under warranty as a manufacturing defect."),
        ("Second owner asks about warranty transfer", "Contoso City 3", "a second owner asks whether the warranty moves with the bike", "the first owner registered the bike two years ago", "Information provided: warranty stays with the frame number."),
        ("Kids 20 hub gears slip in third", "Contoso Kids 20", "the three-speed hub slips in third gear under load", "cable adjustment didn't fix the slipping", "Hub internals replaced under the component warranty."),
        ("Rusty chain after six months", "Contoso City 3", "the chain is rusty after six months of city use", "the bike is parked outside in the rain", "Information provided: chains are wear parts; care guide sent."),
        ("Battery won't lock into the frame", "Contoso E-Bike X1", "the battery doesn't lock into the frame any more", "the lock cylinder turns but the latch doesn't catch", "Latch mechanism replaced under warranty."),
        ("Proof of purchase lost", "Contoso Kids 20", "the customer lost the receipt and asks about warranty", "the bike was registered in the app at purchase", "Information provided: the app registration is accepted as proof."),
    ],
    "Repairs": [
        ("Rear hub clicks at every pedal stroke", "Contoso City 3", "the rear hub clicks at every pedal stroke", "the axle nuts felt loose to the workshop", "Axle nuts tightened to 30 Nm and freehub greased."),
        ("Brakes squeal on rainy days", "Contoso City 3", "the disc brakes squeal loudly when the roads are wet", "new pads didn't stop the noise", "Rotors cleaned with alcohol, pads sanded and bedded in."),
        ("Gears jump under load", "Contoso City 3", "the hub jumps between gears on climbs", "the yellow marks on the hub don't line up in fourth gear", "Cable tension adjusted with the barrel adjuster."),
        ("Flat tyres every week", "Contoso Kids 20", "the rear tyre goes flat every week", "the tube has a small cut on the rim side", "Rim tape replaced; tube patched; pressure set to 3 bar."),
        ("Wobbling front wheel", "Contoso City 3", "the front wheel wobbles at speed", "two spokes are loose", "Wheel trued and spokes tensioned."),
        ("Saddle won't stay at height", "Contoso City 3", "the saddle slides down during rides", "the seat clamp is only finger-tight", "Seat clamp replaced and tightened to the marked torque."),
        ("Brake lever feels spongy", "Contoso E-Bike X1", "the rear brake lever feels spongy and reaches the grip", "the bike is used daily in the rental fleet", "Hydraulic brake bled; pads checked."),
        ("Chain falls off on bumps", "Contoso Kids 20", "the chain falls off on bumpy roads", "the chain guard is bent", "Chain guard straightened and chain tension adjusted."),
        ("Pedal thread stripped", "Contoso City 3", "the right pedal pulled out of the crank arm", "the pedal was installed without grease", "Crank arm replaced; pedals greased and installed."),
        ("Headset play when braking", "Contoso City 3", "there is play in the headset when the front brake is applied", "the stem bolts are tight", "Headset adjusted and top cap preloaded."),
        ("Kickstand bolt keeps loosening", "Contoso Kids 20", "the kickstand bolt loosens after a few rides", "the bolt has no thread locker", "Bolt replaced with thread locker."),
        ("Tyres wear unevenly on rental bikes", "Contoso City 3", "the rear tyres of rental bikes wear on one side", "the bikes are parked against a kerb", "Information provided: pressure guide and rotation schedule."),
        ("Mudguard rubs on the tyre", "Contoso E-Bike X1", "the front mudguard rubs on the tyre", "the stays were bent in transport", "Mudguard stays realigned."),
        ("Grips twist on the handlebar", "Contoso Kids 20", "the grips twist on the handlebar", "the grips were washed with soap", "Grips refitted with grip glue."),
        ("Loud click from the bottom bracket", "Contoso City 3", "there is a loud click from the bottom bracket under load", "the noise started after a wet ride", "Bottom bracket cleaned, greased and torqued."),
    ],
    "E-bike electrical": [
        ("Battery won't charge after update", "Contoso E-Bike X1", "the battery shows a red LED after a firmware update", "the charger is the original Contoso charger", "Battery management system restarted; charging resumed."),
        ("Error E07 after rain", "Contoso E-Bike X1", "the display shows E07 after a rainy ride", "the motor gives no assistance", "Display connector dried and reseated; error cleared."),
        ("Assistance cuts out on hills", "Contoso E-Bike X1", "the motor assistance cuts out on steep hills", "the battery is above half charge", "Speed sensor magnet realigned; firmware updated."),
        ("Display stays blank", "Contoso E-Bike X1", "the display stays blank when the bike is switched on", "the battery LEDs show a full charge", "Display cable replaced under warranty."),
        ("Charger LED blinks red", "Contoso E-Bike X1", "the charger LED blinks red as soon as it is connected", "a second charger works with the same battery", "Charger replaced: charger fault."),
        ("Range drops in cold weather", "Contoso E-Bike X1", "the range drops by a third on cold mornings", "the bikes are stored in an unheated garage", "Information provided: store batteries indoors and charge above 10 C."),
        ("Lights flicker on the E-Bike X1", "Contoso E-Bike X1", "the front light flickers on rough roads", "the light is powered by the main battery", "Light connector secured and cable clipped."),
        ("Walk assist doesn't work", "Contoso E-Bike X1", "walk assist doesn't start when the button is held", "the rider holds the button while moving", "Information provided: walk assist starts from standstill only."),
        ("Battery key lost", "Contoso E-Bike X1", "the customer lost the battery key", "the key number is on the registration", "Replacement key ordered with the key number."),
        ("Firmware update fails at 90 percent", "Contoso E-Bike X1", "the firmware update fails at 90 percent in the app", "the phone has a weak Bluetooth signal", "Update completed with the phone next to the display."),
        ("Motor too strong in eco mode", "Contoso E-Bike X1", "the motor feels too strong in eco mode", "the support level was changed in the app", "Assistance profile reset to defaults in the app."),
        ("Fleet batteries need a health check", "Contoso E-Bike X1", "twelve fleet batteries reached four hundred cycles", "the contract includes one check per year", "Battery health check scheduled for a Monday."),
        ("Display shows the wrong speed", "Contoso E-Bike X1", "the display shows a speed 20 percent too high", "the wheel size setting was changed", "Wheel circumference corrected in the display settings."),
        ("Battery gets hot while charging", "Contoso E-Bike X1", "the battery gets hot while charging indoors", "it charges next to a radiator", "Information provided: charge away from heat sources."),
        ("Error E12 after a crash", "Contoso E-Bike X1", "the display shows E12 after a minor crash", "the rear wheel was knocked sideways", "Speed sensor replaced and realigned."),
    ],
    "Orders": [
        ("Order arrived with a bent wheel", "Contoso Kids 20", "one bike in the order arrived with a bent front wheel", "the box was crushed on one corner", "Replacement wheel sent by express delivery."),
        ("Delivery to the islands delayed", "Contoso City 3", "a delivery to Madeira is three days late", "the tracking hasn't changed for two days", "Carrier contacted; delivery confirmed for the next day."),
        ("Wrong frame size delivered", "Contoso City 3", "a size L frame arrived instead of size M", "the order confirmation says size M", "Exchange arranged with a pickup of the wrong size."),
        ("Reflector kits missing", "Contoso Kids 20", "the boxes of a delivery have no reflector kits", "twelve bikes came in the same delivery", "Twelve reflector kits sent to the store."),
        ("Invoice without frame numbers", "Contoso City 3", "the invoice doesn't list the frame numbers", "the store needs them for warranty registration", "Corrected invoice issued with frame numbers."),
        ("Fleet order needs a new delivery date", "Contoso E-Bike X1", "the fleet order needs a later delivery date", "the new depot opens two weeks late", "Delivery date moved in the order confirmation."),
        ("Duplicate order placed by mistake", "Contoso Kids 20", "the store placed the same order twice", "both orders show Received", "Duplicate order cancelled before packing."),
        ("Missing charger in the box", "Contoso E-Bike X1", "an E-Bike X1 arrived without its charger", "the accessories box was empty", "Charger sent by express delivery."),
        ("Order status stuck on Packed", "Contoso City 3", "the order status has shown Packed for five days", "the store needs the bikes for a promotion", "Warehouse confirmed shipping; tracking number sent."),
        ("Damaged box but bike looks fine", "Contoso City 3", "the box arrived torn but the bike looks fine", "the store took photos before unpacking", "Information provided: report kept on file; no action needed."),
        ("Order for kids event before the weekend", "Contoso Kids 20", "the store needs five extra bikes before a weekend event", "stock in Lisbon is low", "Bikes transferred from the Porto warehouse."),
        ("Return of an unopened bike", "Contoso City 3", "the store wants to return an unopened bike", "the bike was ordered for a cancelled sale", "Return authorised; pickup booked."),
        ("Wrong colour delivered", "Contoso Kids 20", "red bikes arrived instead of blue ones", "the order line shows blue", "Exchange arranged; blue bikes shipped."),
        ("Delivery address change", "Contoso E-Bike X1", "the fleet manager asks to change the delivery address", "the order is already packed", "Address changed with the carrier before shipping."),
        ("Missing assembly instructions", "Contoso City 3", "the boxes have no assembly instructions", "the store mechanics need the torque values", "Instructions sent as a PDF from the support site."),
    ],
}


def _sentence(s: str) -> str:
    s = s.strip()
    return s[0].upper() + s[1:] + ("" if s.endswith(".") else ".")


def historical_cases() -> list[dict]:
    """60 cases: 15 per skill, rotating customers, origins and priorities. Every description has more than 40 words."""
    cases = []
    n = 0
    for skill in SKILLS:
        for i, (title, product, symptom, detail, resolution) in enumerate(PROBLEMS[skill]):
            account, contact, place = CUSTOMERS[n % len(CUSTOMERS)]
            first = contact.split()[0]
            description = " ".join([
                _sentence(f"{contact} from {account} reports that {symptom}"),
                _sentence(f"The case concerns a {product} from {place}, and {detail}"),
                _sentence(f"{first} asks the service desk to confirm the next step and how long the fix will take"),
                _sentence("The customer can share photos and the frame number if the representative needs them"),
            ])
            cases.append({
                "key": f"h{n + 1:02d}",
                "title": title,
                "account": account,
                "contact": contact,
                "product": product,
                "subject": skill,
                "skill": skill,
                "priority": [2, 1, 2, 3][i % 4],
                "origin": [2, 1, 3][n % 3],
                "type": 2 if "Information provided" not in resolution else 1,
                "description": description,
                "resolution": resolution,
                "resolution_status": 1000 if resolution.startswith("Information provided") else 5,
            })
            n += 1
    return cases
