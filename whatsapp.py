"""
whatsapp.py – Send a WhatsApp message via WhatsApp Web.

Opens a pre-filled WhatsApp Web URL in the default browser.
The recipient is looked up by name in WHATSAPP_CONTACTS (config.py).
"""

import webbrowser
import urllib.parse
from config import WHATSAPP_CONTACTS
from rapidfuzz import process, fuzz
import speaker


def send_whatsapp(contact_name: str, message: str) -> bool:
    """
    Open WhatsApp Web pre-filled with `message` for `contact_name`.

    Returns True on success, False if the contact is not found.
    """
    name_lower = contact_name.strip().lower()

    # 1. Try exact match
    phone = WHATSAPP_CONTACTS.get(name_lower)

    # 2. Try fuzzy match if exact fails
    if phone is None:
        best_match, score, _ = process.extractOne(name_lower, WHATSAPP_CONTACTS.keys(), scorer=fuzz.ratio)
        if score >= 60:
            print(f"[whatsapp] Fuzzy matched '{contact_name}' -> '{best_match}' (score: {score:.1f})")
            phone = WHATSAPP_CONTACTS[best_match]
            contact_name = best_match

    if phone is None:
        print(f"[whatsapp] Contact '{contact_name}' not found.")
        return False

    speaker.speak(f"Sending WhatsApp message to {contact_name}.")
    encoded_msg = urllib.parse.quote(message)
    url = f"https://web.whatsapp.com/send?phone={phone}&text={encoded_msg}"
    print(f"[whatsapp] Opening WhatsApp Web for '{contact_name}' ({phone})…")
    webbrowser.open(url)
    return True
