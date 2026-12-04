import { originFetch } from "./serverless-origin";
import { staffTransport } from "./staff-oidc-backend";

// Server-only presentation check. Every data operation still requires backend authorization.
export async function staffPageSession(request: Request): Promise<"ALLOW" | "DENY" | "UNAVAILABLE"> {
 if (typeof window !== "undefined") return "UNAVAILABLE";
 try {
  const cookies = (request.headers.get("cookie") ?? "").split(";").map(v => v.trim()).filter(v => v.startsWith("CINENEST_SESSION="));
  if (cookies.length !== 1 || !/^CINENEST_SESSION=[A-Za-z0-9._~%+\/=-]{1,512}$/.test(cookies[0])) return "DENY";
  const { backend } = staffTransport(request);
  const response = await originFetch(new URL("/api/session/staff", backend), {
   method: "GET", headers: { Accept: "application/json", Cookie: cookies[0] },
   cache: "no-store", redirect: "manual", signal: AbortSignal.timeout(5000),
  });
  if (response.status === 401 || response.status === 403) return "DENY";
  if (response.status !== 204 || response.headers.get("set-cookie") ||
      !/(?:^|,)\s*(?:private|no-store)(?:\s|,|$)/i.test(response.headers.get("cache-control") ?? "") ||
      !(response.headers.get("cache-control") ?? "").includes("no-store")) return "UNAVAILABLE";
  return "ALLOW";
 } catch { return "UNAVAILABLE"; }
}
