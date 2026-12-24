"""
Links between the core prophecies and events in the chronology.

Events are named exactly, with their year, so that similar names cannot be confused: "Fall of
Jerusalem" is the Babylonian conquest of 586 BC, not the Roman one of AD 70.

confidence is an editor's rating entered by hand. It is not calculated from anything.
"""

PROPHECY_LINKS = [
    {
        "reference": "Daniel 2:31-45",
        "event_name": "Fall of Babylon",
        "event_year": -539,
        "fulfillment_type": "COMPLETE",
        "confidence": 0.95,
        "explanation": "Babylonian Empire (head of gold) falls to Medo-Persian Empire (chest of silver)",
        "elements": ["head_gold", "chest_silver"],
    },
    {
        "reference": "Daniel 2:31-45",
        "event_name": "Decree of Cyrus",
        "event_year": -538,
        "fulfillment_type": "COMPLETE",
        "confidence": 0.9,
        "explanation": "Medo-Persian Empire establishes dominance under Cyrus",
        "elements": ["chest_silver"],
    },
    {
        "reference": "Daniel 2:31-45",
        "event_name": "Alexander the Great Conquers Persia",
        "event_year": -331,
        "fulfillment_type": "COMPLETE",
        "confidence": 0.95,
        "explanation": "Greek Empire (belly of bronze) conquers known world under Alexander",
        "elements": ["belly_bronze"],
    },
    {
        "reference": "Daniel 2:31-45",
        "event_name": "Roman Conquest of Judea",
        "event_year": -63,
        "fulfillment_type": "PARTIAL",
        "confidence": 0.85,
        "explanation": "Rome (legs of iron) takes control of Judea",
        "elements": ["legs_iron"],
    },
    {
        "reference": "Daniel 9:24-27",
        "event_name": "Ezra Returns to Jerusalem",
        "event_year": -458,
        "fulfillment_type": "COMPLETE",
        "confidence": 0.9,
        "explanation": "Ezra returns under the decree of Artaxerxes (Ezra 7), taken as the start of the 70 weeks",
        "elements": ["decree_rebuild"],
    },
    {
        "reference": "Daniel 9:24-27",
        "event_name": "Crucifixion and Resurrection",
        "event_year": 30,
        "fulfillment_type": "COMPLETE",
        "confidence": 0.95,
        "explanation": "Messiah cut off after 69 weeks (483 years from decree)",
        "elements": ["sixty_nine_sevens", "messiah_cut_off"],
    },
    {
        "reference": "Daniel 9:24-27",
        "event_name": "Destruction of Jerusalem by Rome",
        "event_year": 70,
        "fulfillment_type": "COMPLETE",
        "confidence": 0.95,
        "explanation": "City and sanctuary destroyed by Romans (people of the prince)",
        "elements": ["city_destroyed"],
    },
    {
        "reference": "Isaiah 53:1-12",
        "event_name": "Crucifixion and Resurrection",
        "event_year": 30,
        "fulfillment_type": "COMPLETE",
        "confidence": 0.98,
        "explanation": "Jesus fulfills suffering servant prophecy through crucifixion",
        "elements": ["despised_rejected", "wounded_sins", "silent_suffering", "death_burial", "justified_many"],
    },
    {
        "reference": "Jeremiah 25:8-14",
        "event_name": "Fall of Jerusalem",
        "event_year": -586,
        "fulfillment_type": "COMPLETE",
        "confidence": 0.95,
        "explanation": "Judah enters 70 years of Babylonian captivity",
        "elements": ["seventy_years"],
    },
    {
        "reference": "Jeremiah 25:8-14",
        "event_name": "Fall of Babylon",
        "event_year": -539,
        "fulfillment_type": "COMPLETE",
        "confidence": 0.95,
        "explanation": "After 70 years, Babylon falls to Medo-Persian Empire",
        "elements": ["babylon_punished", "seventy_years"],
    },
    {
        "reference": "Jeremiah 25:8-14",
        "event_name": "Decree of Cyrus",
        "event_year": -538,
        "fulfillment_type": "COMPLETE",
        "confidence": 0.9,
        "explanation": "End of 70 years captivity, Jews return to rebuild",
        "elements": ["seventy_years"],
    },
    {
        "reference": "Isaiah 44:28-45:1",
        "event_name": "Decree of Cyrus",
        "event_year": -538,
        "fulfillment_type": "COMPLETE",
        "confidence": 0.95,
        "explanation": "Cyrus, named 150 years before birth, decrees temple rebuilding",
        "elements": ["cyrus_named", "temple_rebuilt", "gods_shepherd"],
    },
]
