import { requireStaffPage } from "../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { OperationsWorkspace } from "../../../components/operations";
export default async function Page() {
 await requireStaffPage();

	return <OperationsWorkspace />;
}
