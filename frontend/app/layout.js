import { GeistSans } from 'geist/font/sans';
import { GeistMono } from 'geist/font/mono';
import './globals.css';
import NavBar from '../components/layout/NavBar';
import Footer from '../components/layout/Footer';

export const metadata = {
  title: 'CIN & LLPIN Checker',
  description: 'Check the format of Indian company and LLP identifiers.',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en" className={`${GeistSans.variable} ${GeistMono.variable}`}>
      <body><a href="#main-content" className="skip-link">Skip to content</a><NavBar />{children}<Footer /></body>
    </html>
  );
}
