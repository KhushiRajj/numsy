import React from 'react';

const Footer = () => {
  return (
    <footer className="border-t border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 mt-auto transition-colors">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-5 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-gray-500 dark:text-gray-400">
        <span className="font-medium text-gray-700 dark:text-gray-200">
          numsy &middot; Handwritten Digit Recognition
        </span>
        <span>
          Built with TensorFlow, FastAPI &amp; React &middot; {new Date().getFullYear()}
        </span>
      </div>
    </footer>
  );
};

export default Footer;
