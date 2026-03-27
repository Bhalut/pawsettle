export type UserRole = 'CUSTOMER' | 'SUPPORT' | 'ADMIN';
export type PetSpecies = 'DOG' | 'CAT' | 'OTHER';
export type ClaimStatus = 'SUBMITTED' | 'PROCESSING' | 'IN_REVIEW' | 'APPROVED' | 'REJECTED';

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface ApiError {
  code: string;
  message: string;
  details: Record<string, string[]>;
}

export interface UserProfile {
  id: number;
  email: string;
  role: UserRole;
  first_name?: string;
  last_name?: string;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface RegisterPayload {
  email: string;
  password: string;
  first_name?: string;
  last_name?: string;
}

export interface Pet {
  id: number;
  owner_email?: string;
  name: string;
  species: PetSpecies;
  birth_date: string;
  coverage_start: string;
  coverage_end: string;
  created_at: string;
  updated_at?: string;
}

export interface PetPayload {
  name: string;
  species: PetSpecies;
  birth_date: string;
  coverage_start: string;
}

export interface Claim {
  id: number;
  owner_email?: string;
  pet_id: number;
  pet_name: string;
  invoice_url?: string;
  invoice_date: string;
  date_of_event: string;
  amount: string;
  status: ClaimStatus;
  review_notes?: string;
  reviewed_at?: string | null;
  reviewed_by?: { id: number; email: string } | null;
  created_at: string;
  updated_at?: string;
}

export interface ClaimPayload {
  pet: number;
  invoice_date: string;
  date_of_event: string;
  amount: string;
  invoice: File;
}

export interface ApproveClaimPayload {
  review_notes?: string;
}

export interface RejectClaimPayload {
  review_notes: string;
}

export interface NoticeMessage {
  tone: 'info' | 'success' | 'warning' | 'danger';
  message: string;
}
