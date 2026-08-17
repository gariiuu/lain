"""
KILL SWITCH TEST - Achievement 2
------------------------------------
Demonstrates that a blocked agent is rejected immediately, even with
a perfectly valid identity and permission - the kill switch overrides
everything else.

Run with:
    python kill_switch_test.py
"""

from vault import request_access, read_log
from kill_switch import block, unblock

PERSONAL_TOKEN = "4481dec7f6038c9013b2551346909154"

print("=== Step 1: personal_agent requests contacts BEFORE being blocked ===")
result = request_access("personal_agent", "contacts", PERSONAL_TOKEN)
print(f"[OK] Granted: {result}" if result else "[X] Denied")

print("\n=== Step 2: emergency-block personal_agent ===")
block("personal_agent")

print("\n=== Step 3: personal_agent requests contacts AGAIN (same valid token) ===")
result = request_access("personal_agent", "contacts", PERSONAL_TOKEN)
if result:
    print(f"[!] PROBLEM: a blocked agent still got data: {result}")
else:
    print("[OK] Correctly rejected - the kill switch overrides a valid identity and permission")

print("\n=== Step 4: unblock personal_agent ===")
unblock("personal_agent")

print("\n=== Step 5: personal_agent requests contacts one more time ===")
result = request_access("personal_agent", "contacts", PERSONAL_TOKEN)
print(f"[OK] Granted: {result}" if result else "[X] Denied")

print("\n\n=== FULL ACCESS LOG ===")
print(read_log())
