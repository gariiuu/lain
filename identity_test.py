"""
IDENTITY TEST - Achievement 1
--------------------------------
Demonstrates the new identity layer with four scenarios:

  1. Assistant Agent, correct token, asks for contacts -> GRANTED
  2. Assistant Agent, correct token, asks for health -> DENIED (no permission)
  3. An IMPOSTOR claiming to be "medical_agent" but with a WRONG token
     -> REJECTED AT THE IDENTITY LEVEL (permissions are never even checked)
  4. Medical Agent, correct token, asks for health -> GRANTED

Run with:
    python identity_test.py
"""

from vault import request_access, read_log

ASSISTANT_TOKEN = "cf96a95185c42981923f70f3487bc7bf"
MEDICAL_TOKEN = "0ad0c5a68b84f8f586db012a7ebd57e4"

print("=== Scenario 1: Assistant Agent requests CONTACTS (correct token) ===")
result = request_access("assistant_agent", "contacts", ASSISTANT_TOKEN)
print(f"[OK] Granted: {result}" if result else "[X] Denied")

print("\n=== Scenario 2: Assistant Agent requests HEALTH (correct token, wrong permission) ===")
result = request_access("assistant_agent", "health", ASSISTANT_TOKEN)
print(f"[OK] Granted: {result}" if result else "[X] Denied - no permission for this field")

print("\n=== Scenario 3: IMPOSTOR claims to be 'medical_agent' with a FAKE token ===")
result = request_access("medical_agent", "health", "this-is-a-made-up-fake-token")
if result:
    print(f"[!] PROBLEM: impostor got real data: {result}")
else:
    print("[OK] Correctly rejected - invalid identity, permissions were never even checked")

print("\n=== Scenario 4: Medical Agent requests HEALTH (correct token) ===")
result = request_access("medical_agent", "health", MEDICAL_TOKEN)
print(f"[OK] Granted: {result}" if result else "[X] Denied")

print("\n\n=== FULL ACCESS LOG ===")
print(read_log())
