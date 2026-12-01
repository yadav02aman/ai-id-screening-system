import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import apiClient from '../api/client';

export default function Dashboard() {
  const { user } = useAuth();
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [categoryFilter, setCategoryFilter] = useState('ALL');
  const [selectedCase, setSelectedCase] = useState(null);

  useEffect(() => {
    loadHistory();
  }, [user]);

  const loadHistory = async () => {
    if (!user) return;
    setLoading(true);
    setError('');
    try {
      const res = await apiClient.getUserHistory(user.id);
      setHistory(res.history || []);
    } catch (err) {
      setError(err.message || 'Failed to fetch verification history.');
    } finally {
      setLoading(false);
    }
  };

  // Metrics
  const totalCount = history.length;
  const approvedCount = history.filter((h) => h.status === 'APPROVED').length;
  const reviewCount = history.filter((h) => h.status === 'MANUAL_REVIEW').length;
  const rejectedCount = history.filter((h) => h.status === 'REJECTED').length;
  const academicCount = history.filter((h) => h.category === 'ACADEMIC' || h.category === 'RESEARCH').length;

  // Filtered
  const filteredHistory = history.filter((item) => {
    const matchesStatus = statusFilter === 'ALL' || item.status === statusFilter;
    const matchesCategory = categoryFilter === 'ALL' || item.category === categoryFilter;
    const searchLower = searchTerm.toLowerCase();
    const matchesSearch =
      item.ver_uid.toLowerCase().includes(searchLower) ||
      item.document_type.toLowerCase().includes(searchLower) ||
      (item.document_title && item.document_title.toLowerCase().includes(searchLower)) ||
      (item.critical_details?.holder_name && item.critical_details.holder_name.toLowerCase().includes(searchLower)) ||
      (item.critical_details?.institution && item.critical_details.institution.toLowerCase().includes(searchLower)) ||
      (item.critical_details?.identifier && item.critical_details.identifier.toLowerCase().includes(searchLower));
    return matchesStatus && matchesCategory && matchesSearch;
  });

  const getStatusBadge = (status) => {
    switch (status) {
      case 'APPROVED':
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-bold badge-approved">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400"></span>
            APPROVED
          </span>
        );
      case 'MANUAL_REVIEW':
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-bold badge-review">
            <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-pulse"></span>
            REVIEW REQUIRED
          </span>
        );
      case 'REJECTED':
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-bold badge-rejected">
            <span className="w-1.5 h-1.5 rounded-full bg-rose-500"></span>
            REJECTED
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-slate-800 text-slate-300">
            {status}
          </span>
        );
    }
  };

  const getCategoryBadge = (cat) => {
    switch (cat) {
      case 'ACADEMIC':
      case 'RESEARCH':
        return <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-cyan-950 text-cyan-400 border border-cyan-800">ACADEMIC</span>;
      case 'GOVERNMENT_ID':
        return <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-950 text-amber-400 border border-amber-800">GOVT ID</span>;
      default:
        return <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-800 text-slate-400 border border-slate-700">GENERAL</span>;
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">Document Screening Dashboard</h1>
            <span className="px-2 py-0.5 rounded text-[11px] font-mono bg-cyan-950 text-cyan-400 border border-cyan-800">
              Intelligence Queue
            </span>
          </div>
          <p className="text-sm text-slate-400">
            Applicant submissions across college transcripts, research publications, and identity proofs.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={loadHistory}
            className="p-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-300 transition-colors"
            title="Refresh records"
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
          </button>
          <Link
            to="/verify"
            className="px-4 py-2.5 rounded-xl font-bold text-sm text-white bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 shadow-lg shadow-cyan-600/30 flex items-center gap-2 transition-all"
          >
            <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M12 4v16m8-8H4" />
            </svg>
            Screen New Document
          </Link>
        </div>
      </div>

      {/* Metrics Row */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4 mb-8">
        <div className="bg-slate-800/80 border border-slate-700/80 rounded-2xl p-5">
          <div className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">Total Submissions</div>
          <div className="text-3xl font-extrabold text-white font-mono">{totalCount}</div>
          <div className="text-[11px] text-slate-500 mt-1">Multi-format items</div>
        </div>

        <div className="bg-slate-800/80 border border-slate-700/80 rounded-2xl p-5">
          <div className="text-xs font-semibold uppercase tracking-wider text-cyan-400 mb-1">Academic Material</div>
          <div className="text-3xl font-extrabold text-cyan-400 font-mono">{academicCount}</div>
          <div className="text-[11px] text-slate-500 mt-1">Transcripts &amp; papers</div>
        </div>

        <div className="bg-slate-800/80 border border-slate-700/80 rounded-2xl p-5">
          <div className="text-xs font-semibold uppercase tracking-wider text-emerald-400 mb-1">Cleared / Approved</div>
          <div className="text-3xl font-extrabold text-emerald-400 font-mono">{approvedCount}</div>
          <div className="text-[11px] text-slate-500 mt-1">Passed validity checks</div>
        </div>

        <div className="bg-slate-800/80 border border-slate-700/80 rounded-2xl p-5">
          <div className="text-xs font-semibold uppercase tracking-wider text-amber-400 mb-1">Review Required</div>
          <div className="text-3xl font-extrabold text-amber-400 font-mono">{reviewCount}</div>
          <div className="text-[11px] text-slate-500 mt-1">Officer audit queue</div>
        </div>

        <div className="bg-slate-800/80 border border-slate-700/80 rounded-2xl p-5">
          <div className="text-xs font-semibold uppercase tracking-wider text-rose-400 mb-1">Rejected / Forged</div>
          <div className="text-3xl font-extrabold text-rose-400 font-mono">{rejectedCount}</div>
          <div className="text-[11px] text-slate-500 mt-1">Tampered or invalid</div>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="bg-slate-800/80 border border-slate-700/80 rounded-2xl p-4 mb-6 space-y-3">
        <div className="flex flex-col md:flex-row gap-3 items-center justify-between">
          <div className="w-full md:w-96 relative">
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search by Title, ID, Student, or Institution..."
              className="w-full bg-slate-900 border border-slate-700 rounded-xl pl-9 pr-4 py-2 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-cyan-500 transition-colors"
            />
            <svg className="w-4 h-4 text-slate-500 absolute left-3 top-2.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </div>

          {/* Status Tabs */}
          <div className="flex items-center gap-1.5 w-full md:w-auto overflow-x-auto pb-1 md:pb-0">
            {['ALL', 'APPROVED', 'MANUAL_REVIEW', 'REJECTED'].map((filterKey) => (
              <button
                key={filterKey}
                onClick={() => setStatusFilter(filterKey)}
                className={`px-3 py-1.5 text-xs font-bold rounded-lg border transition-all whitespace-nowrap ${
                  statusFilter === filterKey
                    ? 'bg-cyan-950 border-cyan-500 text-cyan-300'
                    : 'bg-slate-900/60 border-slate-700/80 text-slate-400 hover:text-slate-200'
                }`}
              >
                {filterKey === 'MANUAL_REVIEW' ? 'REVIEW REQUIRED' : filterKey}
              </button>
            ))}
          </div>
        </div>

        {/* Category Tabs */}
        <div className="flex items-center gap-2 pt-2 border-t border-slate-700/60 overflow-x-auto">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mr-1">Category:</span>
          {['ALL', 'ACADEMIC', 'GOVERNMENT_ID', 'RESEARCH'].map((cat) => (
            <button
              key={cat}
              onClick={() => setCategoryFilter(cat)}
              className={`px-2.5 py-1 text-xs font-semibold rounded-md border transition-all ${
                categoryFilter === cat
                  ? 'bg-indigo-950 border-indigo-500 text-indigo-300'
                  : 'bg-slate-900/40 border-slate-700/60 text-slate-400 hover:text-slate-200'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {/* History Table */}
      <div className="bg-slate-800/90 border border-slate-700/80 rounded-2xl overflow-hidden shadow-xl">
        {loading ? (
          <div className="py-20 text-center text-slate-400">
            <svg className="animate-spin h-7 w-7 text-cyan-400 mx-auto mb-3" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            <p className="text-xs font-semibold">Loading screening records...</p>
          </div>
        ) : error ? (
          <div className="p-8 text-center text-rose-400 text-xs">
            <p className="font-semibold mb-2">Error loading submissions</p>
            <p className="text-slate-400 mb-4">{error}</p>
            <button onClick={loadHistory} className="px-4 py-2 bg-slate-700 text-white rounded-lg text-xs font-semibold">
              Try Again
            </button>
          </div>
        ) : filteredHistory.length === 0 ? (
          <div className="py-20 text-center text-slate-400">
            <div className="w-12 h-12 rounded-2xl bg-slate-700/50 flex items-center justify-center mx-auto mb-3 text-slate-500">
              <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            </div>
            <p className="text-sm font-bold text-slate-300">No matching document records found</p>
            <p className="text-xs text-slate-500 mt-1">Upload a college document or research paper to begin</p>
            <Link to="/verify" className="mt-4 inline-flex items-center gap-1.5 px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold rounded-lg transition-colors">
              Screen Document
            </Link>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-900/80 text-slate-400 uppercase tracking-wider text-[11px] border-b border-slate-700/80">
                <tr>
                  <th className="py-3.5 px-4 font-bold">UID / Date</th>
                  <th className="py-3.5 px-4 font-bold">Document Title &amp; Category</th>
                  <th className="py-3.5 px-4 font-bold">First Place Key Details</th>
                  <th className="py-3.5 px-4 font-bold">Validity &amp; Originality</th>
                  <th className="py-3.5 px-4 font-bold">Status</th>
                  <th className="py-3.5 px-4 font-bold text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700/60">
                {filteredHistory.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-700/30 transition-colors">
                    <td className="py-3.5 px-4 font-mono font-semibold text-cyan-400">
                      {item.ver_uid}
                      <div className="text-[10px] text-slate-500 font-sans mt-0.5">
                        {item.created_at ? new Date(item.created_at).toLocaleString() : 'Recent'}
                      </div>
                    </td>

                    <td className="py-3.5 px-4 max-w-xs">
                      <div className="font-bold text-slate-100 truncate">{item.document_title || item.document_type}</div>
                      <div className="flex items-center gap-2 mt-1">
                        {getCategoryBadge(item.category)}
                        <span className="text-[11px] text-slate-400 truncate">{item.document_type}</span>
                      </div>
                    </td>

                    <td className="py-3.5 px-4">
                      <div className="space-y-0.5 text-[11px]">
                        <div>
                          <span className="text-slate-400">Subject:</span>{' '}
                          <span className="font-semibold text-slate-200">
                            {item.critical_details?.holder_name || item.extracted_fields?.full_name || 'N/A'}
                          </span>
                        </div>
                        <div>
                          <span className="text-slate-400">ID/Roll:</span>{' '}
                          <span className="font-mono text-cyan-300">
                            {item.critical_details?.identifier || item.extracted_fields?.document_number || 'N/A'}
                          </span>
                        </div>
                        {item.critical_details?.grade_performance && (
                          <div>
                            <span className="text-slate-400">Score:</span>{' '}
                            <span className="font-mono text-emerald-400">{item.critical_details.grade_performance}</span>
                          </div>
                        )}
                      </div>
                    </td>

                    <td className="py-3.5 px-4">
                      <div className="space-y-1 text-[11px] font-mono">
                        <div className="flex items-center gap-2">
                          <span className="text-slate-400 font-sans w-16">Validity:</span>
                          <span className="font-bold text-emerald-400">{item.validity_score}%</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className="text-slate-400 font-sans w-16">Originality:</span>
                          <span className="text-cyan-300">{item.originality_score}%</span>
                        </div>
                        {item.ai_probability > 30 && (
                          <div className="flex items-center gap-2">
                            <span className="text-slate-400 font-sans w-16">AI Match:</span>
                            <span className="text-amber-400">{item.ai_probability}%</span>
                          </div>
                        )}
                      </div>
                    </td>

                    <td className="py-3.5 px-4">{getStatusBadge(item.status)}</td>

                    <td className="py-3.5 px-4 text-right">
                      <button
                        onClick={() => setSelectedCase(item)}
                        className="px-3 py-1.5 rounded-lg bg-slate-700 hover:bg-slate-600 text-slate-200 hover:text-white font-semibold text-xs transition-colors"
                      >
                        Inspect Report
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Detail Drawer Modal */}
      {selectedCase && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm animate-fadeIn">
          <div className="bg-slate-800 border border-slate-700 rounded-2xl max-w-3xl w-full max-h-[92vh] overflow-y-auto shadow-2xl">
            {/* Header */}
            <div className="p-6 border-b border-slate-700/80 flex items-center justify-between sticky top-0 bg-slate-800/95 backdrop-blur-md z-10">
              <div>
                <div className="flex items-center gap-2">
                  <h3 className="text-lg font-extrabold text-white">Document Intelligence &amp; Validity Report</h3>
                  {getStatusBadge(selectedCase.status)}
                </div>
                <p className="text-xs text-slate-400 font-mono mt-0.5">UID: {selectedCase.ver_uid}</p>
              </div>
              <button
                onClick={() => setSelectedCase(null)}
                className="w-8 h-8 rounded-lg bg-slate-700 hover:bg-slate-600 flex items-center justify-center text-slate-400 hover:text-white transition-colors"
              >
                ✕
              </button>
            </div>

            <div className="p-6 space-y-6">
              {/* First-Place Critical Information Hero Box */}
              <div className="bg-gradient-to-br from-slate-900 to-slate-850 p-5 rounded-2xl border border-cyan-500/30 space-y-4">
                <span className="text-[10px] font-bold uppercase tracking-wider text-cyan-400 block">
                  ★ Key Document Information (First Place)
                </span>
                <h4 className="text-lg font-bold text-white">
                  {selectedCase.critical_details?.document_title || selectedCase.document_title || selectedCase.document_type}
                </h4>

                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
                  <div className="bg-slate-800/70 p-3 rounded-xl border border-slate-700/60">
                    <span className="text-slate-400 block text-[10px] uppercase font-semibold">Institution / University</span>
                    <span className="font-bold text-white text-sm mt-0.5 block truncate">
                      {selectedCase.critical_details?.institution || 'N/A'}
                    </span>
                  </div>

                  <div className="bg-slate-800/70 p-3 rounded-xl border border-slate-700/60">
                    <span className="text-slate-400 block text-[10px] uppercase font-semibold">Candidate / Student / Author</span>
                    <span className="font-bold text-cyan-300 text-sm mt-0.5 block truncate">
                      {selectedCase.critical_details?.holder_name || 'N/A'}
                    </span>
                  </div>

                  <div className="bg-slate-800/70 p-3 rounded-xl border border-slate-700/60">
                    <span className="text-slate-400 block text-[10px] uppercase font-semibold">Roll No / ID / DOI</span>
                    <span className="font-mono font-bold text-slate-100 text-sm mt-0.5 block truncate">
                      {selectedCase.critical_details?.identifier || 'N/A'}
                    </span>
                  </div>

                  <div className="bg-slate-800/70 p-3 rounded-xl border border-slate-700/60">
                    <span className="text-slate-400 block text-[10px] uppercase font-semibold">Course / Degree</span>
                    <span className="font-semibold text-slate-200 mt-0.5 block truncate">
                      {selectedCase.critical_details?.program_course || selectedCase.document_type}
                    </span>
                  </div>

                  <div className="bg-slate-800/70 p-3 rounded-xl border border-slate-700/60">
                    <span className="text-slate-400 block text-[10px] uppercase font-semibold">Score / CGPA</span>
                    <span className="font-mono font-bold text-emerald-400 mt-0.5 block truncate">
                      {selectedCase.critical_details?.grade_performance || 'N/A'}
                    </span>
                  </div>

                  <div className="bg-slate-800/70 p-3 rounded-xl border border-slate-700/60">
                    <span className="text-slate-400 block text-[10px] uppercase font-semibold">Originality / AI Prob</span>
                    <span className="font-mono text-cyan-300 mt-0.5 block">
                      {selectedCase.originality_score}% / {selectedCase.ai_probability}% AI
                    </span>
                  </div>
                </div>
              </div>

              {/* Executive Summary */}
              {selectedCase.executive_summary && selectedCase.executive_summary.length > 0 && (
                <div className="space-y-2">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-300">Executive Summary</h4>
                  <div className="bg-slate-900/60 p-4 rounded-xl border border-slate-700/60 text-xs text-slate-300 space-y-2">
                    {selectedCase.executive_summary.map((para, i) => (
                      <p key={i} className="leading-relaxed">{para}</p>
                    ))}
                  </div>
                </div>
              )}

              {/* Key Takeaways */}
              {selectedCase.key_takeaways && selectedCase.key_takeaways.length > 0 && (
                <div className="space-y-1.5">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-cyan-400">Core Takeaways</h4>
                  <ul className="space-y-1 text-xs text-slate-300">
                    {selectedCase.key_takeaways.map((point, i) => (
                      <li key={i} className="flex items-start gap-2">
                        <span className="text-cyan-400 font-bold">•</span>
                        <span>{point}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Forensic Anomaly Flags */}
              {selectedCase.anomalies && selectedCase.anomalies.length > 0 && (
                <div className="space-y-2">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">Anomaly Flags</h4>
                  <div className="space-y-1.5">
                    {selectedCase.anomalies.map((anom, i) => (
                      <div key={i} className="text-xs text-amber-300 bg-amber-500/10 border border-amber-500/20 px-3 py-2 rounded-lg flex items-center gap-2">
                        <span>⚠️</span>
                        <span>{anom}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Reviews Log */}
              {selectedCase.reviews && selectedCase.reviews.length > 0 && (
                <div className="space-y-2">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">Review Audit Log</h4>
                  <div className="space-y-2">
                    {selectedCase.reviews.map((rev, i) => (
                      <div key={i} className="bg-slate-900/60 p-3 rounded-xl border border-slate-700/60 text-xs">
                        <div className="flex items-center justify-between mb-1">
                          <span className="font-bold text-slate-200">{rev.reviewer_name}</span>
                          <span className="text-cyan-400 font-mono font-bold uppercase">{rev.action}</span>
                        </div>
                        <p className="text-slate-400">{rev.notes}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div className="p-4 border-t border-slate-700/80 bg-slate-900/60 flex justify-end">
              <button
                onClick={() => setSelectedCase(null)}
                className="px-4 py-2 bg-slate-700 hover:bg-slate-600 text-white rounded-lg text-xs font-semibold transition-colors"
              >
                Close Report
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
