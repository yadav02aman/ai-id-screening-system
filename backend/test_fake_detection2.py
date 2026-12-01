"""
Fake marksheet detection diagnostic — direct imports, no package __init__ involved.
"""
import sys, os

backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)
sys.path.insert(0, os.path.join(backend_dir, "utils"))

# Import directly from file paths to avoid __init__.py pulling in cv2
import importlib.util

def load_module(name, filepath):
    spec = importlib.util.spec_from_file_location(name, filepath)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod

vc_mod = load_module("validity_checker", os.path.join(backend_dir, "utils", "validity_checker.py"))
re_mod = load_module("risk_engine", os.path.join(backend_dir, "utils", "risk_engine.py"))

ValidityChecker = vc_mod.ValidityChecker
RiskEngine = re_mod.RiskEngine


def check(label, text, doc_type="College Transcript / Marksheet", expected_name="", expected_verdict="NOT_APPROVED"):
    val = ValidityChecker.inspect(text, doc_type, {})
    risk = RiskEngine.calculate_risk(
        ocr_conf=88.0,
        tampering_data={"tampering_score": max(10.0, 100.0 - val.get("authenticity_score", 90.0)), "anomalies": []},
        face_data={"similarity_score": None, "has_selfie": False, "face_detected": False},
        expected_name=expected_name,
        extracted_fields={},
        is_duplicate=False,
    )
    val_status = val["validity_status"]
    rs = risk["risk_score"]
    high_flags = [f for f in val.get("findings", []) if f.get("severity") == "HIGH"]

    if val_status == "INVALID_OR_FABRICATED" or rs >= 72.0:
        final = "REJECTED"
    elif val_status == "VERIFIED_VALID" and rs < 50.0 and len(high_flags) == 0:
        final = "APPROVED"
    elif val_status == "REQUIRES_VERIFICATION" or rs >= 50.0:
        final = "MANUAL_REVIEW"
    else:
        final = "APPROVED"

    correct = (final != "APPROVED") if expected_verdict == "NOT_APPROVED" else (final == "APPROVED")
    icon = "[OK ]" if correct else "[BAD]"
    findings_summary = [(f["type"], f["severity"], f.get("penalty", 0)) for f in val.get("findings", [])]
    print(f"{icon} {label}")
    print(f"      val_status={val_status} | validity={val['validity_score']}% | ai_prob={val['ai_probability']}% | risk={rs}")
    print(f"      findings: {findings_summary}")
    print(f"      => final_status: {final}  (expected: {expected_verdict})")
    print()
    return correct


print("=" * 70)
print("  FAKE MARKSHEET DETECTION DIAGNOSTIC")
print("=" * 70)
print()

results = []

results.append(check(
    "FAKE-1: Inflated marks (4+ subjects >= 95/100, avg ~97)",
    """MUMBAI UNIVERSITY
    SEMESTER EXAMINATION RESULTS
    Student Name: Rahul Kumar  Roll No: MU2021CS301
    Semester: 6
    Data Structures: 99/100  Operating Systems: 98/100
    Computer Networks: 97/100  Database Management: 97/100
    Total: 391/400  CGPA: 9.8  Result: PASS  Registrar""",
    expected_verdict="NOT_APPROVED"
))

results.append(check(
    "FAKE-2: Impossible CGPA (10.5)",
    """TECHNICAL UNIVERSITY
    Student Name: Priya Sharma  Roll No: TU2022ECE101
    CGPA: 10.5   Semester: 4  Result: PASS""",
    expected_verdict="NOT_APPROVED"
))

results.append(check(
    "FAKE-3: No institution, no roll number, generic content",
    """MARKSHEET
    Student Name: Student Name
    Subjects: Maths Physics Chemistry English
    Total Marks: 480/500  CGPA: 9.6  Result: PASSED""",
    expected_verdict="NOT_APPROVED"
))

results.append(check(
    "FAKE-4: Perfect CGPA 10.0 + 5 near-perfect scores",
    """XYZ UNIVERSITY
    Name: Amit Singh   Roll: 123456  Semester 2
    Mathematics: 100/100  Physics: 99/100  Chemistry: 98/100
    English: 99/100  CS: 100/100
    CGPA: 10.0  Controller of Examinations""",
    expected_verdict="NOT_APPROVED"
))

results.append(check(
    "REAL-5: Genuine marksheet with realistic grades (should be APPROVED)",
    """ANNA UNIVERSITY - CHENNAI
    SEMESTER GRADE REPORT
    Student Name: S. KARTHIKEYAN   Register No: 2020CSE0045
    Branch: B.E. Computer Science and Engineering  Semester: V
    CS8501 - Theory of Computation       Grade: B+
    CS8502 - Database Management Systems  Grade: A
    CS8503 - Computer Networks            Grade: A
    CS8504 - Software Engineering         Grade: B+
    CGPA: 7.8   SGPA: 8.1
    Controller of Examinations""",
    expected_verdict="APPROVED"
))

results.append(check(
    "FAKE-6: All 100/100 scores",
    """DELHI UNIVERSITY
    Student: Anjali Verma  Roll: DU2023001  Semester 3
    Mathematics: 100/100  Physics: 100/100
    Chemistry: 100/100  English: 100/100  CS: 100/100
    CGPA: 10.0  PASS""",
    expected_verdict="NOT_APPROVED"
))

results.append(check(
    "REAL-7: Moderate scores, no CGPA line (should be APPROVED)",
    """RAJASTHAN TECHNICAL UNIVERSITY
    Examination Result Sheet  Enrollment No: 19BTECH40123  Semester: IV
    Engineering Mathematics: 72/100  Data Structures: 65/100
    Operating Systems: 70/100  Computer Networks: 68/100
    Result: PASS   Registrar Signature""",
    expected_verdict="APPROVED"
))

results.append(check(
    "FAKE-8: Template with 'Student Name' placeholder",
    """NATIONAL UNIVERSITY
    Result: PASS  Student Name: Student Name
    Roll: 000001  CGPA: 9.9  Semester: 3""",
    expected_verdict="NOT_APPROVED"
))

print("=" * 70)
passed = sum(results)
total = len(results)
print(f"  Results: {passed}/{total} scenarios correctly detected")
if passed < total:
    print(f"  {total - passed} gap(s) remain — review output above.")
else:
    print("  ALL SCENARIOS CORRECTLY HANDLED!")
print("=" * 70)
