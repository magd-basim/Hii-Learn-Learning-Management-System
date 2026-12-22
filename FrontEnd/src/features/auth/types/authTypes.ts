export type TokenResponseMB = {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
};

export type TwoFactorChallengeMB = {
  requires_two_factor: true;
  challenge_token: string;
  method: string;
  expires_in: number;
};

export type LoginResponseMB =
  | TokenResponseMB
  | TwoFactorChallengeMB;

export type ExternalLoginResponseMB = {
  message: string;
  access_token?: string | null;
  refresh_token?: string | null;
  token_type?: string;
  expires_in?: number | null;
  linked: boolean;
  requires_two_factor?: boolean;
  challenge_token?: string | null;
  method?: string | null;
  error?: boolean;
};

export type UserMB = {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
  updated_at: string;
  profile?: UserProfileMB | null;
};

export type UserProfileMB = {
  id: number;
  user_id: number;
  profile_picture: string | null;
  phone_number: string | null;
  bio: string | null;
  date_of_birth: string | null;
  created_at: string;
  updated_at: string;
};

export type EffectivePermissionMB = {
  code: string;
  resource: string;
  action: string;
};

export type RegisterRequestMB = {
  username: string;
  email: string;
  password: string;
  first_name: string;
  last_name: string;
};

export type LoginRequestMB = {
  email: string;
  password: string;
};

export type TwoFactorVerifyRequestMB = {
  challenge_token: string;
  code?: string;
  recovery_code?: string;
};

export type MessageResponseMB = {
  message: string;
};

export type SessionMB = {
  session_key: string;
  device_name: string | null;
  device_type: string | null;
  user_agent: string | null;
  ip_address: string | null;
  created_at: string;
  last_activity_at: string;
  expires_at: string;
};