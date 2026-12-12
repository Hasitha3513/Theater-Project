import { Card, PageHeading } from "../components/primitives";
export default function InformationHome() {
 return <>
  <div className="cinema-hero"><div>
   <PageHeading eyebrow="YOUR MOVIES. YOUR SPACE." title="CineNest is coming soon.">
    We’re preparing a private cinema experience.
   </PageHeading>
   <p>Opening dates, venues, packages and prices will be published here after confirmation.</p>
   <p><strong>Reservations and payments are not available.</strong></p>
   <a className="button button-primary" href="#updates">What to expect</a>
  </div><figure className="cinema-illustration cinema-illustration-hero">
   <img src="/cinema/hero-960.webp" width="1672" height="941" alt="Illustrative cinema concept with navy seating and violet lighting; not a photograph of an operating CineNest venue." />
   <figcaption>Illustrative concept · confirmed venue details coming soon</figcaption>
  </figure></div>
  <section id="updates" aria-label="CineNest updates" className="content-grid">
   <Card title="A cinema experience to look forward to"><p>More information about CineNest will appear here as plans are confirmed.</p></Card>
   <Card title="Please check back for updates"><p>This website does not provide live room availability, accept bookings or collect payments.</p></Card>
  </section>
 </>;
}
