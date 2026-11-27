import React from 'react';

const StatusIndicator = ({ status }) => {
  const config = {
    ready: {
      dot: 'bg-emerald-500',
      text: 'Model Ready',
      textColor: 'text-emerald-700 dark:text-emerald-400',
    },
    loading: {
      dot: 'bg-amber-400 animate-pulse',
      text: 'Checking...',
      textColor: 'text-amber-700 dark:text-amber-400',
    },
    not_ready: {
      dot: 'bg-amber-500',
      text: 'Model Not Trained',
      textColor: 'text-amber-700 dark:text-amber-400',
    },
    error: {
      dot: 'bg-red-500',
      text: 'Backend Offline',
      textColor: 'text-red-700 dark:text-red-400',
    },
  };

  const current = config[status] || config.loading;

  return (
    <div
      className="flex items-center gap-2 px-2.5 py-1 rounded-full border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800 transition-colors"
      title={`Backend status: ${current.text}`}
    >
      <span className={`w-2 h-2 rounded-full ${current.dot}`} />
      <span className={`text-xs font-medium ${current.textColor}`}>
        {current.text}
      </span>
    </div>
  );
};

export default StatusIndicator;
