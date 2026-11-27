import React from 'react';
import { Moon, ScanLine, Sun } from 'lucide-react';
import StatusIndicator from './StatusIndicator';

const Navbar = ({ activeTab, onTabChange, modelStatus, theme, onToggleTheme }) => {
  const tabs = [
    { id: 'recognize', label: 'Recognize' },
    { id: 'model-info', label: 'Model Information' },
  ];

  const isDark = theme === 'dark';

  return (
    <header className="sticky top-0 z-50 bg-white/95 dark:bg-gray-900/95 backdrop-blur-sm border-b border-gray-200 dark:border-gray-800 transition-colors">
      <div className="max-w-6xl mx-auto px-4 sm:px-6">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Brand */}
          <button
            type="button"
            onClick={() => onTabChange('recognize')}
            className="flex items-center gap-2.5 text-left focus:outline-none"
          >
            <div className="w-8 h-8 rounded-lg bg-indigo-600 text-white flex items-center justify-center">
              <ScanLine className="w-4 h-4" />
            </div>
            <div>
              <span className="text-base font-semibold text-gray-900 dark:text-white tracking-tight block leading-tight">
                numsy
              </span>
              <span className="text-xs text-gray-500 dark:text-gray-400 hidden sm:block leading-tight">
                Handwritten Digit Recognition
              </span>
            </div>
          </button>

          {/* Navigation Tabs (Desktop) */}
          <nav className="hidden md:flex items-center gap-1" aria-label="Main navigation">
            {tabs.map((tab) => {
              const isActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => onTabChange(tab.id)}
                  className={`px-3.5 py-2 text-sm font-medium rounded-lg transition-colors ${
                    isActive
                      ? 'text-indigo-600 dark:text-indigo-400 bg-indigo-50 dark:bg-indigo-950/60'
                      : 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white hover:bg-gray-50 dark:hover:bg-gray-800'
                  }`}
                >
                  {tab.label}
                </button>
              );
            })}
          </nav>

          {/* Right Controls: Theme Toggle & Status Indicator */}
          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={onToggleTheme}
              aria-label={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
              title={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
              className="p-2 rounded-lg border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800 text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
            >
              {isDark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </button>
            <StatusIndicator status={modelStatus} />
          </div>
        </div>

        {/* Navigation Tabs (Mobile) */}
        <nav className="flex md:hidden items-center gap-1 pb-2 overflow-x-auto" aria-label="Mobile navigation">
          {tabs.map((tab) => {
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => onTabChange(tab.id)}
                className={`px-3 py-1.5 text-xs font-medium rounded-md whitespace-nowrap transition-colors ${
                  isActive
                    ? 'text-indigo-600 dark:text-indigo-400 bg-indigo-50 dark:bg-indigo-950/60'
                    : 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white'
                }`}
              >
                {tab.label}
              </button>
            );
          })}
        </nav>
      </div>
    </header>
  );
};

export default Navbar;
