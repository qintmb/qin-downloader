import type { Metadata } from "next";
import "./styles.css";
import "./platform-icons.css";

export const metadata: Metadata = { title: "Qin Downloader", description: "Download public media from your favorite platforms." };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="en"><body>{children}</body></html>; }
