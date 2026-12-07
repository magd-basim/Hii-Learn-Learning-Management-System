
export interface ApiErrorMB {
  message: string;
  statusCode: number;
  details?: unknown;
}

export interface ApiResponseMB<T> {
  data: T;
}

export interface PaginatedResponseMB<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface TokenResponseMB {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export interface TwoFactorChallengeResponseMB {
  requires_two_factor: true;
  challenge_token: string;
  method: string;
  expires_in: number;
}

export interface MessageResponseMB {
  message: string;
}
