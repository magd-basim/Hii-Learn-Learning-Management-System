
import apiClientMB from "../../../lib/axios";
import type {
  UserMB,
  UserProfileMB,
  SessionMB,
} from "../../auth/types/authTypes";

export type UserUpdateRequestMB = {
  username?: string;
  email?: string;
  first_name?: string;
  last_name?: string;
};

export type UserProfileUpdateRequestMB = {
  profile_picture?: string | null;
  phone_number?: string | null;
  bio?: string | null;
  date_of_birth?: string | null;
};

export type ExternalAccountMB = {
  id: number;
  provider: string;
  provider_email: string;
  created_at: string;
};

export type TwoFactorStatusMB = {
  is_enabled: boolean;
  method: string | null;
};

export async function updateCurrentUserMB(
  data: UserUpdateRequestMB,
) {
  const response = await apiClientMB.put<UserMB>(
    "/users/me",
    data,
  );

  return response.data;
}

export async function updateCurrentUserProfileMB(
  data: UserProfileUpdateRequestMB,
) {
  const response = await apiClientMB.put<UserProfileMB>(
    "/users/me/profile",
    data,
  );

  return response.data;
}

export async function getUserSessionsMB() {
  const response = await apiClientMB.get<SessionMB[]>(
    "/auth/sessions",
  );

  return response.data;
}

export async function revokeUserSessionMB(sessionKey: string) {
  const response = await apiClientMB.delete(
    `/auth/sessions/${encodeURIComponent(sessionKey)}`,
  );

  return response.data;
}

export async function revokeOtherSessionsMB() {
  const response = await apiClientMB.post(
    "/auth/sessions/revoke-others",
  );

  return response.data;
}

export async function getExternalAccountsMB() {
  const response = await apiClientMB.get<ExternalAccountMB[]>(
    "/auth/external-accounts",
  );

  return response.data;
}

export async function unlinkExternalAccountMB(accountId: number) {
  const response = await apiClientMB.delete(
    `/auth/external-accounts/${accountId}`,
  );

  return response.data;
}

export async function getTwoFactorStatusMB() {
  const response = await apiClientMB.get<TwoFactorStatusMB>(
    "/two-factor/status",
  );

  return response.data;
}

export async function setupTotpMB() {
  const response = await apiClientMB.post(
    "/two-factor/setup/totp",
  );

  return response.data;
}

export async function setupEmailTwoFactorMB() {
  const response = await apiClientMB.post(
    "/two-factor/setup/email",
  );

  return response.data;
}

export async function enableTwoFactorMB(code: string) {
  const response = await apiClientMB.post(
    "/two-factor/enable",
    { code },
  );

  return response.data;
}

export async function requestDisableTwoFactorCodeMB() {
  const response = await apiClientMB.post(
    "/two-factor/disable/request-code",
  );

  return response.data;
}

export async function disableTwoFactorMB(code: string) {
  const response = await apiClientMB.post(
    "/two-factor/disable",
    { code },
  );

  return response.data;
}

export async function regenerateRecoveryCodesMB() {
  const response = await apiClientMB.post(
    "/two-factor/recovery-codes/regenerate",
  );

  return response.data;
}
