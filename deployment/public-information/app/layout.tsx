import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";
import "../styles/breakpoints.css";
export const metadata: Metadata = {
 title: "CineNest | Coming Soon",
 description: "CineNest is coming soon. Confirmed venue and cinema experience information will be published here. Reservations and payments are not available.",
 robots: { index: true, follow: true },
};
export default function Layout({children}:{children:ReactNode}) {
 return <html lang="en"><body><div className="app-shell customer-shell"><div className="shell-body"><header className="topbar"><a className="brand-link brand" href="/" aria-label="CineNest home"><span className="brand-mark" aria-hidden="true">◉</span><span>CineNest<small>Your private cinema experience</small></span></a></header><main id="main-content" className="page-content">{children}</main><footer className="shell-footer"><p>CineNest · Coming soon</p></footer></div></div></body></html>;
}
