let accessTokenMB: string | null = null;

let authenticationFailureHandlerMB:
  (() => void) | null = null;

const REFRESH_TOKEN_KEY_MB = "hii_learn_refresh_token";

export function getAccessTokenMB(): string | null {
  return accessTokenMB;
}

export function getRefreshTokenMB(): string | null {
  if (typeof window === "undefined") {
    return null;
  }

  try {
    return window.sessionStorage.getItem(
      REFRESH_TOKEN_KEY_MB,
    );
  } catch {
    return null;
  }
}

export function setTokensMB(
  accessToken: string,
  refreshToken: string,
): void {
  accessTokenMB = accessToken;

  if (typeof window === "undefined") {
    return;
  }

  try {
    window.sessionStorage.setItem(
      REFRESH_TOKEN_KEY_MB,
      refreshToken,
    );
  } catch {
    // Keep the access token in memory if storage is unavailable.
  }
}

export function clearTokensMB(): void {
  accessTokenMB = null;

  if (typeof window === "undefined") {
    return;
  }

  try {
    window.sessionStorage.removeItem(
      REFRESH_TOKEN_KEY_MB,
    );
  } catch {
    // Authentication state is still cleared from memory.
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
