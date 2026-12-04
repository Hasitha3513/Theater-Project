import { requireStaffPage } from "../../../../lib/staff-page-authorization";
export const dynamic = "force-dynamic";
import {PackageAdministration} from "../../../../components/packages";
export default async function Page(){
 await requireStaffPage();
return <PackageAdministration/>;}
