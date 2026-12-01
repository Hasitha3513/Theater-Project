import { Card, PageHeading } from "../../../components/primitives";
import { SessionPanel } from "../../../components/session-panel";
export const dynamic = "force-dynamic";
export default function Page() {
	const enabled =
		process.env.CINENEST_FRONTEND_REALM === "staff" &&
		process.env.CINENEST_STAFF_OIDC_ENABLED === "true";
	return (
		<>
			<PageHeading eyebrow="STAFF ACCESS" title="Staff sign-in">
				Use your appointed staff identity. Sign-in does not grant venue or
				financial authority.
			</PageHeading>
			<Card title="Sign in">
				{enabled ? (
					<a href="/oauth2/authorization/cinenest">Continue to staff sign-in</a>
				) : (
					<p>Staff sign-in is not configured.</p>
				)}
			</Card>
			<SessionPanel />
		</>
	);
}
