import Shell from "../components/Shell";
import "@fontsource/onest/400.css";
import "@fontsource/onest/600.css";
import "@fontsource/onest/700.css";
import "./globals.css";

export const metadata = { title: "MinuteMind", description: "AI video meeting assistant" };

// Runs before the page is drawn, so there is no flash of the wrong theme.
const setTheme = `try{var t=localStorage.getItem("theme")}catch(e){}
document.documentElement.dataset.theme=t||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")`;

export default function RootLayout({ children }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head><script dangerouslySetInnerHTML={{ __html: setTheme }} /></head>
      <body><Shell>{children}</Shell></body>
    </html>
  );
}
