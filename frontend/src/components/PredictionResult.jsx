import React from 'react';
import { Sparkles } from 'lucide-react';
import LoadingSpinner from './LoadingSpinner';
import ErrorMessage from './ErrorMessage';

const PredictionResult = ({ prediction, isLoading, error, onRetry }) => {
  if (isLoading) {
    return (
      <div className="rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 p-6 min-h-[200px] flex items-center justify-center transition-colors">
        <LoadingSpinner text="Analyzing digit..." />
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 p-6 transition-colors">
        <ErrorMessage message={error} onRetry={onRetry} />
      </div>
    );
  }

  if (!prediction) {
    return (
      <div className="rounded-xl border border-gray-200 dark:border-gray-800 bg-gray-50/50 dark:bg-gray-900/60 p-8 min-h-[200px] flex flex-col items-center justify-center text-center transition-colors">
        <div className="w-10 h-10 rounded-full bg-gray-100 dark:bg-gray-800 text-gray-400 dark:text-gray-500 flex items-center justify-center mb-3">
          <Sparkles className="w-5 h-5" />
        </div>
        <p className="text-sm font-medium text-gray-700 dark:text-gray-200">No prediction yet</p>
        <p className="text-xs text-gray-500 dark:text-gray-400 mt-1 max-w-xs">
          Draw a digit on the canvas or upload an image, then click Recognize Digit.
        </p>
      </div>
    );
  }

  const confidence = Number(prediction.confidence ?? 0).toFixed(2);

  return (
    <div className="rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 p-6 transition-colors">
      <div className="flex items-center justify-between gap-6">
        <div>
          <span className="text-xs font-medium uppercase tracking-wider text-gray-500 dark:text-gray-400">
            Predicted Digit
          </span>
          <div className="mt-1 text-6xl font-bold text-indigo-600 dark:text-indigo-400 leading-none">
            {prediction.predicted_digit}
          </div>
        </div>

        <div className="flex-1 max-w-xs">
          <div className="flex items-baseline justify-between mb-1.5">
            <span className="text-xs font-medium text-gray-500 dark:text-gray-400">Confidence</span>
            <span className="text-lg font-semibold text-gray-900 dark:text-white">
              {confidence}%
            </span>
          </div>
          <div className="w-full h-2.5 bg-gray-100 dark:bg-gray-800 rounded-full overflow-hidden">
            <div
              className="h-full bg-indigo-600 dark:bg-indigo-500 rounded-full transition-all duration-300"
              style={{ width: `${Math.min(100, Math.max(0, Number(confidence)))}%` }}
            />
          </div>
        </div>
      </div>
    </div>
  );
};

export default PredictionResult;
