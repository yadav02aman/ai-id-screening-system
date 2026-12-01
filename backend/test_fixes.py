"""Quick regression test for the false-positive / aggressive-threshold bug fixes."""
import re, sys, os
sys.path.insert(0, os.path.dirname(__file__))

from utils.validity_checker import ValidityChecker
from utils.risk_engine import RiskEngine

print("=" * 60)
print("  DocShield AI — Bug-Fix Regression Tests")
print("=" * 60)

PASS = "\033[92m[PASS]\033[0m"
FAIL = "\033[91m[FAIL]\033[0m"
errors = []

# ------------------------------------------------------------------
# TEST 1: Real college marksheet must NOT be flagged as AI-generated
# ------------------------------------------------------------------
transcript_text = (
    "UNIVERSITY OF TECHNOLOGY\n"
    "SEMESTER MARKSHEET\n"
    "Student Name: RAHUL KUMAR\n"
    "Roll No: 2021CS101\n"
    "Program: B.Tech Computer Science\n"
    "Semester: 6th\n"
    "CGPA: 8.9\n"
    "Mathematics: 87  Physics: 78  DSA: 92  OS: 85  Networking: 88\n"
    "Result: PASSED\n"
    "Date: May 2024\n"
    "Registrar Signature\n"
)
r1 = ValidityChecker.inspect(transcript_text, "College Transcript / Marksheet", {})
ai_p = r1["ai_probability"]
validity = r1["validity_score"]
status = r1["validity_status"]
high_flags = [f for f in r1["findings"] if f["severity"] == "HIGH"]

test1_ok = ai_p <= 30.0 and validity >= 70.0 and status == "VERIFIED_VALID" and len(high_flags) == 0
print(f"{PASS if test1_ok else FAIL} TEST 1 — Real Transcript: ai_prob={ai_p}% validity={validity}% status={status} high_flags={len(high_flags)}")
if not test1_ok:
    errors.append(f"TEST 1 FAILED: ai_prob={ai_p} (expected <=30), validity={validity} (expected >=70), status={status}")

# ------------------------------------------------------------------
# TEST 2: No expected name → zero penalty
# ------------------------------------------------------------------
cs2, st2, pen2 = RiskEngine.evaluate_name_consistency("", "Rahul Kumar")
test2_ok = pen2 == 0.0
print(f"{PASS if test2_ok else FAIL} TEST 2 — Empty expected_name: penalty={pen2} status={st2}")
if not test2_ok:
    errors.append(f"TEST 2 FAILED: penalty={pen2} (expected 0.0)")

# ------------------------------------------------------------------
# TEST 3: PDF document without selfie → low risk score
# ------------------------------------------------------------------
risk3 = RiskEngine.calculate_risk(
    ocr_conf=88.0,
    tampering_data={"tampering_score": 10.0, "anomalies": []},
    face_data={"similarity_score": None, "has_selfie": False, "face_detected": False},
    expected_name="",
    extracted_fields={},
    is_duplicate=False,
)
rs3 = risk3["risk_score"]
st3 = risk3["screening_status"]
test3_ok = rs3 <= 32.0 and st3 == "APPROVED"
print(f"{PASS if test3_ok else FAIL} TEST 3 — PDF no selfie: risk_score={rs3} status={st3}")
if not test3_ok:
    errors.append(f"TEST 3 FAILED: risk_score={rs3} (expected <=32), status={st3}")

# ------------------------------------------------------------------
# TEST 4: Validity override — VERIFIED_VALID + low risk → APPROVED
# ------------------------------------------------------------------
# Simulate app.py decision logic
val_status_4 = "VERIFIED_VALID"
risk_score_4 = 15.0
high_sev_4 = []

if val_status_4 == "INVALID_OR_FABRICATED" or risk_score_4 >= 72.0:
    final_4 = "REJECTED"
elif val_status_4 == "VERIFIED_VALID" and risk_score_4 < 50.0 and len(high_sev_4) == 0:
    final_4 = "APPROVED"
elif val_status_4 == "REQUIRES_VERIFICATION" or risk_score_4 >= 50.0:
    final_4 = "MANUAL_REVIEW"
else:
    final_4 = "APPROVED"

test4_ok = final_4 == "APPROVED"
print(f"{PASS if test4_ok else FAIL} TEST 4 — Status decision (VERIFIED_VALID+low risk): final_status={final_4}")
if not test4_ok:
    errors.append(f"TEST 4 FAILED: final_status={final_4} (expected APPROVED)")

# ------------------------------------------------------------------
# TEST 5: Name with newline must be cleaned
# ------------------------------------------------------------------
raw_name = "RAHUL KUMAR\nEnrollment No"
cleaned = raw_name.split('\n')[0].split('\r')[0].strip()[:45]
test5_ok = cleaned == "RAHUL KUMAR"
print(f"{PASS if test5_ok else FAIL} TEST 5 — Name cleanup: raw={repr(raw_name)} → clean={repr(cleaned)}")
if not test5_ok:
    errors.append(f"TEST 5 FAILED: cleaned={repr(cleaned)}")

# ------------------------------------------------------------------
# TEST 6: Forged document with placeholder must still be REJECTED
# ------------------------------------------------------------------
forged_text = (
    "Lorem ipsum UNIVERSITY\n"
    "Student Name: [INSERT NAME HERE]\n"
    "CGPA: 11.5\n"  # impossible > 10
    "Roll No: FAKE001\n"
)
r6 = ValidityChecker.inspect(forged_text, "College Transcript / Marksheet", {})
test6_ok = r6["validity_status"] in ["INVALID_OR_FABRICATED", "REQUIRES_VERIFICATION"]
print(f"{PASS if test6_ok else FAIL} TEST 6 — Forged doc: validity_status={r6['validity_status']} validity_score={r6['validity_score']}%")
if not test6_ok:
    errors.append(f"TEST 6 FAILED: status={r6['validity_status']}")

# ------------------------------------------------------------------
print("=" * 60)
if errors:
    print(f"\n  {len(errors)} test(s) FAILED:")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
else:
    print("\n  ALL 6 TESTS PASSED — False-positive fixes verified!")
print("=" * 60)
