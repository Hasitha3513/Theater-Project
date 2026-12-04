import { requireStaffPage } from "../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { BannerAdmin } from "../../../components/banners";
export default async function Page() {
 await requireStaffPage();

	return <BannerAdmin />;
}
