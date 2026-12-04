import { requireStaffPage } from "../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { PageHeading } from "../../../components/primitives";
import { SessionPanel } from "../../../components/session-panel";
export default async function AdminAccountPage() {
 await requireStaffPage();

	return (
		<>
			<PageHeading
				eyebrow="SERVER-AUTHORITATIVE SESSION"
				title="Account session"
			>
				Account access is separate from administration permissions.
			</PageHeading>
			<SessionPanel />
		</>
	);
}
