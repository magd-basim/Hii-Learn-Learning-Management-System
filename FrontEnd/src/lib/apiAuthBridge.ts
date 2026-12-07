
let accessTokenMB: string | null = null;
let authenticationFailureHandlerMB: (() => void) | null = null;

const REFRESH_TOKEN_KEY_MB = "hii_learn_refresh_token";

export function getAccessTokenMB(): string | null {
  return accessTokenMB;
}

export function getRefreshTokenMB(): string | null {
  if (typeof window === "undefined") return null;

  try {
    return window.sessionStorage.getItem(REFRESH_TOKEN_KEY_MB);
  } catch {
    return null;
  }
}

export function setTokensMB(
  accessToken: string,
  refreshToken: string,
): void {
  accessTokenMB = accessToken;

  if (typeof window !== "undefined") {
    window.sessionStorage.setItem(
      REFRESH_TOKEN_KEY_MB,
      refreshToken,
    );
  }
}

export function clearTokensMB(): void {
  accessTokenMB = null;

  if (typeof window !== "undefined") {
    window.sessionStorage.removeItem(REFRESH_TOKEN_KEY_MB);
  }
}

export function setAuthenticationFailureHandlerMB(
  handler: (() => void) | null,
): void {
  authenticationFailureHandlerMB = handler;
}

export function notifyAuthenticationFailureMB(): void {
  clearTokensMB();
  authenticationFailureHandlerMB?.();
}
