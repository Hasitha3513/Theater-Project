import { requireStaffPage } from "../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { RoomBlocking } from "../../../components/room-blocking";
export default async function Page() {
 await requireStaffPage();

	return <RoomBlocking />;
}
