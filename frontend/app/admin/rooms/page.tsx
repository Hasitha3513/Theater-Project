import { requireStaffPage } from "../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { RoomCatalog } from "../../../components/rooms";
export default async function Page() {
 await requireStaffPage();
 return <RoomCatalog admin />; }
