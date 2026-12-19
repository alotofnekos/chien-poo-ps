import re
import time
from tour_creator import supabase

PET_COOLDOWN = 10000
_last_pet = {}

PRAISE_PATTERNS = [
    r"\b(pet|pets|petting|pat|pats|patting|headpat|headpats|boop|boops|scritch|scritches)\b",
    r"\b(good|smart|cute|sweet|great|best|cutest|sweetest|greatest|awesome|amazing)\b",
    r"\b(gmeow|meowdy|gj|)\b",
    r"\bi\s*(love|luv)\b",
    r"\bthank(s| you)\b|\bty\b",
]
NEGATIVE_PATTERN = r"\b(bad|stupid|dumb|hate|worst|ugly|not|don'?t|dont|no|stinky)\b"

def to_id(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())

def is_praise(text: str) -> bool:
    t = text.lower()
    if "meow" not in t:
        return False
    if re.search(NEGATIVE_PATTERN, t):
        return False
    return any(re.search(p, t) for p in PRAISE_PATTERNS)

def record_pet(username: str):
    """Returns the new pet count, or None if on cooldown."""
    uid = to_id(username)
    now = time.time()
    if now - _last_pet.get(uid, 0) < PET_COOLDOWN:
        return None
    _last_pet[uid] = now
    res = supabase.rpc(
        "increment_pet",
        {"p_user_id": uid, "p_username": username.lstrip("+%@*#~& ")},
    ).execute()
    return res.data

def get_top_pets(limit: int = 5):
    res = (
        supabase.table("pet_tally")
        .select("username, pets")
        .order("pets", desc=True)
        .limit(limit)
        .execute()
    )
    return res.data