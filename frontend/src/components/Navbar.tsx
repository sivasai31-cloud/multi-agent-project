import { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Compass, Menu, X, ArrowRight, Sun, Moon } from 'lucide-react';

export function Navbar() {
  const [dark, setDark] = useState<boolean>(() => {
    const saved = localStorage.getItem('intellitrip-theme');
    if (saved) return saved === 'dark';
    return window.matchMedia('(prefers-color-scheme: dark)').matches;
  });
  const [scrolled, setScrolled] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [signInOpen, setSignInOpen] = useState(false);
  const [signedInEmail, setSignedInEmail] = useState<string>(() => localStorage.getItem('intellitrip-user') || '');
  const [emailInput, setEmailInput] = useState('');

  const location = useLocation();
  const navigate = useNavigate();
  const isHome = location.pathname === '/';
  const lastTripId = localStorage.getItem('voyageai-last-trip');

  useEffect(() => {
    const root = document.documentElement;
    if (dark) {
      root.classList.add('dark');
      localStorage.setItem('intellitrip-theme', 'dark');
    } else {
      root.classList.remove('dark');
      localStorage.setItem('intellitrip-theme', 'light');
    }
  }, [dark]);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 36);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  const scrollToSection = (id: string) => {
    setMobileOpen(false);
    if (!isHome) {
      navigate(`/#${id}`);
      setTimeout(() => {
        document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' });
      }, 120);
      return;
    }
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' });
  };

  const navTextClass =
    isHome && !scrolled
      ? 'text-white/90 hover:text-[#42D6C3]'
      : 'text-[#101C2C]/80 hover:text-[#101C2C] dark:text-white/80 dark:hover:text-[#42D6C3]';

  const handleSignIn = (e: React.FormEvent) => {
    e.preventDefault();
    if (!emailInput.trim()) return;
    localStorage.setItem('intellitrip-user', emailInput.trim());
    setSignedInEmail(emailInput.trim());
    setSignInOpen(false);
  };

  return (
    <>
      <header className="fixed top-4 left-0 right-0 z-50 px-4 sm:px-6 lg:px-8 pointer-events-none">
        <div
          className={`max-w-7xl mx-auto rounded-[18px] px-5 sm:px-7 h-16 flex items-center justify-between transition-all duration-300 pointer-events-auto ${
            isHome && !scrolled
              ? 'bg-transparent border border-transparent'
              : 'glass-light'
          }`}
        >
          {/* Logo */}
          <Link to="/" className="flex items-center gap-3 group">
            <div
              className={`w-9 h-9 rounded-[12px] flex items-center justify-center transition-colors ${
                isHome && !scrolled
                  ? 'bg-white/15 text-[#42D6C3] border border-white/20'
                  : 'bg-[#101C2C] text-[#42D6C3]'
              }`}
            >
              <Compass className="w-4.5 h-4.5" strokeWidth={1.8} />
            </div>
            <span
              className={`font-heading text-lg font-bold tracking-tight transition-colors ${
                isHome && !scrolled ? 'text-white' : 'text-[#101C2C] dark:text-white'
              }`}
            >
              IntelliTrip <span className="text-[#42D6C3]">AI</span>
            </span>
          </Link>

          {/* Desktop Links */}
          <nav className="hidden lg:flex items-center gap-7 text-sm font-medium">
            <button
              onClick={() => scrollToSection('discover')}
              className={`transition-colors cursor-pointer ${navTextClass}`}
            >
              Discover
            </button>
            <button
              onClick={() => scrollToSection('destinations')}
              className={`transition-colors cursor-pointer ${navTextClass}`}
            >
              Destinations
            </button>
            <button
              onClick={() => scrollToSection('how-it-works')}
              className={`transition-colors cursor-pointer ${navTextClass}`}
            >
              How it works
            </button>
            <Link
              to={lastTripId ? `/manage/${lastTripId}` : '/manage/saved'}
              className={`transition-colors ${navTextClass}`}
            >
              My Trips
            </Link>
          </nav>

          {/* Actions */}
          <div className="hidden lg:flex items-center gap-3.5">
            <button
              onClick={() => setDark((d) => !d)}
              aria-label="Toggle dark mode"
              title={dark ? 'Switch to light mode' : 'Switch to dark mode'}
              className={`p-2 rounded-[12px] border transition-colors cursor-pointer ${
                isHome && !scrolled
                  ? 'border-white/20 text-white hover:border-[#42D6C3] hover:text-[#42D6C3]'
                  : 'border-[#101C2C]/15 dark:border-white/15 text-[#101C2C] dark:text-white hover:border-[#42D6C3] hover:text-[#42D6C3]'
              }`}
            >
              {dark ? <Sun className="w-4 h-4 text-[#42D6C3]" /> : <Moon className="w-4 h-4" />}
            </button>

            {signedInEmail ? (
              <button
                onClick={() => {
                  localStorage.removeItem('intellitrip-user');
                  setSignedInEmail('');
                }}
                className={`text-xs font-medium px-3 py-1.5 rounded-[12px] border transition-colors cursor-pointer ${
                  isHome && !scrolled
                    ? 'border-white/20 text-white/90 hover:border-[#42D6C3]'
                    : 'border-[#101C2C]/15 text-[#101C2C] hover:border-[#42D6C3]'
                }`}
                title="Click to sign out"
              >
                {signedInEmail}
              </button>
            ) : (
              <button
                onClick={() => setSignInOpen(true)}
                className={`text-sm font-medium transition-colors cursor-pointer ${navTextClass}`}
              >
                Sign In
              </button>
            )}

            <button
              onClick={() => scrollToSection('planner')}
              className="group inline-flex items-center gap-2 px-5 py-2.5 rounded-[14px] bg-[#101C2C] text-white text-sm font-semibold hover:bg-[#101C2C]/90 border border-[#42D6C3]/30 hover:border-[#42D6C3] hover:shadow-[0_0_24px_rgba(66,214,195,0.25)] transition-all cursor-pointer"
            >
              Start Planning
              <ArrowRight className="w-4 h-4 text-[#42D6C3] group-hover:translate-x-0.5 transition-transform" />
            </button>
          </div>

          {/* Mobile Toggle */}
          <div className="lg:hidden flex items-center gap-2">
            <button
              onClick={() => setDark((d) => !d)}
              aria-label="Toggle dark mode"
              className={`p-2 rounded-[12px] ${
                isHome && !scrolled ? 'text-white' : 'text-[#101C2C] dark:text-white'
              }`}
            >
              {dark ? <Sun className="w-4 h-4 text-[#42D6C3]" /> : <Moon className="w-4 h-4" />}
            </button>
            <button
              onClick={() => setMobileOpen((o) => !o)}
              className={`p-2 rounded-[12px] ${
                isHome && !scrolled ? 'text-white' : 'text-[#101C2C] dark:text-white'
              }`}
              aria-label="Toggle Menu"
            >
              {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>

        {/* Mobile Drawer */}
        {mobileOpen && (
          <div className="lg:hidden mt-2 max-w-7xl mx-auto rounded-[18px] glass-light p-5 space-y-3 pointer-events-auto">
            <button
              onClick={() => scrollToSection('discover')}
              className="block w-full text-left py-2 text-sm font-medium text-[#101C2C]"
            >
              Discover
            </button>
            <button
              onClick={() => scrollToSection('destinations')}
              className="block w-full text-left py-2 text-sm font-medium text-[#101C2C]"
            >
              Destinations
            </button>
            <button
              onClick={() => scrollToSection('how-it-works')}
              className="block w-full text-left py-2 text-sm font-medium text-[#101C2C]"
            >
              How it works
            </button>
            <Link
              to={lastTripId ? `/manage/${lastTripId}` : '/manage/saved'}
              onClick={() => setMobileOpen(false)}
              className="block py-2 text-sm font-medium text-[#101C2C]"
            >
              My Trips
            </Link>
            <div className="pt-2 border-t border-[#101C2C]/10 flex items-center justify-between gap-3">
              <button
                onClick={() => {
                  setMobileOpen(false);
                  setSignInOpen(true);
                }}
                className="text-sm font-medium text-[#84919C]"
              >
                {signedInEmail || 'Sign In'}
              </button>
              <button
                onClick={() => scrollToSection('planner')}
                className="px-4 py-2 rounded-[14px] bg-[#101C2C] text-white text-sm font-semibold"
              >
                Start Planning
              </button>
            </div>
          </div>
        )}
      </header>

      {/* Minimal Sign-In Modal */}
      {signInOpen && (
        <div className="fixed inset-0 z-50 bg-[#101C2C]/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-md rounded-[22px] bg-white border border-[#101C2C]/10 p-7 shadow-2xl space-y-5">
            <div className="flex items-center justify-between">
              <h3 className="font-heading text-xl font-bold text-[#101C2C]">
                Sign in to IntelliTrip AI
              </h3>
              <button
                onClick={() => setSignInOpen(false)}
                className="text-[#84919C] hover:text-[#101C2C]"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <p className="text-sm text-[#84919C]">
              Save your multi-agent itineraries and access them across sessions.
            </p>
            <form onSubmit={handleSignIn} className="space-y-4">
              <input
                type="email"
                required
                value={emailInput}
                onChange={(e) => setEmailInput(e.target.value)}
                placeholder="you@domain.com"
                className="w-full px-4 py-3 rounded-[14px] border border-[#101C2C]/15 bg-[#F5F7F6] text-sm text-[#101C2C] focus:border-[#42D6C3] outline-none"
              />
              <button
                type="submit"
                className="w-full py-3 rounded-[14px] bg-[#101C2C] text-white text-sm font-semibold hover:border-[#42D6C3] border border-transparent transition-all"
              >
                Continue
              </button>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
