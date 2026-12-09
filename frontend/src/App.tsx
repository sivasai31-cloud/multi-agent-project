import { BrowserRouter, Routes, Route, useLocation } from 'react-router-dom';
import { MotionConfig, AnimatePresence, motion } from 'framer-motion';
import { Navbar } from './components/Navbar';
import { Footer } from './components/Footer';
import { LandingPage } from './pages/LandingPage';
import { TripCreationPage } from './pages/TripCreationPage';
import { AgentDashboardPage } from './pages/AgentDashboardPage';
import { TravelResultsPage } from './pages/TravelResultsPage';
import { TripManagementPage } from './pages/TripManagementPage';

function AnimatedRoutes() {
  const location = useLocation();

  return (
    <AnimatePresence mode="wait">
      <motion.div
        key={location.pathname}
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -8 }}
        transition={{ duration: 0.25, ease: 'easeOut' }}
      >
        <Routes location={location}>
          <Route path="/" element={<LandingPage />} />
          <Route path="/plan" element={<TripCreationPage />} />
          <Route path="/agents/:tripId" element={<AgentDashboardPage />} />
          <Route path="/results/:tripId" element={<TravelResultsPage />} />
          <Route path="/manage/:tripId" element={<TripManagementPage />} />
        </Routes>
      </motion.div>
    </AnimatePresence>
  );
}

export function App() {
  return (
    <MotionConfig reducedMotion="user">
      <BrowserRouter>
        <div className="min-h-screen flex flex-col bg-[#F5F7F6] dark:bg-[#0B1420] text-[#101C2C] dark:text-[#F5F7F6] transition-colors duration-200">
          <Navbar />
          <main className="flex-1">
            <AnimatedRoutes />
          </main>
          <Footer />
        </div>
      </BrowserRouter>
    </MotionConfig>
  );
}

export default App;
