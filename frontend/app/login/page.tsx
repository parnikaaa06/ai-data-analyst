"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { LoginCard } from "../../components/LoginCard";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function LoginPage() {
  const router = useRouter();
  const [username, setUsername] = useState("analyst");
  const [password, setPassword] = useState("pass123");
  const [status, setStatus] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (typeof window !== "undefined" && window.localStorage.getItem("ai_data_analyst_token")) {
      router.replace("/dashboard");
    }
  }, [router]);

  const handleLogin = async () => {
    setIsLoading(true);
    setStatus("Signing in...");

    try {
      const response = await fetch(`${API_URL}/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
      });

      if (!response.ok) {
        const error = await response.json();
        setStatus(`Login failed: ${error.detail || response.statusText}`);
        setIsLoading(false);
        return;
      }

      const body = await response.json();
      window.localStorage.setItem("ai_data_analyst_token", body.access_token);
      router.push("/dashboard");
    } catch (error) {
      setStatus("Unable to reach the backend. Confirm the API is running.");
      setIsLoading(false);
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-50 px-4 py-10">
      <LoginCard
        username={username}
        password={password}
        status={status}
        isLoading={isLoading}
        onUsernameChange={setUsername}
        onPasswordChange={setPassword}
        onSubmit={handleLogin}
      />
    </main>
  );
}
