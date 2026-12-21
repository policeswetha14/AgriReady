import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AgriReady | Scheme eligibility",
  description: "Agricultural scheme eligibility recommendation system",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
