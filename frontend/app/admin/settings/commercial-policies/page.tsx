import { requireStaffPage } from "../../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { CommercialPolicies } from "../../../../components/commercial-policies";
export default async function Page() {
 await requireStaffPage();

	return <CommercialPolicies />;
}
