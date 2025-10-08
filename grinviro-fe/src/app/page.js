"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { getToken } from "@/lib/api";

export default function Home() {
  const router = useRouter();

  useEffect(() => {
    // cek token di client
    const token = getToken();
    if (token) {
      router.replace("/dashboard");
    } else {
      router.replace("/login");
    }
  }, [router]);

  // loading state sederhana saat redirect
  return (
    <main className="grid min-h-dvh place-items-center bg-gradient-to-br from-slate-50 to-slate-100">
      <div className="rounded-2xl border bg-white px-6 py-4 shadow-sm text-sm text-gray-600">
        Memeriksa sesi…
      </div>
    </main>
  );
}
