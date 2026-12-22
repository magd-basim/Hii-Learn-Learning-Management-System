import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";

import {
  clearTokensMB,
  getRefreshTokenMB,
  setAuthenticationFailureHandlerMB,
  setTokensMB,
} from "../../../lib/apiAuthBridge";

import {
  getCurrentUserMB,
  getCurrentUserPermissionsMB,
  loginUserMB as loginRequestMB,
  logoutAllUserSessionsMB as logoutAllRequestMB,
  logoutUserMB as logoutRequestMB,
  refreshUserTokenMB,
  verifyTwoFactorLoginMB,
} from "../api/authApi";

import type {
  EffectivePermissionMB,
  LoginRequestMB,
  LoginResponseMB,
  TokenResponseMB,
  TwoFactorVerifyRequestMB,
  UserMB,
} from "../types/authTypes";

type ExternalLoginTokensMB = Pick<
  TokenResponseMB,
  "access_token" | "refresh_token"
>;

type AuthContextValueMB = {
  user: UserMB | null;
  permissions: EffectivePermissionMB[];
  isAuthenticated: boolean;
  isInitializing: boolean;

  loginMB: (
    data: LoginRequestMB,
  ) => Promise<LoginResponseMB>;

  verifyTwoFactorMB: (
    data: TwoFactorVerifyRequestMB,
  ) => Promise<void>;

  completeExternalLoginMB: (
    tokens: ExternalLoginTokensMB,
  ) => Promise<void>;

  logoutMB: () => Promise<void>;
  logoutAllMB: () => Promise<void>;
  refreshUserDataMB: () => Promise<void>;
  hasPermissionMB: (permission: string) => boolean;
};

const AuthContextMB = createContext<AuthContextValueMB | null>(
  null,
);

type AuthProviderPropsMB = {
  children: ReactNode;
};

type AuthenticationInitializationResultMB = {
  user: UserMB;
  permissions: EffectivePermissionMB[];
} | null;

function isTokenResponseMB(
  response: LoginResponseMB,
): response is TokenResponseMB {
  return (
    "access_token" in response &&
    "refresh_token" in response
  );
}

export function AuthProviderMB({
  children,
}: AuthProviderPropsMB) {
  const [user, setUser] = useState<UserMB | null>(null);

  const [permissions, setPermissions] = useState<
    EffectivePermissionMB[]
  >([]);

  const [isInitializing, setIsInitializing] = useState(true);

  const initializationPromiseMB = useRef<
    Promise<AuthenticationInitializationResultMB> | null
  >(null);

  const clearAuthenticationMB = useCallback(() => {
    clearTokensMB();
    setUser(null);
    setPermissions([]);
  }, []);

  const loadAuthenticatedUserMB = useCallback(async () => {
    const [currentUser, currentPermissions] = await Promise.all([
      getCurrentUserMB(),
      getCurrentUserPermissionsMB(),
    ]);

    setUser(currentUser);
    setPermissions(currentPermissions);
  }, []);

  const refreshUserDataMB = useCallback(async () => {
    await loadAuthenticatedUserMB();
  }, [loadAuthenticatedUserMB]);

  const completeExternalLoginMB = useCallback(
    async (tokens: ExternalLoginTokensMB) => {
      setTokensMB(
        tokens.access_token,
        tokens.refresh_token,
      );

      try {
        await loadAuthenticatedUserMB();
      } catch (error) {
        clearAuthenticationMB();
        throw error;
      }
    },
    [
      loadAuthenticatedUserMB,
      clearAuthenticationMB,
    ],
  );

  useEffect(() => {
    setAuthenticationFailureHandlerMB(() => {
      setUser(null);
      setPermissions([]);
    });

    return () => {
      setAuthenticationFailureHandlerMB(null);
    };
  }, []);

  useEffect(() => {
    let isMountedMB = true;

    async function initializeAuthenticationMB():
      Promise<AuthenticationInitializationResultMB> {
      const refreshToken = getRefreshTokenMB();

      if (!refreshToken) {
        return null;
      }

      const tokenResponse = await refreshUserTokenMB(
        refreshToken,
      );

      setTokensMB(
        tokenResponse.access_token,
        tokenResponse.refresh_token,
      );

      const [currentUser, currentPermissions] =
        await Promise.all([
          getCurrentUserMB(),
          getCurrentUserPermissionsMB(),
        ]);

      return {
        user: currentUser,
        permissions: currentPermissions,
      };
    }

    if (!initializationPromiseMB.current) {
      initializationPromiseMB.current =
        initializeAuthenticationMB();
    }

    void initializationPromiseMB.current
      .then((result) => {
        if (!isMountedMB || !result) {
          return;
        }

        setUser(result.user);
        setPermissions(result.permissions);
      })
      .catch(() => {
        if (isMountedMB) {
          clearAuthenticationMB();
        }
      })
      .finally(() => {
        if (isMountedMB) {
          setIsInitializing(false);
        }
      });

    return () => {
      isMountedMB = false;
    };
  }, [clearAuthenticationMB]);

  const loginMB = useCallback(
    async (data: LoginRequestMB) => {
      const result = await loginRequestMB(data);

      if (isTokenResponseMB(result)) {
        setTokensMB(
          result.access_token,
          result.refresh_token,
        );

        await loadAuthenticatedUserMB();
      }

      return result;
    },
    [loadAuthenticatedUserMB],
  );

  const verifyTwoFactorMB = useCallback(
    async (data: TwoFactorVerifyRequestMB) => {
      const result = await verifyTwoFactorLoginMB(data);

      setTokensMB(
        result.access_token,
        result.refresh_token,
      );

      await loadAuthenticatedUserMB();
    },
    [loadAuthenticatedUserMB],
  );

  const logoutMB = useCallback(async () => {
    const refreshToken = getRefreshTokenMB();

    try {
      if (refreshToken) {
        await logoutRequestMB(refreshToken);
      }
    } finally {
      clearAuthenticationMB();
    }
  }, [clearAuthenticationMB]);

  const logoutAllMB = useCallback(async () => {
    try {
      await logoutAllRequestMB();
    } finally {
      clearAuthenticationMB();
    }
  }, [clearAuthenticationMB]);

  const hasPermissionMB = useCallback(
    (permission: string) => {
      return permissions.some(
        (item) => item.code === permission,
      );
    },
    [permissions],
  );

  const contextValue = useMemo<AuthContextValueMB>(
    () => ({
      user,
      permissions,
      isAuthenticated: Boolean(user),
      isInitializing,
      loginMB,
      verifyTwoFactorMB,
      completeExternalLoginMB,
      logoutMB,
      logoutAllMB,
      refreshUserDataMB,
      hasPermissionMB,
    }),
    [
      user,
      permissions,
      isInitializing,
      loginMB,
      verifyTwoFactorMB,
      completeExternalLoginMB,
      logoutMB,
      logoutAllMB,
      refreshUserDataMB,
      hasPermissionMB,
    ],
  );

  return (
    <AuthContextMB.Provider value={contextValue}>
      {children}
    </AuthContextMB.Provider>
  );
}

export function useAuthMB(): AuthContextValueMB {
  const context = useContext(AuthContextMB);

  if (!context) {
    throw new Error(
      "useAuthMB must be used inside AuthProviderMB",
    );
  }

  return context;
}