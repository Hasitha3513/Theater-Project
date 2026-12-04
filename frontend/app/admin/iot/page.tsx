import { requireStaffPage } from "../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import { IotWorkspace } from "../../../components/iot";
export default async function Page(){
 await requireStaffPage();
return <IotWorkspace/>;}
