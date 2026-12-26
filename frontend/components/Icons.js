const Svg = ({ children }) => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
    strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{children}</svg>
);
export const MenuIcon = () => <Svg><path d="M4 7h16M8 12h12M4 17h16" /></Svg>;
export const SendIcon = () => <Svg><path d="M12 19V5M6 11l6-6 6 6" /></Svg>;
export const ThemeIcon = () => <Svg><circle cx="12" cy="12" r="8" /><path d="M12 4a8 8 0 0 1 0 16Z" fill="currentColor" /></Svg>;

export const APP_NAME = "MinuteMind";
export function Brand({ big }) {
  return (
    <div className={`brand ${big ? "big" : ""}`}>
      <svg viewBox="0 0 32 32" aria-hidden="true">
        <rect width="32" height="32" rx="10" fill="var(--accent)" />
        <path d="M8 13v6M13 9v14M18 12v8M23 15v2" stroke="var(--on)" strokeWidth="2.6" strokeLinecap="round" />
      </svg>
      <span>{APP_NAME}</span>
    </div>
  );
}
