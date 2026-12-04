import { requireStaffPage } from "../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { InventoryInspection } from "../../../components/inventory";
export default async function Page() {
 await requireStaffPage();

	return <InventoryInspection />;
}
