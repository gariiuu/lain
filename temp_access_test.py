"""
TEMPORARY ACCESS TEST - Achievement 6
------------------------------------------
Demonstrates permission that expires on its own:

  1. personal_agent asks for 'health' -> DENIED (no permanent permission)
  2. Grant personal_agent temporary access to 'health' for a few seconds
  3. personal_agent asks again -> GRANTED (temporary access)
  4. Wait for the grant to expire
  5. personal_agent asks again -> DENIED again, automatically - nobody
     had to remember to revoke anything

Run with:
    python temp_access_test.py
"""

import time
from vault import request_access, read_log
from grant_temp_access import grant

PERSONAL_TOKEN = "4481dec7f6038c9013b2551346909154"

print("=== Step 1: personal_agent requests HEALTH (no permission at all) ===")
result = request_access("personal_agent", "health", PERSONAL_TOKEN)
print(f"[OK] Granted: {result}" if result else "[X] Denied")

print("\n=== Step 2: grant a ~3-second temporary access to 'health' ===")
grant("personal_agent", "health", minutes=0.05)

print("\n=== Step 3: personal_agent requests HEALTH again (within the window) ===")
result = request_access("personal_agent", "health", PERSONAL_TOKEN)
print(f"[OK] Granted: {result}" if result else "[X] Denied")

print("\n=== Step 4: waiting 4 seconds for the grant to expire... ===")
time.sleep(4)

print("\n=== Step 5: personal_agent requests HEALTH again (after expiration) ===")
result = request_access("personal_agent", "health", PERSONAL_TOKEN)
if result:
    print(f"[!] PROBLEM: access granted after it should have expired: {result}")
else:
    print("[OK] Correctly denied - the temporary grant expired on its own")

print("\n\n=== FULL ACCESS LOG ===")
print(read_log())
