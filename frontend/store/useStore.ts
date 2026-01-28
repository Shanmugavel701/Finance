import { create } from 'zustand';
import api from '../utils/api';

interface Individual {
  id: string;
  name: string;
  phone?: string;
  notes?: string;
  total_credit: number;
  total_debit: number;
  net_balance: number;
  created_at: string;
  updated_at: string;
}

interface Loan {
  id: string;
  individual_id: string;
  individual_name: string;
  loan_type: 'LENT' | 'BORROWED';
  principal: number;
  interest_type: string;
  interest_amount: number;
  interest_rate: number;
  total_amount: number;
  outstanding_balance: number;
  start_date: string;
  end_date?: string;
  repayment_period_days?: number;
  installments?: number;
  installment_frequency?: string;
  status: 'ACTIVE' | 'PARTIALLY_PAID' | 'PAID';
  notes?: string;
  created_at: string;
  updated_at: string;
}

interface DashboardStats {
  total_receivable: number;
  total_payable: number;
  net_position: number;
  active_loans_count: number;
  total_individuals: number;
}

interface Repayment {
  id: string;
  loan_id: string;
  amount: number;
  payment_date: string;
  notes?: string;
  created_at: string;
}

interface Store {
  individuals: Individual[];
  loans: Loan[];
  dashboardStats: DashboardStats | null;
  loading: boolean;
  error: string | null;
  
  fetchIndividuals: () => Promise<void>;
  fetchLoans: (type?: string, status?: string) => Promise<void>;
  fetchDashboardStats: () => Promise<void>;
  createIndividual: (data: any) => Promise<Individual>;
  createLoan: (data: any) => Promise<Loan>;
  createRepayment: (data: any) => Promise<Repayment>;
  fetchIndividualLoans: (individualId: string) => Promise<Loan[]>;
  fetchLoanRepayments: (loanId: string) => Promise<Repayment[]>;
}

const useStore = create<Store>((set, get) => ({
  individuals: [],
  loans: [],
  dashboardStats: null,
  loading: false,
  error: null,

  fetchIndividuals: async () => {
    try {
      set({ loading: true, error: null });
      const response = await api.get('/individuals');
      set({ individuals: response.data, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  fetchLoans: async (type?: string, status?: string) => {
    try {
      set({ loading: true, error: null });
      let url = '/loans';
      const params: any = {};
      if (type) params.loan_type = type;
      if (status) params.status = status;
      
      const response = await api.get(url, { params });
      set({ loans: response.data, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  fetchDashboardStats: async () => {
    try {
      set({ loading: true, error: null });
      const response = await api.get('/dashboard/stats');
      set({ dashboardStats: response.data, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  createIndividual: async (data: any) => {
    try {
      set({ loading: true, error: null });
      const response = await api.post('/individuals', data);
      await get().fetchIndividuals();
      set({ loading: false });
      return response.data;
    } catch (error: any) {
      set({ error: error.message, loading: false });
      throw error;
    }
  },

  createLoan: async (data: any) => {
    try {
      set({ loading: true, error: null });
      const response = await api.post('/loans', data);
      await get().fetchLoans();
      await get().fetchDashboardStats();
      await get().fetchIndividuals();
      set({ loading: false });
      return response.data;
    } catch (error: any) {
      set({ error: error.message, loading: false });
      throw error;
    }
  },

  createRepayment: async (data: any) => {
    try {
      set({ loading: true, error: null });
      const response = await api.post('/repayments', data);
      await get().fetchLoans();
      await get().fetchDashboardStats();
      await get().fetchIndividuals();
      set({ loading: false });
      return response.data;
    } catch (error: any) {
      set({ error: error.message, loading: false });
      throw error;
    }
  },

  fetchIndividualLoans: async (individualId: string) => {
    try {
      const response = await api.get(`/individuals/${individualId}/loans`);
      return response.data;
    } catch (error: any) {
      throw error;
    }
  },

  fetchLoanRepayments: async (loanId: string) => {
    try {
      const response = await api.get(`/loans/${loanId}/repayments`);
      return response.data;
    } catch (error: any) {
      throw error;
    }
  },
}));

export default useStore;
