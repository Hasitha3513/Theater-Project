import { headers } from "next/headers";
import { redirect } from "next/navigation";
import { staffPageSession } from "./staff-page-session";

export async function requireStaffPage(): Promise<void> {
 const incoming = await headers();
 const cookies = (incoming.get("cookie") ?? "").split(";").map(v => v.trim()).filter(v => v.startsWith("CINENEST_SESSION="));
 if (cookies.length !== 1 || !/^CINENEST_SESSION=[A-Za-z0-9._~%+\/=-]{1,512}$/.test(cookies[0])) redirect("/admin/login");
 const publicOrigin = process.env.CINENEST_PUBLIC_ORIGIN;
 if (!publicOrigin) throw new Error("Staff workspace unavailable");
 let result: "ALLOW" | "DENY" | "UNAVAILABLE";
 try {
  const origin = new URL(publicOrigin);
  if (origin.protocol !== "https:" || origin.username || origin.password || origin.search || origin.hash || origin.pathname !== "/") throw new Error();
  const request = new Request(new URL("/admin", origin), { headers: incoming });
  result = await staffPageSession(request);
 } catch { throw new Error("Staff workspace unavailable"); }
 if (result === "DENY") redirect("/admin/login");
 if (result !== "ALLOW") throw new Error("Staff workspace unavailable");
}
