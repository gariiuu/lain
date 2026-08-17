"""
PATTERN DETECTION TEST - Achievement 5
-------------------------------------------
Demonstrates that the Vault notices a PATTERN, not just single
isolated events: an agent that racks up too many failed attempts in
a short time gets blocked automatically - nobody has to be watching
in real time for it to happen.

Run with:
    python pattern_test.py
"""

from vault import request_access, read_log

FAKE_TOKEN = "not-a-real-token"

print("=== Simulating repeated failed attempts from 'medical_agent' (wrong token) ===")
for i in range(1, 5):
    result = request_access("medical_agent", "health", FAKE_TOKEN)
    status = "Granted (unexpected!)" if result else "Rejected"
    print(f"  Attempt {i}: {status}")

print("\n=== One more attempt, this time with the REAL, correct token ===")
VALID_MEDICAL_TOKEN = "0ad0c5a68b84f8f586db012a7ebd57e4"
result = request_access("medical_agent", "health", VALID_MEDICAL_TOKEN)
if result:
    print(f"[!] Still got through: {result}")
else:
    print("[OK] Denied - the agent is now auto-blocked from the pattern above, even with a correct token")

print("\n\n=== FULL ACCESS LOG ===")
print(read_log())
