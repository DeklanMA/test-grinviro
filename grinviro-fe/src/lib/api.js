const BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";
const isBrowser = typeof window !== "undefined";

function lsGet(key) {
  if (!isBrowser) return null;
  try { return window.localStorage.getItem(key); } catch { return null; }
}
function lsSet(key, val) {
  if (!isBrowser) return;
  try { window.localStorage.setItem(key, val); } catch {}
}
function lsRemove(key) {
  if (!isBrowser) return;
  try { window.localStorage.removeItem(key); } catch {}
}

export function setToken(token, role) {
  lsSet("token", token);
  lsSet("role", role);
}
export function getToken() {
  return lsGet("token");
}
export function getRole() {
  return lsGet("role");
}
export function clearAuth() {
  lsRemove("token");
  lsRemove("role");
}

function authHeaders() {
  const t = getToken();
  return t ? { Authorization: `Bearer ${t}` } : {};
}

export function buildUrl(path, params) {
  const url = new URL(`${BASE_URL}${path}`);
  if (params && typeof params === "object") {
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") url.searchParams.set(k, String(v));
    });
  }
  return url.toString();
}

export async function login(email, password) {
  const res = await fetch(`${BASE_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getDashboard(pbjId) {
  const token = getToken();
  if (!token) throw new Error("Unauthorized");
  const url = buildUrl("/dashboard/", pbjId ? { pbj_id: pbjId } : undefined);
  const res = await fetch(url, { headers: authHeaders() });
  if (res.status === 401) {
    clearAuth();
    throw new Error("Unauthorized");
  }
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function approveItem(itemId, body) {
  const res = await fetch(`${BASE_URL}/approval/item/${itemId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json", ...authHeaders() },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function downloadWithAuth(url, filename) {
  if (!isBrowser) throw new Error("Download only available in browser");
  const res = await fetch(url, { headers: authHeaders() });
  if (!res.ok) {
    const msg = await res.text().catch(() => "");
    throw new Error(`Gagal download: ${res.status} ${msg}`);
  }
  const blob = await res.blob();
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(link.href);
}

export async function getPbjOptions(query) {
  const url = buildUrl("/dashboard/pbj-options", query ? { q: query } : undefined);
  const res = await fetch(url, { headers: { "Content-Type": "application/json", ...authHeaders() } });
  if (res.status === 401) { clearAuth(); throw new Error("Unauthorized"); }
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

// ---- EXPORT
export async function exportAllPbj(pbjId) {
  const url = buildUrl("/pbj/export-all", pbjId ? { pbj_id: pbjId } : undefined);
  const suffix = pbjId ? `_PBJ-${pbjId}` : "";
  await downloadWithAuth(url, `Rekap_PBJ_Filtered${suffix}.xlsx`);
}

export async function exportPbj(pbjId) {
  if (!pbjId) throw new Error("pbjId wajib diisi");
  const url = `${BASE_URL}/pbj/${pbjId}/export`;
  await downloadWithAuth(url, `PBJ_${pbjId}.xlsx`);
}


export async function uploadBoq(file) {
  if (!file) throw new Error("Pilih file .xlsx terlebih dulu");
  const form = new FormData();
  form.append("file", file); 

 
  const res = await fetch(`${BASE_URL}/boq/upload`, {
    method: "POST",
    headers: { ...authHeaders() },
    body: form,
  });

  if (res.status === 401) {
    clearAuth();
    throw new Error("Unauthorized");
  }
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(txt || "Gagal upload BOQ");
  }
  return res.json(); 
}