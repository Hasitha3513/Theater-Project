import { requireStaffPage } from "../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { Examples } from "../../../components/examples";
import { PageHeading } from "../../../components/primitives";
export default async function ComponentsPage() {
 await requireStaffPage();

	return (
		<>
			<PageHeading eyebrow="SHARED FOUNDATION" title="UI examples">
				Reusable controls and states, with explicitly synthetic layout examples.
			</PageHeading>
			<Examples />
		</>
	);
}
