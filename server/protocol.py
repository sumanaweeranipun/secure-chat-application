# server/protocol.py

# Added "auth_reuse", "history", and "register" to the valid types
VALID_TYPES = {"auth", "auth_reuse", "register", "msg", "broadcast", "active_users", "history", "ack", "error"}

def is_valid_packet(pkt):
    """Validates that the incoming packet is a dictionary and has a known type."""
    return isinstance(pkt, dict) and "type" in pkt and pkt["type"] in VALID_TYPES

def create_packet(ptype, payload=None):
    """Helper to quickly assemble JSON packets."""
    if payload is None:
        payload = {}
    pkt = {"type": ptype}
    pkt.update(payload)
    return pkt
