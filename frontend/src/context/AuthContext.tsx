import React, { createContext, useContext, useEffect, useState } from "react";
import { apiFetch, clearStoredSession, getStoredToken, setStoredSession } from "@/lib/api";
import type { TokenResponse, User } from "@/types/api";

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<User>;
  demoLogin: (role?: "officer" | "admin" | "evaluator") => Promise<User>;
  register: (payload: {
    email: string;
    full_name: string;
    password: string;
    designation: string;
    department: string;
    district: string;
  }) => Promise<User>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    const token = getStoredToken();
    if (!token) {
      setLoading(false);
      return;
    }
    apiFetch<User>("/api/auth/me")
      .then((u) => setUser(u))
      .catch(() => {
        clearStoredSession();
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const login = async (email: string, password: string) => {
    const res = await apiFetch<TokenResponse>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    setStoredSession(res.access_token, res.user);
    setUser(res.user);
    return res.user;
  };

  const demoLogin = async (role: "officer" | "admin" | "evaluator" = "officer") => {
    const res = await apiFetch<TokenResponse>("/api/auth/demo-login", {
      method: "POST",
      body: JSON.stringify({ role }),
    });
    setStoredSession(res.access_token, res.user);
    setUser(res.user);
    return res.user;
  };

  const register = async (payload: {
    email: string;
    full_name: string;
    password: string;
    designation: string;
    department: string;
    district: string;
  }) => {
    const res = await apiFetch<TokenResponse>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    setStoredSession(res.access_token, res.user);
    setUser(res.user);
    return res.user;
  };

  const logout = () => {
    clearStoredSession();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, demoLogin, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
