"use client";

import { createContext, useContext, useEffect, useState } from "react";
import Cookies from "@/node_modules/@types/js-cookie";
import { useRouter, usePathname } from "next/navigation";
import { apiClient } from "@/lib/api";

interface User {
  id: string;
  email: string;
  full_name: string;
  is_superuser: boolean;
  roles: { name: string }[];
  permissions: string[];
}

interface AuthContextType {
  user: User | null;
  login: (token: string) => void;
  logout: () => void;
  isLoading: boolean;
  hasPermission: (perm: string) => boolean;
  hasRole: (role: string) => boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();
  const pathname = usePathname();

  const fetchMe = async () => {
    try {
      const userData = await apiClient<User>("/auth/me");
      setUser(userData);
    } catch (err) {
      console.error("Failed to fetch user", err);
      Cookies.remove("token");
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    const token = Cookies.get("token");
    if (token) {
      fetchMe();
    } else {
      setIsLoading(false);
    }
  }, []);

  const login = (token: string) => {
    Cookies.set("token", token, { expires: 1 }); // 1 day
    fetchMe().then(() => router.push("/dashboard"));
  };

  const logout = () => {
    Cookies.remove("token");
    setUser(null);
    router.push("/login");
  };

  const hasPermission = (perm: string) => {
    if (!user) return false;
    if (user.is_superuser) return true;
    return user.permissions.includes(perm);
  };

  const hasRole = (role: string) => {
    if (!user) return false;
    if (user.is_superuser) return true;
    return user.roles.some((r) => r.name === role);
  };

  return (
    <AuthContext.Provider
      value={{ user, login, logout, isLoading, hasPermission, hasRole }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
};
