import React, { useEffect, useState } from 'react';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import RecognizePage from './pages/RecognizePage';
import ModelInfoPage from './pages/ModelInfoPage';
import { checkHealth } from './services/api';

function App() {
  const [activeTab, setActiveTab] = useState('recognize');
  const [modelStatus, setModelStatus] = useState('loading');
  const [theme, setTheme] = useState(() => {
    try {
      return localStorage.getItem('theme') === 'dark' ? 'dark' : 'light';
    } catch {
      return 'light';
    }
  });

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    try {
      localStorage.setItem('theme', theme);
    } catch {
      // Ignore storage errors in restricted environments
    }
  }, [theme]);

  const toggleTheme = () => {
    setTheme((prev) => (prev === 'dark' ? 'light' : 'dark'));
  };

  useEffect(() => {
    let mounted = true;
    const verifyBackend = async () => {
      try {
        const health = await checkHealth();
        if (!mounted) return;
        if (health?.model_ready) {
          setModelStatus('ready');
        } else {
          setModelStatus('not_ready');
        }
      } catch {
        if (mounted) {
          setModelStatus('error');
        }
      }
    };

    verifyBackend();
    return () => {
      mounted = false;
    };
  }, []);

  return (
    <div className="min-h-screen flex flex-col bg-[#FAFAFA] dark:bg-gray-950 text-[#1a1a2e] dark:text-gray-100 transition-colors">
      <Navbar
        activeTab={activeTab}
        onTabChange={setActiveTab}
        modelStatus={modelStatus}
        theme={theme}
        onToggleTheme={toggleTheme}
      />

      <main className="flex-1">
        {activeTab === 'recognize' && <RecognizePage theme={theme} />}
        {activeTab === 'model-info' && <ModelInfoPage />}
      </main>

      <Footer />
    </div>
  );
}

export default App;
