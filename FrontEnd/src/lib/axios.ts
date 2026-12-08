
import axios, {
  type AxiosError,
  type InternalAxiosRequestConfig,
} from "axios";

import {
  getAccessTokenMB,
  getRefreshTokenMB,
  setTokensMB,
  notifyAuthenticationFailureMB,
} from "./apiAuthBridge";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ??
  "http://localhost:8000/api/v1";

const apiClientMB = axios.create({
  baseURL: API_BASE_URL,
  timeout: 20000,
  headers: {
    Accept: "application/json",
  },
});

type TokenResponseMB = {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
};

type RetryableRequestMB = InternalAxiosRequestConfig & {
  _retryMB?: boolean;
};

let refreshRequestMB: Promise<string> | null = null;

apiClientMB.interceptors.request.use(
  (config) => {
    const accessToken = getAccessTokenMB();

    if (accessToken) {
      config.headers.Authorization = `Bearer ${accessToken}`;
    }

    return config;
  },
  (error) => Promise.reject(error),
);

async function refreshAccessTokenMB(): Promise<string> {
  if (!refreshRequestMB) {
    refreshRequestMB = (async () => {
      const refreshToken = getRefreshTokenMB();

      if (!refreshToken) {
        throw new Error("Refresh token is not available");
      }

      const response = await axios.post<TokenResponseMB>(
        `${API_BASE_URL}/auth/refresh`,
        { refresh_token: refreshToken },
        {
          timeout: 20000,
          headers: { Accept: "application/json" },
        },
      );

      setTokensMB(
        response.data.access_token,
        response.data.refresh_token,
      );

      return response.data.access_token;
    })().finally(() => {
      refreshRequestMB = null;
    });
  }

  return refreshRequestMB;
}

apiClientMB.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest =
      error.config as RetryableRequestMB | undefined;

    if (!originalRequest || error.response?.status !== 401) {
      return Promise.reject(error);
    }

    const requestUrl = originalRequest.url ?? "";

    const excludedPaths = [
      "/auth/login",
      "/auth/register",
      "/auth/refresh",
      "/auth/login/verify-two-factor",
    ];

    if (
      originalRequest._retryMB ||
      excludedPaths.some((path) => requestUrl.includes(path))
    ) {
      return Promise.reject(error);
    }

    originalRequest._retryMB = true;

    try {
      const newAccessToken = await refreshAccessTokenMB();

      originalRequest.headers.Authorization =
        `Bearer ${newAccessToken}`;

      return apiClientMB(originalRequest);
    } catch (refreshError) {
      notifyAuthenticationFailureMB();
      return Promise.reject(refreshError);
    }
  },
);

export function createApiClientMB() {
  return apiClientMB;
}

export function handleApiErrorMB(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const responseData = error.response?.data as
      | { detail?: unknown; message?: unknown }
      | undefined;

    if (typeof responseData?.detail === "string") {
      return responseData.detail;
    }

    if (typeof responseData?.message === "string") {
      return responseData.message;
    }

    if (error.code === "ECONNABORTED") {
      return "The request timed out. Please try again.";
    }

    if (!error.response) {
      return "Unable to connect to the server.";
    }

    return `Request failed with status ${error.response.status}.`;
  }

  if (error instanceof Error) {
    return error.message;
  }

  return "An unexpected error occurred.";
}

export default apiClientMB;
