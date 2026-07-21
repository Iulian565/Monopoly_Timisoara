"use client";

import { createContext, useCallback, useContext, useEffect, useState } from "react";
import axios from "axios";
import Cookies from "js-cookie";
import { jwtDecode } from "jwt-decode";

const AuthContext = createContext(null);

export function useAuth() {
  return useContext(AuthContext);
}

function decodeToken(token) {
  try {
    return jwtDecode(token);
  } catch {
    return null;
  }
}

function buildUserContext(accessToken, fallbackUsername = null) {
  const decoded = decodeToken(accessToken);
  const username = decoded?.username || decoded?.sub || fallbackUsername;

  return {
    token: accessToken,
    role: decoded?.role || "USER",
    username,
    userId: decoded?.userId,
    user: { username },
  };
}

export function AuthProvider({ children }) {
  const [userContext, setUserContext] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  const signIn = useCallback((accessToken, refreshToken, username) => {
    Cookies.set("accessToken", accessToken);
    if (refreshToken) {
      Cookies.set("refreshToken", refreshToken);
    }
    setUserContext(buildUserContext(accessToken, username));
  }, []);

  const signOut = useCallback(() => {
    Cookies.remove("accessToken");
    Cookies.remove("refreshToken");
    setUserContext(null);
  }, []);

  const refreshSession = useCallback(async () => {
    try {
      const refreshToken = Cookies.get("refreshToken");
      if (!refreshToken) {
        signOut();
        return null;
      }

      const response = await axios.post(
        `${process.env.NEXT_PUBLIC_API_BASE_URL}/auth/refresh-token`,
        { refreshToken },
        { withCredentials: true },
      );

      const { accessToken, refreshToken: newRefreshToken, username } = response.data;
      if (!accessToken) {
        signOut();
        return null;
      }

      signIn(accessToken, newRefreshToken || refreshToken, username);
      return accessToken;
    } catch {
      signOut();
      return null;
    }
  }, [signIn, signOut]);

  useEffect(() => {
    const initAuth = async () => {
      const token = Cookies.get("accessToken");
      if (!token) {
        setIsLoading(false);
        return;
      }

      const decoded = decodeToken(token);
      if (decoded && decoded.exp * 1000 > Date.now()) {
        setUserContext(buildUserContext(token));
      } else {
        await refreshSession();
      }
      setIsLoading(false);
    };

    initAuth();
  }, [refreshSession]);

  useEffect(() => {
    const handleVisibilityChange = () => {
      if (document.visibilityState === "visible" && userContext) {
        axios
          .get(`${process.env.NEXT_PUBLIC_API_BASE_URL}/auth/verify`, {
            headers: { Authorization: `Bearer ${userContext.token}` },
            withCredentials: true,
          })
          .catch(() => refreshSession());
      }
    };

    document.addEventListener("visibilitychange", handleVisibilityChange);
    return () => document.removeEventListener("visibilitychange", handleVisibilityChange);
  }, [refreshSession, userContext]);

  return (
    <AuthContext.Provider value={{ userContext, isLoading, signIn, signOut, refreshSession }}>
      {children}
    </AuthContext.Provider>
  );
}
