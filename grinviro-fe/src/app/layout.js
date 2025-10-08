import "./globals.css";

export const metadata = {
  title: "Grinviro PBJ",
  description: "Dashboard Approval PBJ",
};

export default function RootLayout({ children }) {
  return (
    <html lang="id">
      <body className="min-h-dvh bg-gray-25 text-black">{children}</body>
    </html>
  );
}
