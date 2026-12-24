// Fictional fixture for PPL-36 (not a real Vibe export): images on the Vibe CDN hosts named on Learn.
const hero = "https://res-sdf.cdn.office.net/contoso/inspection-hero.png";
const icon = "https://cdn.hubblecontent.osi.office.net/contoso/site-icon.svg";
export function App() {
  return <img src={hero} alt="Inspection" />;
}
export const siteIcon = icon;
