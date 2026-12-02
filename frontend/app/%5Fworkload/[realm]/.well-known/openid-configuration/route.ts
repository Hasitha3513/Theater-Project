import { originMetadata } from "../../../../../lib/serverless-origin";
export const dynamic = "force-dynamic";
export async function GET(
	request: Request,
	context: { params: Promise<{ realm: string }> },
) {
	return originMetadata(request, (await context.params).realm, "discovery");
}
