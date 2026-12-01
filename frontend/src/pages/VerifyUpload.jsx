import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import apiClient from '../api/client';

export default function VerifyUpload() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [documentType, setDocumentType] = useState('Auto-Detect');
  const [expectedName, setExpectedName] = useState(user?.name || 'Alex Rivera');
  const [documentFile, setDocumentFile] = useState(null);
  const [selfieFile, setSelfieFile] = useState(null);

  const [docPreview, setDocPreview] = useState(null);
  const [fileDetails, setFileDetails] = useState(null);
  const [selfiePreview, setSelfiePreview] = useState(null);

  const [isProcessing, setIsProcessing] = useState(false);
  const [pipelineStep, setPipelineStep] = useState('');
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [showFullText, setShowFullText] = useState(false);

  const docInputRef = useRef(null);
  const selfieInputRef = useRef(null);

  const handleDocChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setDocumentFile(file);
      setFileDetails({
        name: file.name,
        sizeKb: Math.round(file.size / 1024),
        type: file.type || file.name.split('.').pop().toUpperCase()
      });

      if (file.type.startsWith('image/')) {
        setDocPreview(URL.createObjectURL(file));
      } else {
        setDocPreview(null);
      }
      setError('');
    }
  };

  const handleSelfieChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setSelfieFile(file);
      setSelfiePreview(URL.createObjectURL(file));
    }
  };

  // Helper to load sample files from backend
  const loadBackendSample = async (filename, docType, expName) => {
    setError('');
    try {
      const response = await fetch(`${apiClient.baseUrl}/api/uploads/${filename}`);
      if (!response.ok) {
        throw new Error(`Sample file ${filename} not found on server.`);
      }
      const blob = await response.blob();
      const file = new File([blob], filename, { type: blob.type });

      setDocumentFile(file);
      setFileDetails({
        name: filename,
        sizeKb: Math.round(file.size / 1024),
        type: filename.split('.').pop().toUpperCase()
      });

      if (file.type.startsWith('image/')) {
        setDocPreview(URL.createObjectURL(file));
      } else {
        setDocPreview(null);
      }

      setDocumentType(docType);
      setExpectedName(expName);
      setResult(null);
    } catch (err) {
      setError(`Failed to load sample: ${err.message}`);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!documentFile) {
      setError('Please select or load a document (PDF, DOCX, TXT, or Image).');
      return;
    }

    setIsProcessing(true);
    setError('');
    setResult(null);

    // Multi-phase progress messages
    setPipelineStep('Ingesting document structure & computing SHA-256 fingerprint...');
    await new Promise((r) => setTimeout(r, 450));
    setPipelineStep('Executing Universal Extractor & domain classification...');
    await new Promise((r) => setTimeout(r, 450));
    setPipelineStep('Analyzing Content Validity, academic structure & CGPA sanity...');
    await new Promise((r) => setTimeout(r, 450));
    setPipelineStep('Measuring linguistic burstiness & AI generation probability...');
    await new Promise((r) => setTimeout(r, 450));
    setPipelineStep('Synthesizing Executive Summary & extracting Critical Information in first place...');
    await new Promise((r) => setTimeout(r, 450));

    try {
      const formData = new FormData();
      formData.append('user_id', user?.id || 1);
      formData.append('document_type', documentType);
      formData.append('expected_name', expectedName);
      formData.append('document', documentFile);
      if (selfieFile) {
        formData.append('selfie', selfieFile);
      }

      const response = await apiClient.startVerification(formData);
      setResult(response);
    } catch (err) {
      setError(err.message || 'Screening pipeline encountered an error.');
    } finally {
      setIsProcessing(false);
      setPipelineStep('');
    }
  };

  const isAcademic = result?.category === 'ACADEMIC' || result?.category === 'RESEARCH';

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Title */}
      <div className="mb-8">
        <div className="flex items-center gap-2 mb-1">
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
            Universal Document Intelligence &amp; Validity Screening
          </h1>
          <span className="px-2 py-0.5 rounded text-[11px] font-mono bg-cyan-950 text-cyan-400 border border-cyan-800">
            PDF • DOCX • Academic • IDs
          </span>
        </div>
        <p className="text-sm text-slate-400">
          Upload any college transcript, research paper, study material, or government identity proof for automated
          executive summarization, authenticity verification, and originality scoring.
        </p>
      </div>

      {/* 1-Click Quick Test Bench */}
      <div className="mb-8 p-4 rounded-2xl bg-slate-800/80 border border-slate-700/80 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-cyan-400 block mb-0.5">
            Quick Test Bench (Instant 1-Click Samples)
          </span>
          <p className="text-xs text-slate-300">
            Load pre-generated test documents to evaluate automated summarization, grade sanity, and validity detection:
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => loadBackendSample('sample_college_transcript.pdf', 'College Transcript / Marksheet', 'ALEX RIVERA')}
            className="px-3 py-1.5 rounded-lg bg-emerald-950/80 hover:bg-emerald-900 border border-emerald-600/60 text-emerald-300 text-xs font-bold transition-all flex items-center gap-1.5"
          >
            <span>🎓</span> College Transcript (PDF)
          </button>
          <button
            type="button"
            onClick={() => loadBackendSample('sample_research_paper.pdf', 'Research Paper / Academic Publication', 'Elena Vance')}
            className="px-3 py-1.5 rounded-lg bg-blue-950/80 hover:bg-blue-900 border border-blue-600/60 text-blue-300 text-xs font-bold transition-all flex items-center gap-1.5"
          >
            <span>📄</span> Research Paper (PDF)
          </button>
          <button
            type="button"
            onClick={() => loadBackendSample('sample_forged_certificate.pdf', 'Degree Certificate / Diploma', 'JANE DOE')}
            className="px-3 py-1.5 rounded-lg bg-rose-950/80 hover:bg-rose-900 border border-rose-600/60 text-rose-300 text-xs font-bold transition-all flex items-center gap-1.5"
          >
            <span>⚠️</span> Forged Certificate (PDF)
          </button>
          <button
            type="button"
            onClick={() => loadBackendSample('sample_authentic_pan.jpg', 'PAN Card', 'ALEX RIVERA')}
            className="px-3 py-1.5 rounded-lg bg-amber-950/80 hover:bg-amber-900 border border-amber-600/60 text-amber-300 text-xs font-bold transition-all flex items-center gap-1.5"
          >
            <span>🪪</span> Govt PAN Card (JPG)
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        {/* Upload Form Column */}
        <div className="lg:col-span-5 space-y-6">
          <form onSubmit={handleSubmit} className="bg-slate-800/90 border border-slate-700/80 rounded-2xl p-6 shadow-xl space-y-5">
            <h2 className="text-sm font-extrabold uppercase tracking-wider text-slate-300">
              Document Input &amp; Classification
            </h2>

            {error && (
              <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-start gap-2">
                <span>⚠️</span>
                <span>{error}</span>
              </div>
            )}

            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5 uppercase tracking-wider">
                Document Category / Type
              </label>
              <select
                value={documentType}
                onChange={(e) => setDocumentType(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-xl px-3.5 py-2.5 text-xs text-slate-100 focus:outline-none focus:border-cyan-500 transition-colors"
              >
                <option value="Auto-Detect">Auto-Detect (AI Classification)</option>
                <optgroup label="Academic &amp; College Documents">
                  <option value="College Transcript / Marksheet">College Transcript / Marksheet</option>
                  <option value="Degree Certificate / Diploma">Degree Certificate / Diploma</option>
                  <option value="Research Paper / Academic Publication">Research Paper / Journal Article</option>
                  <option value="Study Material / Lecture Notes">Study Material / Lecture Notes</option>
                  <option value="Academic Assignment / Essay">Academic Assignment / Student Essay</option>
                  <option value="Course Syllabus / Curriculum Guide">Course Syllabus / Curriculum Guide</option>
                </optgroup>
                <optgroup label="Government &amp; Identity Proofs">
                  <option value="PAN Card">PAN Card (Income Tax Dept)</option>
                  <option value="Aadhaar Card">Aadhaar Card (UIDAI)</option>
                  <option value="Passport">Passport</option>
                  <option value="Driving License">Driving License</option>
                </optgroup>
                <optgroup label="Corporate &amp; General">
                  <option value="Business / Financial Report">Business / Financial Report</option>
                  <option value="Legal Contract / Agreement">Legal Contract / Agreement</option>
                  <option value="Resume / Curriculum Vitae">Resume / Curriculum Vitae</option>
                </optgroup>
              </select>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5 uppercase tracking-wider">
                Expected Name / Student / Author <span className="text-slate-500 font-normal lowercase">(optional cross-check)</span>
              </label>
              <input
                type="text"
                value={expectedName}
                onChange={(e) => setExpectedName(e.target.value)}
                placeholder="e.g. Alex Rivera"
                className="w-full bg-slate-900 border border-slate-700 rounded-xl px-3.5 py-2.5 text-xs text-slate-100 focus:outline-none focus:border-cyan-500 transition-colors"
              />
              <span className="text-[10px] text-slate-500 mt-1 block">
                Compared against extracted holder/candidate name for identity match
              </span>
            </div>

            {/* Document File Selector */}
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5 uppercase tracking-wider">
                Upload File (PDF, Word, Text, Image) *
              </label>
              <input
                ref={docInputRef}
                type="file"
                accept=".pdf,.docx,.doc,.txt,.csv,.png,.jpg,.jpeg,.webp"
                onChange={handleDocChange}
                className="hidden"
              />
              <div
                onClick={() => docInputRef.current?.click()}
                className="border-2 border-dashed border-slate-700 hover:border-cyan-500/70 rounded-xl p-4 text-center cursor-pointer bg-slate-900/60 transition-colors group"
              >
                {fileDetails ? (
                  <div className="space-y-2">
                    {docPreview ? (
                      <img src={docPreview} alt="Preview" className="max-h-36 mx-auto rounded-lg object-contain border border-slate-700" />
                    ) : (
                      <div className="w-14 h-14 rounded-2xl bg-slate-800 flex items-center justify-center mx-auto text-cyan-400 font-bold text-sm border border-slate-700">
                        {fileDetails.type}
                      </div>
                    )}
                    <span className="text-xs text-cyan-400 font-semibold block">{fileDetails.name}</span>
                    <span className="text-[10px] text-slate-400 font-mono">{fileDetails.sizeKb} KB • Click to choose another</span>
                  </div>
                ) : (
                  <div className="py-4">
                    <svg className="w-8 h-8 text-slate-500 group-hover:text-cyan-400 mx-auto mb-2 transition-colors" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                    </svg>
                    <p className="text-xs font-semibold text-slate-300">Click or drag document here</p>
                    <p className="text-[10px] text-slate-500 mt-0.5">Supports PDF, DOCX, TXT, CSV, JPG, PNG up to 32MB</p>
                  </div>
                )}
              </div>
            </div>

            {/* Optional Selfie (for IDs) */}
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5 uppercase tracking-wider">
                Live Selfie Image <span className="text-slate-500 font-normal lowercase">(only for government KYC proofs)</span>
              </label>
              <input
                ref={selfieInputRef}
                type="file"
                accept="image/*"
                onChange={handleSelfieChange}
                className="hidden"
              />
              <div
                onClick={() => selfieInputRef.current?.click()}
                className="border border-dashed border-slate-700 hover:border-slate-500 rounded-xl p-3 text-center cursor-pointer bg-slate-900/40 transition-colors"
              >
                {selfiePreview ? (
                  <div className="flex items-center gap-3">
                    <img src={selfiePreview} alt="Selfie" className="w-10 h-10 rounded-full object-cover border border-cyan-500" />
                    <div className="text-left text-xs">
                      <div className="text-slate-200 font-semibold">{selfieFile?.name}</div>
                      <div className="text-[10px] text-cyan-400">Biometric selfie loaded</div>
                    </div>
                  </div>
                ) : (
                  <p className="text-xs text-slate-400 py-1">+ Add applicant selfie for facial similarity check</p>
                )}
              </div>
            </div>

            <button
              type="submit"
              disabled={isProcessing}
              className="w-full py-3 px-4 rounded-xl font-bold text-sm text-white bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 focus:outline-none shadow-lg shadow-cyan-600/30 transition-all disabled:opacity-50 cursor-pointer flex items-center justify-center gap-2"
            >
              {isProcessing ? 'Executing Universal Screening...' : 'Analyze, Summarize & Verify'}
            </button>
          </form>
        </div>

        {/* Results / Processing Column */}
        <div className="lg:col-span-7">
          {isProcessing ? (
            <div className="bg-slate-800/90 border border-slate-700/80 rounded-2xl p-10 text-center shadow-xl flex flex-col items-center justify-center min-h-[460px]">
              <div className="relative w-20 h-20 mb-6">
                <div className="absolute inset-0 rounded-full border-4 border-slate-700"></div>
                <div className="absolute inset-0 rounded-full border-4 border-cyan-400 border-t-transparent animate-spin"></div>
                <div className="absolute inset-2 rounded-full bg-slate-900 flex items-center justify-center">
                  <svg className="w-8 h-8 text-cyan-400 animate-pulse" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                  </svg>
                </div>
              </div>
              <h3 className="text-lg font-bold text-white mb-2">Analyzing Document Intelligence</h3>
              <p className="text-xs font-mono text-cyan-400 animate-pulse max-w-sm">{pipelineStep}</p>
            </div>
          ) : result ? (
            <div className="space-y-6">
              {/* ============================================================== */}
              {/* FIRST PLACE: CRITICAL & IMPORTANT INFORMATION (HERO CARD)     */}
              {/* ============================================================== */}
              <div className="bg-gradient-to-br from-slate-800 via-slate-850 to-slate-900 border-2 border-cyan-500/40 rounded-2xl p-6 sm:p-7 shadow-2xl space-y-5">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-700/80">
                  <div>
                    <span className="text-[10px] font-bold uppercase tracking-widest text-cyan-400 block mb-1">
                      ★ PRIORITY 1: CRITICAL DETAILS (IN FIRST PLACE)
                    </span>
                    <h3 className="text-xl sm:text-2xl font-extrabold text-white">
                      {result.critical_details?.document_title || result.document_type}
                    </h3>
                    <p className="text-xs text-slate-400 font-mono mt-0.5">
                      Category: <span className="text-cyan-300 font-bold">{result.category}</span> • Type: {result.document_type}
                    </p>
                  </div>

                  <div className="text-right">
                    {result.status === 'APPROVED' ? (
                      <span className="badge-approved px-3.5 py-1 rounded-full text-xs font-extrabold">VERIFIED &amp; APPROVED</span>
                    ) : result.status === 'MANUAL_REVIEW' ? (
                      <span className="badge-review px-3.5 py-1 rounded-full text-xs font-extrabold">REVIEW REQUIRED</span>
                    ) : (
                      <span className="badge-rejected px-3.5 py-1 rounded-full text-xs font-extrabold">REJECTED / SUSPICIOUS</span>
                    )}
                  </div>
                </div>

                {/* Critical Attributes Grid */}
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
                  <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-700/80">
                    <span className="text-slate-400 block text-[10px] uppercase font-semibold">Institution / University</span>
                    <span className="font-bold text-white text-sm mt-0.5 block truncate">
                      {result.critical_details?.institution || 'N/A'}
                    </span>
                  </div>

                  <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-700/80">
                    <span className="text-slate-400 block text-[10px] uppercase font-semibold">Candidate / Student / Author</span>
                    <span className="font-bold text-cyan-300 text-sm mt-0.5 block truncate">
                      {result.critical_details?.holder_name || 'N/A'}
                    </span>
                  </div>

                  <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-700/80">
                    <span className="text-slate-400 block text-[10px] uppercase font-semibold">Identifier (Roll / ID / DOI)</span>
                    <span className="font-mono font-bold text-slate-100 text-sm mt-0.5 block truncate">
                      {result.critical_details?.identifier || 'N/A'}
                    </span>
                  </div>

                  <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-700/80">
                    <span className="text-slate-400 block text-[10px] uppercase font-semibold">Program / Degree / Topic</span>
                    <span className="font-semibold text-slate-200 text-xs mt-0.5 block truncate">
                      {result.critical_details?.program_course || result.document_type}
                    </span>
                  </div>

                  <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-700/80">
                    <span className="text-slate-400 block text-[10px] uppercase font-semibold">Grade / Score / Performance</span>
                    <span className="font-mono font-bold text-emerald-400 text-xs mt-0.5 block truncate">
                      {result.critical_details?.grade_performance || 'Verified'}
                    </span>
                  </div>

                  <div className="bg-slate-900/80 p-3 rounded-xl border border-slate-700/80">
                    <span className="text-slate-400 block text-[10px] uppercase font-semibold">Volume &amp; Reading Time</span>
                    <span className="font-mono text-slate-300 text-xs mt-0.5 block">
                      {result.critical_details?.word_count || 0} words • {result.critical_details?.reading_time || '1 min'}
                    </span>
                  </div>
                </div>

                {/* Decision Rationale */}
                <div className="bg-slate-900/60 rounded-xl p-3.5 border border-slate-700/60 text-xs text-slate-200">
                  <span className="text-[10px] font-bold uppercase tracking-wider text-cyan-400 block mb-0.5">
                    Screening Determination
                  </span>
                  {result.decision_rationale}
                </div>
              </div>

              {/* ============================================================== */}
              {/* AUTHENTICITY, VALIDITY & ORIGINALITY METRICS                    */}
              {/* ============================================================== */}
              <div className="bg-slate-800/90 border border-slate-700/80 rounded-2xl p-6 shadow-xl space-y-4">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-300">
                  Authenticity, Validity &amp; Originality Index
                </h4>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                  <div className="bg-slate-900/60 p-3.5 rounded-xl border border-slate-700/60">
                    <div className="text-[10px] text-slate-400 uppercase font-semibold">Content Validity</div>
                    <div className="text-xl font-mono font-bold text-emerald-400 mt-0.5">{result.scores.validity_score}%</div>
                    <div className="text-[10px] text-slate-500 mt-0.5">Structural &amp; grade sanity</div>
                  </div>

                  <div className="bg-slate-900/60 p-3.5 rounded-xl border border-slate-700/60">
                    <div className="text-[10px] text-slate-400 uppercase font-semibold">Originality Score</div>
                    <div className="text-xl font-mono font-bold text-cyan-400 mt-0.5">{result.scores.originality_score}%</div>
                    <div className="text-[10px] text-slate-500 mt-0.5">Lexical diversity &amp; flow</div>
                  </div>

                  <div className="bg-slate-900/60 p-3.5 rounded-xl border border-slate-700/60">
                    <div className="text-[10px] text-slate-400 uppercase font-semibold">AI Probability</div>
                    <div className={`text-xl font-mono font-bold mt-0.5 ${result.scores.ai_probability > 50 ? 'text-amber-400' : 'text-slate-300'}`}>
                      {result.scores.ai_probability}%
                    </div>
                    <div className="text-[10px] text-slate-500 mt-0.5">Synthetic text likelihood</div>
                  </div>

                  <div className="bg-slate-900/60 p-3.5 rounded-xl border border-slate-700/60">
                    <div className="text-[10px] text-slate-400 uppercase font-semibold">Digital Authenticity</div>
                    <div className="text-xl font-mono font-bold text-indigo-400 mt-0.5">{result.scores.authenticity_score}%</div>
                    <div className="text-[10px] text-slate-500 mt-0.5">Metadata &amp; tool integrity</div>
                  </div>
                </div>
              </div>

              {/* ============================================================== */}
              {/* EXECUTIVE SUMMARY & KEY TAKEAWAYS                              */}
              {/* ============================================================== */}
              <div className="bg-slate-800/90 border border-slate-700/80 rounded-2xl p-6 shadow-xl space-y-4">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-300">
                  Executive Summary &amp; Key Highlights
                </h4>

                <div className="space-y-2.5 text-xs text-slate-200 bg-slate-900/60 p-4 rounded-xl border border-slate-700/60">
                  {result.executive_summary && result.executive_summary.map((para, i) => (
                    <p key={i} className="leading-relaxed">{para}</p>
                  ))}
                </div>

                {result.key_takeaways && result.key_takeaways.length > 0 && (
                  <div className="space-y-1.5 pt-1">
                    <span className="text-[11px] font-bold uppercase tracking-wider text-cyan-400 block">
                      Core Document Takeaways:
                    </span>
                    <ul className="space-y-1 text-xs text-slate-300">
                      {result.key_takeaways.map((point, i) => (
                        <li key={i} className="flex items-start gap-2">
                          <span className="text-cyan-400 font-bold">•</span>
                          <span>{point}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>

              {/* Forensic Anomalies if any */}
              {result.anomalies && result.anomalies.length > 0 && (
                <div className="bg-slate-800/90 border border-slate-700/80 rounded-2xl p-5 shadow-xl">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">
                    Forensic Anomaly &amp; Content Flags
                  </h4>
                  <div className="space-y-1.5">
                    {result.anomalies.map((anom, i) => (
                      <div key={i} className="text-xs text-amber-300 bg-amber-500/10 border border-amber-500/20 px-3 py-2 rounded-lg flex items-center gap-2">
                        <span>⚠️</span>
                        <span>{anom}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Action Buttons & Full Text Toggle */}
              <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => setResult(null)}
                    className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white rounded-lg text-xs font-semibold transition-colors"
                  >
                    Screen Another Document
                  </button>
                  {result.sections && result.sections.length > 0 && (
                    <button
                      type="button"
                      onClick={() => setShowFullText(!showFullText)}
                      className="px-4 py-2 bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 rounded-lg text-xs font-semibold transition-colors"
                    >
                      {showFullText ? 'Hide Sections' : 'Inspect Sections & Structure'}
                    </button>
                  )}
                </div>

                <button
                  type="button"
                  onClick={() => navigate('/dashboard')}
                  className="px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-white rounded-lg text-xs font-semibold transition-colors"
                >
                  View in History Dashboard →
                </button>
              </div>

              {/* Sections & Extracted Text Drawer */}
              {showFullText && result.sections && (
                <div className="bg-slate-900/90 border border-slate-700 rounded-2xl p-5 space-y-3">
                  <h5 className="text-xs font-bold uppercase tracking-wider text-cyan-400">
                    Extracted Structural Sections ({result.sections.length} parts)
                  </h5>
                  <div className="space-y-2 max-h-80 overflow-y-auto pr-2">
                    {result.sections.map((sec, i) => (
                      <div key={i} className="p-3 bg-slate-800/80 rounded-xl border border-slate-700/60">
                        <div className="text-xs font-bold text-slate-200 mb-1">{sec.title}</div>
                        <div className="text-xs text-slate-400 font-mono whitespace-pre-wrap max-h-32 overflow-y-auto">
                          {sec.content}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="bg-slate-800/60 border border-dashed border-slate-700 rounded-2xl p-12 text-center min-h-[460px] flex flex-col items-center justify-center">
              <div className="w-16 h-16 rounded-2xl bg-slate-800 flex items-center justify-center text-slate-500 mb-4 border border-slate-700">
                <svg className="w-8 h-8 text-cyan-400/80" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
              <h3 className="text-base font-bold text-slate-300 mb-1">Ready for Multi-Modal Screening</h3>
              <p className="text-xs text-slate-500 max-w-sm mb-4">
                Upload a college transcript, research paper, study material, or government ID to inspect content validity,
                executive summaries, and originality.
              </p>
              <div className="flex items-center gap-2 text-[11px] text-slate-400 bg-slate-900/60 px-3 py-1.5 rounded-lg border border-slate-700/60">
                <span>💡 Tip:</span> Try clicking <strong>College Transcript (PDF)</strong> in the quick test bench above!
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
