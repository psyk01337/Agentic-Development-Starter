import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "Notes",
  description: "A sample app that saves and lists notes.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="min-h-full">{children}</body>
    </html>
  );
}
