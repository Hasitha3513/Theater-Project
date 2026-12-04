import { requireStaffPage } from "../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { HardwareManagement } from "../../../components/hardware-management";
export default async function Page() {
 await requireStaffPage();

	return <HardwareManagement />;
}
