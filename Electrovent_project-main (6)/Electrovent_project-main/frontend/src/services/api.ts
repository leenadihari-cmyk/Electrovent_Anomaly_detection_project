import type {
  Motor,
  MotorReading,
  Anomaly,
  Alert,
  DashboardStats,
  ChatMessage,
} from '@/types/motor';

const API_BASE_URL = 'http://127.0.0.1:5000/api';

async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint}`;

  const defaultHeaders: HeadersInit = {
    'Content-Type': 'application/json',
  };

  // Add auth token if available
  const token = localStorage.getItem('token');
  if (token) {
    (defaultHeaders as Record<string, string>)['Authorization'] = `Bearer ${token}`;
  }

  const config: RequestInit = {
    ...options,
    headers: {
      ...defaultHeaders,
      ...options.headers,
    },
  };

  const response = await fetch(url, config);

  if (!response.ok) {
    const errorText = await response.text();
    
    // If 401, clear token and redirect to login
    if (response.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    
    throw new Error(`API Error: ${errorText}`);
  }

  return response.json();
}

/* ================= AUTH ================= */

export const authApi = {
  signup: async (email: string, password: string, name: string) => {
    return apiRequest<{ message: string; email: string }>(
      '/auth/signup',
      {
        method: 'POST',
        body: JSON.stringify({ email, password, name }),
      }
    );
  },

  login: async (email: string, password: string) => {
    return apiRequest<{ token: string; user: { email: string; name: string } }>(
      '/auth/login',
      {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      }
    );
  },

  logout: async () => {
    return apiRequest<void>('/auth/logout', { method: 'POST' });
  },
};

/* ================= MOTORS ================= */

export const motorsApi = {
  getAll: async () => {
    return apiRequest<Motor[]>('/motors');
  },

  getById: async (id: string) => {
    return apiRequest<Motor>(`/motors/${id}`);
  },

  create: async (data: any) => {
    return apiRequest<Motor>('/motors', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  getReadings: async (id: string, timeRange?: string) => {
    const params = timeRange ? `?range=${timeRange}` : '';
    return apiRequest<MotorReading[]>(`/motors/${id}/readings${params}`);
  },

  getAnomalies: async (id: string) => {
    return apiRequest<Anomaly[]>(`/motors/${id}/anomalies`);
  },
};

/* ================= DASHBOARD ================= */

export const dashboardApi = {
  getStats: async () => {
    return apiRequest<DashboardStats>('/dashboard/stats');
  },
};

/* ================= ALERTS ================= */

export const alertsApi = {
  getAll: async () => {
    return apiRequest<Alert[]>('/alerts');
  },

  updateStatus: async (id: string, status: 'open' | 'resolved') => {
    return apiRequest<Alert>(`/alerts/${id}`, {
      method: 'PATCH',
      body: JSON.stringify({ ticketStatus: status }),
    });
  },
};

/* ================= CHATBOT ================= */

export const chatbotApi = {
  sendMessage: async (
    message: string,
    conversationHistory: ChatMessage[]
  ) => {
    return apiRequest<{ message: string }>('/chatbot/message', {
      method: 'POST',
      body: JSON.stringify({
        message,
        history: conversationHistory,
      }),
    });
  },
};
