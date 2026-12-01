"""End-to-end pipeline test for all sample documents."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

# Bootstrap Flask + DB
from flask import Flask
app = Flask(__name__)
from database import init_db
init_db(app)

from utils.universal_extractor import UniversalExtractor
from utils.document_classifier import DocumentClassifier
from utils.validity_checker import ValidityChecker
from utils.document_summarizer import DocumentSummarizer
from utils.risk_engine import RiskEngine


def run_pipeline(filepath, doc_type_hint):
    extraction = UniversalExtractor.extract(filepath)
    text = extraction['text']
    meta = extraction['metadata']

    cls_result = DocumentClassifier.classify(text, doc_type_hint, meta)
    classified = cls_result['classified_type']
    category = cls_result['category']

    val = ValidityChecker.inspect(text, classified, meta)

    summary = DocumentSummarizer.summarize(text, classified, category, val, meta)

    risk = RiskEngine.calculate_risk(
        ocr_conf=88.0,
        tampering_data={
            'tampering_score': max(10.0, 100.0 - val.get('authenticity_score', 90.0)),
            'anomalies': []
        },
        face_data={'similarity_score': None, 'has_selfie': False, 'face_detected': False},
        expected_name='',
        extracted_fields={},
        is_duplicate=False,
    )

    # Apply new calibrated status decision from app.py fix
    val_status = val['validity_status']
    rs = risk['risk_score']
    high_flags = [f for f in val.get('findings', []) if f.get('severity') == 'HIGH']

    if val_status == 'INVALID_OR_FABRICATED' or rs >= 72.0:
        final = 'REJECTED'
    elif val_status == 'VERIFIED_VALID' and rs < 50.0 and len(high_flags) == 0:
        final = 'APPROVED'
    elif val_status == 'REQUIRES_VERIFICATION' or rs >= 50.0:
        final = 'MANUAL_REVIEW'
    else:
        final = 'APPROVED'

    cd = summary['critical_details']
    return {
        'type': classified,
        'category': category,
        'validity': val['validity_score'],
        'originality': val['originality_score'],
        'ai_prob': val['ai_probability'],
        'risk': rs,
        'status': final,
        'val_status': val_status,
        'name': cd.get('holder_name'),
        'institution': cd.get('institution'),
        'grade': cd.get('grade_performance'),
        'findings': len(val.get('findings', [])),
    }


UPLOADS = os.path.join(os.path.dirname(__file__), 'uploads')
SAMPLES = [
    (os.path.join(UPLOADS, 'sample_college_transcript.pdf'), 'College Transcript / Marksheet', 'APPROVED'),
    (os.path.join(UPLOADS, 'sample_research_paper.pdf'), 'Research Paper / Academic Publication', 'APPROVED'),
    (os.path.join(UPLOADS, 'sample_forged_certificate.pdf'), 'Degree Certificate / Diploma', 'NOT_APPROVED'),
]

PASS = "[PASS]"
FAIL = "[FAIL]"
SKIP = "[SKIP]"

print()
print('=' * 70)
print('  DocShield AI — Full E2E Pipeline Regression Test')
print('=' * 70)

test_errors = []

for path, hint, expected in SAMPLES:
    fname = os.path.basename(path)
    if not os.path.exists(path):
        print(f"{SKIP} {fname} — file missing, skipping")
        continue

    r = run_pipeline(path, hint)
    is_forged = 'forged' in fname

    if expected == 'APPROVED':
        ok = (r['status'] == 'APPROVED')
    else:
        ok = (r['status'] != 'APPROVED')

    icon = PASS if ok else FAIL
    print(f"{icon} {fname}")
    print(f"       Type     : {r['type']}")
    print(f"       Category : {r['category']}")
    print(f"       Status   : {r['status']}  (val_status={r['val_status']})")
    print(f"       Scores   : Validity={r['validity']}% | AI-Prob={r['ai_prob']}% | Risk={r['risk']}")
    print(f"       Name     : {r['name']}  |  Grade: {r['grade']}")
    print(f"       Flags    : {r['findings']} findings")
    print()

    if not ok:
        test_errors.append(f"{fname}: got status={r['status']} expected {'APPROVED' if expected=='APPROVED' else 'REJECTED/REVIEW'}")

print('=' * 70)
if test_errors:
    print(f"\n  {len(test_errors)} pipeline test(s) FAILED:")
    for e in test_errors:
        print(f"  - {e}")
    sys.exit(1)
else:
    print("\n  ALL PIPELINE TESTS PASSED!")
print('=' * 70)
