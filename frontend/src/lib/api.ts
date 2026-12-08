const rawEnvBase = (import.meta.env.VITE_API_BASE_URL ?? "").trim().replace(/\/+$/, "");
const isProd = import.meta.env.PROD;

function validateApiBase(): { baseUrl: string | null; configError: string | null } {
  if (!rawEnvBase) {
    if (isProd) {
      return {
        baseUrl: null,
        configError:
          "Backend API URL is not configured (missing VITE_API_BASE_URL in production Netlify build environment).",
      };
    }
    return { baseUrl: "http://localhost:8000", configError: null };
  }

  let parsed: URL;
  try {
    parsed = new URL(rawEnvBase);
  } catch {
    return {
      baseUrl: null,
      configError: `Invalid VITE_API_BASE_URL configuration ("${rawEnvBase}"). Expected a full https:// origin without trailing /api.`,
    };
  }

  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
    return {
      baseUrl: null,
      configError: `Unsupported VITE_API_BASE_URL protocol ("${parsed.protocol}"). Use https:// in production.`,
    };
  }

  if (isProd && (parsed.hostname === "localhost" || parsed.hostname === "127.0.0.1")) {
    return {
      baseUrl: null,
      configError:
        "Production VITE_API_BASE_URL cannot point to localhost. Configure the deployed Render backend URL in Netlify.",
    };
  }

  if (parsed.pathname && parsed.pathname !== "/" && parsed.pathname.toLowerCase().endsWith("/api")) {
    return {
      baseUrl: null,
      configError:
        "VITE_API_BASE_URL must not end with /api. Provide only the backend service origin (e.g. https://service.onrender.com).",
    };
  }

  return { baseUrl: parsed.origin, configError: null };
}

const { baseUrl: API_BASE, configError: API_CONFIG_ERROR } = validateApiBase();

const TOKEN_KEY = "schemepilot_token";
const USER_KEY = "schemepilot_user";

export type ApiErrorCategory =
  | "CONFIG_ERROR"
  | "CORS_OR_NETWORK"
  | "BACKEND_UNAVAILABLE"
  | "AUTH_ERROR"
  | "PERMISSION_ERROR"
  | "NOT_FOUND"
  | "DATABASE_ERROR"
  | "SERVER_ERROR"
  | "CLIENT_ERROR";

export class ApiClientError extends Error {
  category: ApiErrorCategory;
  status?: number;

  constructor(category: ApiErrorCategory, message: string, status?: number) {
    super(message);
    this.name = "ApiClientError";
    this.category = category;
    this.status = status;
  }
}

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredSession(token: string, user: unknown): void {
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

export function clearStoredSession(): void {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
}

export function getApiBaseUrl(): string {
  return API_BASE ?? "Not configured";
}

export function getApiConfigError(): string | null {
  return API_CONFIG_ERROR;
}

function assertApiConfigured(): string {
  if (API_CONFIG_ERROR || !API_BASE) {
    throw new ApiClientError(
      "CONFIG_ERROR",
      API_CONFIG_ERROR || "Backend API URL is not configured."
    );
  }
  return API_BASE;
}

function classifyHttpError(status: number, rawDetail: string): ApiClientError {
  const lower = rawDetail.toLowerCase();

  if (status === 401) {
    return new ApiClientError("AUTH_ERROR", `Authentication failed: ${rawDetail}`, status);
  }
  if (status === 403) {
    return new ApiClientError("PERMISSION_ERROR", `Permission denied: ${rawDetail}`, status);
  }
  if (status === 404) {
    return new ApiClientError("NOT_FOUND", `Endpoint or resource not found: ${rawDetail}`, status);
  }
  if (
    status === 503 ||
    lower.includes("database") ||
    lower.includes("psycopg") ||
    lower.includes("postgres") ||
    lower.includes("sqlite")
  ) {
    return new ApiClientError(
      "DATABASE_ERROR",
      `Database connectivity failure (${status}): ${rawDetail}`,
      status
    );
  }
  if (status >= 500) {
    return new ApiClientError("SERVER_ERROR", `Backend server error (${status}): ${rawDetail}`, status);
  }
  return new ApiClientError("CLIENT_ERROR", rawDetail || `Request failed (${status})`, status);
}

function handleNetworkFailure(base: string): ApiClientError {
  if (typeof navigator !== "undefined" && navigator.onLine === false) {
    return new ApiClientError(
      "BACKEND_UNAVAILABLE",
      "No internet connection detected. Check your network and retry."
    );
  }
  const currentOrigin = typeof window !== "undefined" ? window.location.origin : "this origin";
  return new ApiClientError(
    "CORS_OR_NETWORK",
    `Unable to reach backend API (${base}). The Render service may be unavailable/sleeping, or CORS does not allow ${currentOrigin}.`
  );
}

export async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const base = assertApiConfigured();
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  const token = getStoredToken();
  const headers = new Headers(init.headers || {});
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (!(init.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  let res: Response;
  try {
    res = await fetch(`${base}${normalizedPath}`, {
      ...init,
      headers,
    });
  } catch {
    throw handleNetworkFailure(base);
  }

  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const errBody = await res.json();
      detail = errBody.detail || errBody.message || detail;
    } catch {
      // keep status text if body is non-JSON
    }
    throw classifyHttpError(res.status, detail);
  }

  if (res.status === 204) {
    return undefined as T;
  }
  return res.json() as Promise<T>;
}

export async function downloadPdf(path: string, filename: string): Promise<void> {
  const base = assertApiConfigured();
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  const token = getStoredToken();
  const headers: HeadersInit = {};
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  let res: Response;
  try {
    res = await fetch(`${base}${normalizedPath}`, { headers });
  } catch {
    throw handleNetworkFailure(base);
  }

  if (!res.ok) {
    let detail = `Failed to export PDF (${res.status})`;
    try {
      const errBody = await res.json();
      detail = errBody.detail || detail;
    } catch {
      // ignore
    }
    throw classifyHttpError(res.status, detail);
  }
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export interface BackendConnectivityResult {
  status: "connected" | "misconfigured" | "unreachable" | "db_error" | "error";
  message: string;
  aiMode?: string;
  databaseStatus?: string;
  databaseDialect?: string;
}

export async function checkBackendConnectivity(): Promise<BackendConnectivityResult> {
  if (API_CONFIG_ERROR || !API_BASE) {
    return {
      status: "misconfigured",
      message: API_CONFIG_ERROR || "VITE_API_BASE_URL is not configured.",
    };
  }

  try {
    const res = await fetch(`${API_BASE}/health`, { method: "GET" });
    const data = await res.json().catch(() => ({}));
    if (res.ok && data.status === "ok") {
      return {
        status: "connected",
        message: `API Connected (${data.database_dialect || "db"})`,
        aiMode: data.ai_mode,
        databaseStatus: data.database_status,
        databaseDialect: data.database_dialect,
      };
    }
    if (res.status === 503 || data.database_status === "disconnected") {
      return {
        status: "db_error",
        message: "Backend reachable, but database connectivity failed (503).",
        databaseStatus: "disconnected",
      };
    }
    return {
      status: "error",
      message: data.detail || `Backend returned HTTP ${res.status}`,
    };
  } catch {
    return {
      status: "unreachable",
      message: `Backend unreachable or CORS blocked (${API_BASE})`,
    };
  }
}
