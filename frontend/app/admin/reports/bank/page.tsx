import { requireStaffPage } from "../../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { BankReportWorkspace } from "../../../../components/bank-report";
export default async function Page() {
 await requireStaffPage();

	return <BankReportWorkspace />;
}
