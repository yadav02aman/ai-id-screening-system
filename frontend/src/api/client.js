const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000';

class ApiError extends Error {
  constructor(message, status = 500, data = null) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.data = data;
  }
}

async function request(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;
  const headers = options.headers ? { ...options.headers } : {};

  // Inject authentication token if present
  const token = localStorage.getItem('idshield_token');
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  // Set Content-Type only if not sending FormData
  if (!(options.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }

  try {
    const response = await fetch(url, {
      ...options,
      headers
    });

    let data = null;
    const contentType = response.headers.get('content-type');
    if (contentType && contentType.includes('application/json')) {
      data = await response.json();
    } else {
      data = await response.text();
    }

    if (!response.ok) {
      const errorMessage =
        (data && (data.error || data.message)) ||
        `HTTP Error ${response.status}: ${response.statusText}`;

      // Handle session expiration
      if (response.status === 401) {
        console.warn('[API Client] Unauthorized request (401). Clearing session credentials.');
      }

      throw new ApiError(errorMessage, response.status, data);
    }

    return data;
  } catch (err) {
    if (err instanceof ApiError) {
      throw err;
    }
    // Network / Offline error
    console.error(`[API Network Error] Connection to ${url} failed:`, err);
    throw new ApiError(
      `Cannot connect to backend server at ${API_BASE_URL}. Ensure the Flask backend is running on port 5000.`,
      0,
      null
    );
  }
}

export const apiClient = {
  baseUrl: API_BASE_URL,

  getImageUrl(path) {
    if (!path) return null;
    if (path.startsWith('http://') || path.startsWith('https://')) return path;
    const cleanPath = path.startsWith('/') ? path : `/${path}`;
    return `${API_BASE_URL}${cleanPath}`;
  },

  // Health
  checkHealth() {
    return request('/api/health');
  },

  // Authentication
  register(userData) {
    return request('/api/register', {
      method: 'POST',
      body: JSON.stringify(userData)
    });
  },

  login(credentials) {
    return request('/api/login', {
      method: 'POST',
      body: JSON.stringify(credentials)
    });
  },

  // Verification Pipeline
  startVerification(formData) {
    return request('/api/verification/start', {
      method: 'POST',
      body: formData // Automatically handled by browser with correct multipart boundary
    });
  },

  getUserHistory(userId) {
    return request(`/api/verification/history/${userId}`);
  },

  getVerificationDetail(verificationId) {
    return request(`/api/verification/${verificationId}`);
  },

  // Admin Portal
  getAdminDashboard() {
    return request('/api/admin/dashboard');
  },

  submitAdminReview(verificationId, reviewData) {
    return request(`/api/admin/reviews/${verificationId}`, {
      method: 'POST',
      body: JSON.stringify(reviewData)
    });
  }
};

export default apiClient;
