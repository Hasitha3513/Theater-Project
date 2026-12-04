import { requireStaffPage } from "../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { RefundWorkspace } from "../../../components/refunds";
export default async function Page(){
 await requireStaffPage();
return <RefundWorkspace finance={true}/>;}
