import "./globals.css";
import Nav from "./nav";
export const metadata = { title: "Document assistant" };
export default function Layout({ children }: { children: React.ReactNode }) {
  return (<html lang="en"><head>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Source+Sans+3:wght@400;600&family=Source+Serif+4:wght@400;600&display=swap" />
  </head><body><Nav /><main className="mx-auto max-w-5xl p-4">{children}</main></body></html>);
}
