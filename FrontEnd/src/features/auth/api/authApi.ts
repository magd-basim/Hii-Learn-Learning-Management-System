import apiClientMB from "../../../lib/axios";

import type {
  LoginRequestMB,
  LoginResponseMB,
  RegisterRequestMB,
  TokenResponseMB,
  TwoFactorVerifyRequestMB,
  MessageResponseMB,
  EffectivePermissionMB,
  UserMB,
} from "../types/authTypes";


export type RegisteredUserMB = {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
};


export type GoogleLinkAuthorizationResponseMB = {
  authorization_url: string;
};


export async function registerUserMB(
  data: RegisterRequestMB,
) {
  const response = await apiClientMB.post<RegisteredUserMB>(
    "/auth/register",
    data,
  );

  return response.data;
}


export async function loginUserMB(
  data: LoginRequestMB,
) {
  const response = await apiClientMB.post<LoginResponseMB>(
    "/auth/login",
    data,
  );

  return response.data;
}


export async function verifyTwoFactorLoginMB(
  data: TwoFactorVerifyRequestMB,
) {
  const response = await apiClientMB.post<TokenResponseMB>(
    "/auth/login/verify-two-factor",
    data,
  );

  return response.data;
}


export async function refreshUserTokenMB(
  refreshToken: string,
) {
  const response = await apiClientMB.post<TokenResponseMB>(
    "/auth/refresh",
    {
      refresh_token: refreshToken,
    },
  );

  return response.data;
}


export async function logoutUserMB(
  refreshToken: string,
) {
  const response = await apiClientMB.post<MessageResponseMB>(
    "/auth/logout",
    {
      refresh_token: refreshToken,
    },
  );

  return response.data;
}


export async function logoutAllUserSessionsMB() {
  const response = await apiClientMB.post<MessageResponseMB>(
    "/auth/logout-all",
  );

  return response.data;
}


export async function getCurrentUserMB() {
  const response = await apiClientMB.get<UserMB>(
    "/users/me",
  );

  return response.data;
}


export async function getCurrentUserPermissionsMB(
  scopeType: "system" | "course" = "system",
  scopeId?: number,
) {
  const params: {
    scope_type: "system" | "course";
    scope_id?: number;
  } = {
    scope_type: scopeType,
  };

  if (scopeId !== undefined) {
    params.scope_id = scopeId;
  }

  const response = await apiClientMB.get<
    EffectivePermissionMB[]
  >("/permissions/users/me/permissions", {
    params,
  });

  return response.data;
}


export async function getGoogleLinkAuthorizationUrlMB() {
  const response =
    await apiClientMB.get<GoogleLinkAuthorizationResponseMB>(
      "/auth/google/link",
    );

  return response.data;
}


export async function requestEmailVerificationMB(
  email: string,
) {
  const response = await apiClientMB.post<MessageResponseMB>(
    "/auth/email-verification/send",
    {
      email,
    },
  );

  return response.data;
}


export async function confirmEmailVerificationMB(
  token: string,
) {
  const response = await apiClientMB.post<MessageResponseMB>(
    "/auth/email-verification/confirm",
    {
      token,
    },
  );

  return response.data;
}


export async function resendEmailVerificationMB(
  email: string,
) {
  const response = await apiClientMB.post<MessageResponseMB>(
    "/auth/email-verification/resend",
    {
      email,
    },
  );

  return response.data;
}


export async function requestPasswordResetMB(
  email: string,
) {
  const response = await apiClientMB.post<MessageResponseMB>(
    "/auth/password/forgot",
    {
      email,
    },
  );

  return response.data;
}


export async function resetPasswordMB(
  token: string,
  newPassword: string,
) {
  const response = await apiClientMB.post<MessageResponseMB>(
    "/auth/password/reset",
    {
      token,
      new_password: newPassword,
    },
  );

  return response.data;
}


export async function changePasswordMB(
  currentPassword: string,
  newPassword: string,
) {
  const response = await apiClientMB.post<MessageResponseMB>(
    "/auth/password/change",
    {
      current_password: currentPassword,
      new_password: newPassword,
    },
  );

  return response.data;
}