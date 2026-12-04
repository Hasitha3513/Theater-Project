import { requireStaffPage } from "../../lib/staff-page-authorization";
import StaffWorkspace from "../../components/staff-workspace";
export const dynamic = "force-dynamic";
export default async function AdminHome() {
 await requireStaffPage();
 return <StaffWorkspace />;
}
