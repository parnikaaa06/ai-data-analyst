"use client";
import { Lock, User } from "lucide-react";

type LoginCardProps = {
  username: string;
  password: string;
  status: string;
  isLoading: boolean;
  onUsernameChange: (value: string) => void;
  onPasswordChange: (value: string) => void;
  onSubmit: () => void;
};

export function LoginCard({
  username,
  password,
  status,
  isLoading,
  onUsernameChange,
  onPasswordChange,
  onSubmit,
}: LoginCardProps) {
  return (
    <div className="w-full max-w-md rounded-[2rem] border border-slate-200 bg-white p-10 shadow-sm">
      <div className="mb-8 text-center">
        <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-3xl bg-slate-900 text-white shadow-sm">
          <Lock className="h-6 w-6" />
        </div>
        <h1 className="mt-6 text-3xl font-semibold text-slate-900">AI Data Analyst</h1>
        <p className="mt-2 text-sm text-slate-500">Sign in to continue to your analytics workspace.</p>
      </div>

      <div className="space-y-5">
        <label className="block text-sm font-medium text-slate-700">Username</label>
        <div className="flex items-center gap-3 rounded-3xl border border-slate-200 bg-slate-50 px-4 py-3">
          <User className="h-4 w-4 text-slate-400" />
          <input
            value={username}
            onChange={(event) => onUsernameChange(event.target.value)}
            className="w-full bg-transparent text-slate-900 outline-none"
            placeholder="analyst"
          />
        </div>

        <label className="block text-sm font-medium text-slate-700">Password</label>
        <div className="flex items-center gap-3 rounded-3xl border border-slate-200 bg-slate-50 px-4 py-3">
          <Lock className="h-4 w-4 text-slate-400" />
          <input
            type="password"
            value={password}
            onChange={(event) => onPasswordChange(event.target.value)}
            className="w-full bg-transparent text-slate-900 outline-none"
            placeholder="pass123"
          />
        </div>

        <button
          type="button"
          onClick={onSubmit}
          disabled={isLoading}
          className="inline-flex w-full items-center justify-center rounded-3xl bg-slate-900 px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isLoading ? "Signing in..." : "Sign in"}
        </button>
      </div>

      <p className="mt-6 text-center text-sm text-slate-500">{status || "Use analyst / pass123 to login."}</p>
    </div>
  );
}
