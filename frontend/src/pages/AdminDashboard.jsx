import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import apiClient from '../api/client';

export default function AdminDashboard() {
  const { user } = useAuth();
  const [data, setData] = useState({ stats: {}, verifications: [] });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [categoryFilter, setCategoryFilter] = useState('ALL');
  const [selectedCase, setSelectedCase] = useState(null);

  // Review modal form state
  const [reviewAction, setReviewAction] = useState('APPROVED');
  const [reviewNotes, setReviewNotes] = useState('');
  const [submittingReview, setSubmittingReview] = useState(false);
  const [reviewSuccess, setReviewSuccess] = useState('');

  useEffect(() => {
    loadAdminData();
  }, []);

  const loadAdminData = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await apiClient.getAdminDashboard();
      setData(res);
    } catch (err) {
      setError(err.message || 'Failed to load compliance audit dashboard.');
    } finally {
      setLoading(false);
    }
  };

  const handleOpenReview = (item) => {
    setSelectedCase(item);
    setReviewAction(item.status === 'APPROVED' ? 'REJECTED' : 'APPROVED');
    setReviewNotes('');
    setReviewSuccess('');
  };

  const handleReviewSubmit = async (e) => {
    e.preventDefault();
    if (!reviewNotes || reviewNotes.trim().length < 5) {
      alert('Please provide a mandatory justification note of at least 5 characters.');
      return;
    }

    setSubmittingReview(true);
    try {
      await apiClient.submitAdminReview(selectedCase.id, {
        reviewer_id: user?.id,
        reviewer_name: user?.name || 'Chief Compliance Officer',
        action: reviewAction,
        notes: reviewNotes.trim()
      });

      setReviewSuccess(`Case ${selectedCase.ver_uid} successfully updated to ${reviewAction}!`);
      setTimeout(() => {
        setSelectedCase(null);
        loadAdminData();
      }, 1200);
    } catch (err) {
      alert(err.message || 'Failed to submit review decision.');
    } finally {
      setSubmittingReview(false);
    }
  };

  const verifications = data.verifications || [];
  const filteredCases = verifications.filter((item) => {
    const matchesStatus = statusFilter === 'ALL' || item.status === statusFilter;
    const matchesCategory = categoryFilter === 'ALL' || item.category === categoryFilter;
    return matchesStatus && matchesCategory;
  });

  const getStatusBadge = (status) => {
    switch (status) {
      case 'APPROVED':
        return <span className="badge-approved px-2.5 py-0.5 rounded-full text-xs font-bold">APPROVED</span>;
      case 'MANUAL_REVIEW':
        return <span className="badge-review px-2.5 py-0.5 rounded-full text-xs font-bold">PENDING REVIEW</span>;
      case 'REJECTED':
        return <span className="badge-rejected px-2.5 py-0.5 rounded-full text-xs font-bold">REJECTED</span>;
      default:
        return <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-slate-800 text-slate-300">{status}</span>;
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              Academic &amp; Credential Compliance Sentinel
            </h1>
            <span className="px-2 py-0.5 rounded text-[11px] font-mono bg-indigo-950 text-indigo-300 border border-indigo-800">
              Admin Review Queue
            </span>
          </div>
          <p className="text-sm text-slate-400">
            System-wide queue for transcript authenticity, research paper plagiarism checks, and manual compliance sign-off.
          </p>
        </div>
        <button
          onClick={loadAdminData}
          className="px-4 py-2 bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 text-xs font-bold rounded-xl transition-colors flex items-center gap-2"
        >
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
          Refresh Live Queue
        </button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4 mb-8">
        <div className="bg-slate-800/80 border border-slate-700/80 rounded-2xl p-5">
          <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1">Total Screened</div>
          <div className="text-3xl font-extrabold text-white font-mono">{data.stats?.total_verifications || 0}</div>
          <div className="text-[11px] text-slate-500 mt-1">Platform wide</div>
        </div>

        <div className="bg-slate-800/80 border border-slate-700/80 rounded-2xl p-5">
          <div className="text-[11px] font-bold uppercase tracking-wider text-amber-400 mb-1">Pending Review</div>
          <div className="text-3xl font-extrabold text-amber-400 font-mono">{data.stats?.pending_reviews || 0}</div>
          <div className="text-[11px] text-slate-500 mt-1">Awaiting compliance sign-off</div>
        </div>

        <div className="bg-slate-800/80 border border-slate-700/80 rounded-2xl p-5">
          <div className="text-[11px] font-bold uppercase tracking-wider text-rose-400 mb-1">High Risk / Forged</div>
          <div className="text-3xl font-extrabold text-rose-400 font-mono">{data.stats?.high_risk_cases || 0}</div>
          <div className="text-[11px] text-slate-500 mt-1">Risk score &gt;= 60%</div>
        </div>

        <div className="bg-slate-800/80 border border-slate-700/80 rounded-2xl p-5">
          <div className="text-[11px] font-bold uppercase tracking-wider text-emerald-400 mb-1">Cleared Cases</div>
          <div className="text-3xl font-extrabold text-emerald-400 font-mono">{data.stats?.approved_cases || 0}</div>
          <div className="text-[11px] text-slate-500 mt-1">Approved &amp; verified</div>
        </div>

        <div className="bg-slate-800/80 border border-slate-700/80 rounded-2xl p-5">
          <div className="text-[11px] font-bold uppercase tracking-wider text-cyan-400 mb-1">Approval Ratio</div>
          <div className="text-3xl font-extrabold text-cyan-400 font-mono">{data.stats?.approval_rate || 0}%</div>
          <div className="text-[11px] text-slate-500 mt-1">Overall ratio</div>
        </div>
      </div>

      {/* Filter Tabs */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-2xl p-4 mb-6 space-y-3">
        <div className="flex items-center gap-2 overflow-x-auto pb-1">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mr-1">Status:</span>
          {['ALL', 'MANUAL_REVIEW', 'APPROVED', 'REJECTED'].map((f) => (
            <button
              key={f}
              onClick={() => setStatusFilter(f)}
              className={`px-3 py-1.5 text-xs font-bold rounded-xl border transition-all ${
                statusFilter === f
                  ? 'bg-indigo-950 border-indigo-500 text-indigo-300'
                  : 'bg-slate-900/60 border-slate-700/80 text-slate-400 hover:text-slate-200'
              }`}
            >
              {f === 'MANUAL_REVIEW' ? 'PENDING MANUAL REVIEW' : f}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2 pt-2 border-t border-slate-700/60 overflow-x-auto">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mr-1">Category:</span>
          {['ALL', 'ACADEMIC', 'RESEARCH', 'GOVERNMENT_ID'].map((c) => (
            <button
              key={c}
              onClick={() => setCategoryFilter(c)}
              className={`px-2.5 py-1 text-xs font-semibold rounded-md border transition-all ${
                categoryFilter === c
                  ? 'bg-cyan-950 border-cyan-500 text-cyan-300'
                  : 'bg-slate-900/40 border-slate-700/60 text-slate-400 hover:text-slate-200'
              }`}
            >
              {c}
            </button>
          ))}
        </div>
      </div>

      {/* Submissions Table */}
      <div className="bg-slate-800/90 border border-slate-700/80 rounded-2xl overflow-hidden shadow-xl">
        {loading ? (
          <div className="py-20 text-center text-slate-400">
            <svg className="animate-spin h-7 w-7 text-indigo-400 mx-auto mb-3" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            <p className="text-xs font-semibold">Loading verification audit cases...</p>
          </div>
        ) : error ? (
          <div className="p-8 text-center text-rose-400 text-xs">
            <p className="font-semibold mb-2">Error loading dashboard</p>
            <p className="text-slate-400 mb-4">{error}</p>
            <button onClick={loadAdminData} className="px-4 py-2 bg-slate-700 text-white rounded-lg text-xs font-semibold">
              Retry
            </button>
          </div>
        ) : filteredCases.length === 0 ? (
          <div className="py-20 text-center text-slate-400">
            <p className="text-sm font-bold text-slate-300">No cases found in this category</p>
            <p className="text-xs text-slate-500 mt-1">All audit items currently processed.</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-900/80 text-slate-400 uppercase tracking-wider text-[11px] border-b border-slate-700/80">
                <tr>
                  <th className="py-3.5 px-4 font-bold">UID / Date</th>
                  <th className="py-3.5 px-4 font-bold">Applicant / User</th>
                  <th className="py-3.5 px-4 font-bold">Document &amp; First Place Info</th>
                  <th className="py-3.5 px-4 font-bold">Validity &amp; AI Probability</th>
                  <th className="py-3.5 px-4 font-bold">Status</th>
                  <th className="py-3.5 px-4 font-bold text-right">Reviewer Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700/60">
                {filteredCases.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-700/30 transition-colors">
                    <td className="py-3.5 px-4 font-mono font-semibold text-indigo-300">
                      {item.ver_uid}
                      <div className="text-[10px] text-slate-500 font-sans mt-0.5">
                        {item.created_at ? new Date(item.created_at).toLocaleString() : 'N/A'}
                      </div>
                    </td>

                    <td className="py-3.5 px-4">
                      <div className="font-semibold text-slate-100">{item.user_name}</div>
                      <div className="text-[11px] text-slate-400 font-mono">{item.user_email}</div>
                    </td>

                    <td className="py-3.5 px-4 max-w-xs">
                      <div className="font-bold text-slate-200 truncate">
                        {item.document_title || item.document_type}
                      </div>
                      <div className="text-[11px] text-cyan-400 truncate mt-0.5">
                        {item.critical_details?.institution || item.category}
                      </div>
                      <div className="text-[10px] text-slate-400 font-mono">
                        ID: {item.critical_details?.identifier || 'N/A'}
                      </div>
                    </td>

                    <td className="py-3.5 px-4">
                      <div className="space-y-0.5 text-[11px] font-mono">
                        <div>
                          <span className="text-slate-400 font-sans">Validity:</span>{' '}
                          <span className="text-emerald-400 font-bold">{item.validity_score}%</span>
                        </div>
                        <div>
                          <span className="text-slate-400 font-sans">Originality:</span>{' '}
                          <span className="text-cyan-300">{item.originality_score}%</span>
                        </div>
                        <div>
                          <span className="text-slate-400 font-sans">Risk:</span>{' '}
                          <span className={item.risk_score > 60 ? 'text-rose-400 font-bold' : 'text-slate-300'}>
                            {item.risk_score}%
                          </span>
                        </div>
                      </div>
                    </td>

                    <td className="py-3.5 px-4">{getStatusBadge(item.status)}</td>

                    <td className="py-3.5 px-4 text-right">
                      <button
                        onClick={() => handleOpenReview(item)}
                        className="px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white font-bold text-xs shadow-sm transition-colors"
                      >
                        Audit / Review
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Review Modal */}
      {selectedCase && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm animate-fadeIn">
          <div className="bg-slate-800 border border-slate-700 rounded-2xl max-w-3xl w-full max-h-[92vh] overflow-y-auto shadow-2xl">
            <div className="p-6 border-b border-slate-700/80 flex items-center justify-between sticky top-0 bg-slate-800/95 backdrop-blur-md z-10">
              <div>
                <h3 className="text-lg font-extrabold text-white">Compliance &amp; Validity Review</h3>
                <p className="text-xs text-slate-400 font-mono mt-0.5">Verification: {selectedCase.ver_uid}</p>
              </div>
              <button
                onClick={() => setSelectedCase(null)}
                className="w-8 h-8 rounded-lg bg-slate-700 hover:bg-slate-600 flex items-center justify-center text-slate-400 hover:text-white transition-colors"
              >
                ✕
              </button>
            </div>

            <div className="p-6 space-y-6">
              {reviewSuccess && (
                <div className="p-3.5 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-semibold flex items-center gap-2">
                  <span>✓</span> {reviewSuccess}
                </div>
              )}

              {/* Case Overview */}
              <div className="bg-slate-900/80 p-4 rounded-xl border border-slate-700/80 grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
                <div>
                  <span className="text-slate-500 block text-[10px] uppercase font-semibold">Applicant</span>
                  <span className="font-bold text-slate-200">{selectedCase.user_name}</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[10px] uppercase font-semibold">Category / Type</span>
                  <span className="font-bold text-slate-200">{selectedCase.document_type}</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[10px] uppercase font-semibold">Validity Score</span>
                  <span className="font-mono font-bold text-emerald-400">{selectedCase.validity_score}%</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[10px] uppercase font-semibold">Total Risk</span>
                  <span className="font-mono font-bold text-amber-400">{selectedCase.risk_score}%</span>
                </div>
              </div>

              {/* First-Place Critical Information Preview */}
              <div className="bg-slate-900/60 p-4 rounded-xl border border-slate-700/60 space-y-2">
                <span className="text-[10px] font-bold uppercase tracking-wider text-cyan-400 block">
                  First-Place Critical Information
                </span>
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div>
                    <span className="text-slate-500 block text-[10px]">Institution:</span>
                    <span className="font-semibold text-slate-200">{selectedCase.critical_details?.institution || 'N/A'}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block text-[10px]">Candidate / Subject:</span>
                    <span className="font-semibold text-slate-200">{selectedCase.critical_details?.holder_name || 'N/A'}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block text-[10px]">Identifier / Roll No:</span>
                    <span className="font-mono text-cyan-300">{selectedCase.critical_details?.identifier || 'N/A'}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block text-[10px]">Score / Performance:</span>
                    <span className="font-mono text-emerald-400">{selectedCase.critical_details?.grade_performance || 'N/A'}</span>
                  </div>
                </div>
              </div>

              {/* Executive Summary in Modal */}
              {selectedCase.executive_summary && selectedCase.executive_summary.length > 0 && (
                <div className="space-y-1.5 text-xs text-slate-300 bg-slate-900/50 p-3.5 rounded-xl border border-slate-700/50">
                  <span className="text-[10px] font-bold uppercase text-slate-400 block mb-1">Executive Summary:</span>
                  {selectedCase.executive_summary.map((p, i) => (
                    <p key={i}>{p}</p>
                  ))}
                </div>
              )}

              {/* Anomaly Flags */}
              {selectedCase.anomalies && selectedCase.anomalies.length > 0 && (
                <div className="space-y-1.5">
                  <span className="text-[10px] font-bold uppercase text-rose-400 block">Identified Anomalies:</span>
                  {selectedCase.anomalies.map((anom, i) => (
                    <div key={i} className="text-xs text-amber-300 bg-amber-500/10 border border-amber-500/20 px-3 py-1.5 rounded-lg flex items-center gap-2">
                      <span>⚠️</span>
                      <span>{anom}</span>
                    </div>
                  ))}
                </div>
              )}

              {/* Review History */}
              {selectedCase.reviews && selectedCase.reviews.length > 0 && (
                <div>
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400 mb-2">Previous Review Log</h4>
                  <div className="space-y-2">
                    {selectedCase.reviews.map((rev, i) => (
                      <div key={i} className="bg-slate-900/70 p-3 rounded-xl border border-slate-700/60 text-xs">
                        <div className="flex items-center justify-between mb-1">
                          <span className="font-bold text-indigo-300">{rev.reviewer_name}</span>
                          <span className="font-mono text-[10px] text-slate-500">{rev.created_at || 'Recent'}</span>
                        </div>
                        <div className="text-slate-300">{rev.notes}</div>
                        <div className="mt-1">
                          <span className="text-[10px] uppercase font-bold text-slate-400">Action: </span>
                          <span className="font-mono font-bold text-xs text-cyan-400">{rev.action}</span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Reviewer Action Form */}
              <form onSubmit={handleReviewSubmit} className="space-y-4 pt-2 border-t border-slate-700/80">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-300">Submit Compliance Decision</h4>

                <div>
                  <label className="block text-xs font-semibold text-slate-400 mb-1.5 uppercase">Select Determination</label>
                  <div className="grid grid-cols-3 gap-2">
                    {['APPROVED', 'MANUAL_REVIEW', 'REJECTED'].map((act) => (
                      <button
                        key={act}
                        type="button"
                        onClick={() => setReviewAction(act)}
                        className={`py-2 px-3 text-xs font-bold rounded-xl border transition-all ${
                          reviewAction === act
                            ? act === 'APPROVED'
                              ? 'bg-emerald-950 border-emerald-500 text-emerald-300'
                              : act === 'REJECTED'
                              ? 'bg-rose-950 border-rose-500 text-rose-300'
                              : 'bg-amber-950 border-amber-500 text-amber-300'
                            : 'bg-slate-900/60 border-slate-700 text-slate-400 hover:text-slate-200'
                        }`}
                      >
                        {act}
                      </button>
                    ))}
                  </div>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-400 mb-1.5 uppercase">
                    Mandatory Justification Notes *
                  </label>
                  <textarea
                    required
                    rows={3}
                    value={reviewNotes}
                    onChange={(e) => setReviewNotes(e.target.value)}
                    placeholder="Enter academic verification grounds, university confirmation or forgery findings..."
                    className="w-full bg-slate-900 border border-slate-700 rounded-xl p-3 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition-colors"
                  ></textarea>
                </div>

                <div className="flex items-center justify-end gap-3 pt-2">
                  <button
                    type="button"
                    onClick={() => setSelectedCase(null)}
                    className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white rounded-lg text-xs font-semibold transition-colors"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={submittingReview}
                    className="px-5 py-2 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-bold transition-colors shadow-lg shadow-indigo-600/30 disabled:opacity-50"
                  >
                    {submittingReview ? 'Persisting Decision...' : 'Commit Audit Review'}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
