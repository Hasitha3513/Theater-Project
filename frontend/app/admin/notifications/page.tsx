import { requireStaffPage } from "../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { NotificationWorkspace } from "../../../components/notifications";
export default async function Page() {
 await requireStaffPage();

	return <NotificationWorkspace admin />;
}
