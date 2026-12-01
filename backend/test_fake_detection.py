"""
Diagnostic: What does a fake/forged marksheet look like to our system?
Simulate different fake marksheet scenarios to find exactly what passes through.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from utils.validity_checker import ValidityChecker
from utils.risk_engine import RiskEngine

def check(label, text, doc_type="College Transcript / Marksheet", expected_name="", expected_verdict="NOT_APPROVED"):
    val = ValidityChecker.inspect(text, doc_type, {})
    risk = RiskEngine.calculate_risk(
        ocr_conf=88.0,
        tampering_data={'tampering_score': max(10.0, 100.0 - val.get('authenticity_score', 90.0)), 'anomalies': []},
        face_data={'similarity_score': None, 'has_selfie': False, 'face_detected': False},
        expected_name=expected_name,
        extracted_fields={},
        is_duplicate=False,
    )
    val_status = val['validity_status']
    rs = risk['risk_score']
    high_flags = [f for f in val.get('findings', []) if f.get('severity') == 'HIGH']

    # New app.py logic
    if val_status == 'INVALID_OR_FABRICATED' or rs >= 72.0:
        final = 'REJECTED'
    elif val_status == 'VERIFIED_VALID' and rs < 50.0 and len(high_flags) == 0:
        final = 'APPROVED'
    elif val_status == 'REQUIRES_VERIFICATION' or rs >= 50.0:
        final = 'MANUAL_REVIEW'
    else:
        final = 'APPROVED'

    correct = (final != 'APPROVED') if expected_verdict == 'NOT_APPROVED' else (final == 'APPROVED')
    icon = "[OK ]" if correct else "[BAD]"
    print(f"{icon} {label}")
    print(f"      val_status={val_status} | validity={val['validity_score']}% | ai_prob={val['ai_probability']}% | risk={rs}")
    print(f"      findings: {[(f['type'], f['severity'], f['penalty']) for f in val.get('findings',[])]}")
    print(f"      => final_status: {final}  (expected: {expected_verdict})")
    print()
    return correct

print("=" * 70)
print("  FAKE MARKSHEET DIAGNOSTIC — Finding Gaps in Detection")
print("=" * 70)
print()

results = []

# --- Scenario 1: Screenshot of real marksheet with grades edited in Paint/Photoshop ---
# (image file → goes through FraudDetector for image. For this test, text only path)
# The tampered content still has realistic text structure
results.append(check(
    "FAKE-1: Tampered marksheet (edited grades but realistic structure)",
    """MUMBAI UNIVERSITY
    SEMESTER EXAMINATION RESULTS
    Student Name: Rahul Kumar  Roll No: MU2021CS301
    Semester: 6th Semester  Year: 2023-24
    Subject                 Max  Min  Obtained
    Data Structures          100   40   99
    Operating Systems        100   40   98
    Computer Networks        100   40   99
    Database Management      100   40   97
    Total: 393/400
    CGPA: 9.8
    Result: PASS  Registrar""",
    expected_verdict="NOT_APPROVED"  # Grades inflated, but structure looks real
))

# --- Scenario 2: Fake marksheet with unrealistic CGPA on 10-point scale ---
results.append(check(
    "FAKE-2: Impossible CGPA (10.5 on 10-point scale)",
    """TECHNICAL UNIVERSITY
    Student Name: Priya Sharma  Roll No: TU2022ECE101
    CGPA: 10.5   Semester: 4
    Result: PASS""",
    expected_verdict="NOT_APPROVED"  # CGPA > 10 should be caught
))

# --- Scenario 3: Generic/template fake with no institution ---
results.append(check(
    "FAKE-3: No institution name, no roll number, generic content",
    """MARKSHEET
    Student Name: Student Name
    Subjects: Maths Physics Chemistry English
    Total Marks: 480/500
    CGPA: 9.6
    Result: PASSED""",
    expected_verdict="NOT_APPROVED"  # Very generic, no institution
))

# --- Scenario 4: Downloaded template with slightly modified text ---
results.append(check(
    "FAKE-4: Template-like structure — multiple generic entries",
    """XYZ UNIVERSITY
    Official Transcript
    Name: Amit Singh   Roll: 123456
    Semester 1: A A A A A A A A A A
    Semester 2: A+ A+ A+ A+ A+ A+ A+ A+
    CGPA: 10.0
    Issued by Controller of Examinations""",
    expected_verdict="NOT_APPROVED"  # CGPA exactly 10.0 and all A+ suspicious but not caught
))

# --- Scenario 5: Real marksheet (should be APPROVED) ---
results.append(check(
    "REAL-5: Genuine college marksheet (SHOULD be APPROVED)",
    """ANNA UNIVERSITY - CHENNAI
    SEMESTER GRADE REPORT
    Student Name: S. KARTHIKEYAN   Register No: 2020CSE0045
    Branch: B.E. Computer Science and Engineering
    Semester: V (November 2022)
    CS8501 - Theory of Computation       Grade: B+
    CS8502 - Database Management Systems  Grade: A
    CS8503 - Computer Networks            Grade: A
    CS8504 - Software Engineering         Grade: B+
    CS8591 - Computer Architecture        Grade: A
    CGPA: 7.8   SGPA: 8.1
    Controller of Examinations""",
    expected_verdict="APPROVED"
))

# --- Scenario 6: Fake with inflated marks but valid structure ---
results.append(check(
    "FAKE-6: All subjects 100/100 (suspicious perfect scores)",
    """DELHI UNIVERSITY - NORTH CAMPUS
    Student: Anjali Verma  Roll: DU2023001
    Semester 3 Results
    Mathematics: 100/100
    Physics: 100/100
    Chemistry: 100/100
    English: 100/100
    Computer Science: 100/100
    CGPA: 10.0
    PASS""",
    expected_verdict="NOT_APPROVED"  # Perfect scores suspicious
))

print("=" * 70)
passed = sum(results)
total = len(results)
print(f"  Results: {passed}/{total} scenarios correctly detected")
if passed < total:
    print(f"  {total - passed} gap(s) need fixing in validity detection.")
print("=" * 70)
