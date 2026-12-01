import { forwardStaffOidc } from "../../../../../lib/staff-oidc-backend";
export const dynamic = "force-dynamic";
export function GET(request: Request) {
	return forwardStaffOidc(request, "callback");
}
