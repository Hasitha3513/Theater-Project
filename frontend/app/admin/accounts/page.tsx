import { requireStaffPage } from "../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { ManagedGrantInspection } from "../../../components/managed-grant-inspection";
import { AdminReads } from "../../../components/admin-reads";
import { PageHeading } from "../../../components/primitives";
export default async function Page() {
 await requireStaffPage();

	return (
		<>
			<PageHeading
				eyebrow="Internal synthetic administration"
				title="Accounts and audit"
			>
				Current venue-scoped read permissions are enforced by the backend.
			</PageHeading>
			<ManagedGrantInspection />
			<AdminReads />
		</>
	);
}
