"use client";

import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import Cookies from "js-cookie";
import { api } from "@/lib/api";
import { User } from "@/types";

interface LoginCredentials {
  email: string;
  password: string;
  totp_code?: string;
}

interface RegisterData {
  email: string;
  password: string;
  first_name?: string;
  last_name?: string;
}

export function useAuth() {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const login = useCallback(
    async (credentials: LoginCredentials) => {
      setIsLoading(true);
      setError(null);
      try {
        const { data } = await api.post("/v1/auth/login", credentials);
        Cookies.set("access_token", data.access_token, { expires: 1 });
        Cookies.set("refresh_token", data.refresh_token, { expires: 7 });
        router.push("/dashboard");
        return data;
      } catch (err: any) {
        setError(err.response?.data?.detail || "Login failed");
        throw err;
      } finally {
        setIsLoading(false);
      }
    },
    [router]
  );

  const register = useCallback(
    async (data: RegisterData) => {
      setIsLoading(true);
      setError(null);
      try {
        const response = await api.post("/v1/auth/register", data);
        Cookies.set("access_token", response.data.access_token, { expires: 1 });
        Cookies.set("refresh_token", response.data.refresh_token, { expires: 7 });
        router.push("/dashboard");
        return response.data;
      } catch (err: any) {
        setError(err.response?.data?.detail || "Registration failed");
        throw err;
      } finally {
        setIsLoading(false);
      }
    },
    [router]
  );

  const logout = useCallback(() => {
    Cookies.remove("access_token");
    Cookies.remove("refresh_token");
    router.push("/login");
  }, [router]);

  return { login, register, logout, isLoading, error };
}

export function useUser() {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const fetchUser = useCallback(async () => {
    try {
      const token = Cookies.get("access_token");
      if (!token) {
        setIsLoading(false);
        return;
      }
      const { data } = await api.get("/v1/auth/me");
      setUser(data);
    } catch {
      Cookies.remove("access_token");
      Cookies.remove("refresh_token");
    } finally {
      setIsLoading(false);
    }
  }, []);

  return { user, isLoading, setUser, fetchUser };
}
