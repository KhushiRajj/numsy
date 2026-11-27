import React, { useRef, useState } from 'react';
import { Pencil, Upload, ScanLine, RotateCcw, Undo2 } from 'lucide-react';
import DrawingCanvas from '../components/DrawingCanvas';
import ImageUploader from '../components/ImageUploader';
import PredictionResult from '../components/PredictionResult';
import ProbabilityChart from '../components/ProbabilityChart';
import { predictDigit, predictFromFile } from '../services/api';

const RecognizePage = ({ theme = 'light' }) => {
  const canvasRef = useRef(null);
  const [inputMode, setInputMode] = useState('draw'); // 'draw' | 'upload'
  const [hasDrawn, setHasDrawn] = useState(false);
  const [canUndo, setCanUndo] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleDrawChange = (drawn) => {
    setHasDrawn(drawn);
    setCanUndo(canvasRef.current?.canUndo?.() ?? drawn);
    if (error) setError(null);
  };

  const handleModeChange = (mode) => {
    if (isLoading) return;
    setInputMode(mode);
    setError(null);
    setPrediction(null);
  };

  const handleUndo = () => {
    if (isLoading) return;
    canvasRef.current?.undo();
    setCanUndo(canvasRef.current?.canUndo?.() ?? false);
  };

  const handleClear = () => {
    if (isLoading) return;
    if (inputMode === 'draw') {
      canvasRef.current?.clearCanvas();
      setHasDrawn(false);
      setCanUndo(false);
    } else {
      setSelectedFile(null);
    }
    setPrediction(null);
    setError(null);
  };

  const handlePredict = async () => {
    if (isLoading) return;

    setError(null);

    if (inputMode === 'draw') {
      if (!canvasRef.current?.hasContent()) {
        setError('Please draw a digit on the canvas before recognizing.');
        return;
      }
    } else {
      if (!selectedFile) {
        setError('Please select an image file to recognize.');
        return;
      }
    }

    setIsLoading(true);
    try {
      let result;
      if (inputMode === 'draw') {
        const imageBase64 = canvasRef.current.getImageData();
        result = await predictDigit(imageBase64);
      } else {
        result = await predictFromFile(selectedFile);
      }
      setPrediction(result);
    } catch (err) {
      setPrediction(null);
      setError(
        typeof err === 'string'
          ? err
          : 'Failed to recognize digit. Please check that the backend is running.'
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-8 sm:py-10">
      {/* Intro */}
      <div className="mb-8">
        <h1 className="text-2xl sm:text-3xl font-bold text-gray-900 dark:text-white tracking-tight">
          Handwritten Digit Recognition
        </h1>
        <p className="mt-1.5 text-sm text-gray-500 dark:text-gray-400">
          Draw or upload a handwritten digit and let a neural network recognize it.
        </p>
      </div>

      {/* Two-Column Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-start">
        {/* LEFT COLUMN — INPUT */}
        <section className="rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 p-6 transition-colors">
          <div className="flex flex-wrap items-center justify-between gap-3 mb-5">
            <h2 className="text-sm font-semibold text-gray-900 dark:text-white">
              {inputMode === 'draw' ? 'Draw a digit' : 'Upload an image'}
            </h2>

            {/* Mode Switcher */}
            <div className="inline-flex rounded-lg border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800 p-0.5">
              <button
                type="button"
                onClick={() => handleModeChange('draw')}
                className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
                  inputMode === 'draw'
                    ? 'bg-white dark:bg-gray-700 text-gray-900 dark:text-white shadow-sm'
                    : 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white'
                }`}
              >
                <Pencil className="w-3.5 h-3.5" />
                Draw
              </button>
              <button
                type="button"
                onClick={() => handleModeChange('upload')}
                className={`flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-md transition-colors ${
                  inputMode === 'upload'
                    ? 'bg-white dark:bg-gray-700 text-gray-900 dark:text-white shadow-sm'
                    : 'text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white'
                }`}
              >
                <Upload className="w-3.5 h-3.5" />
                Upload
              </button>
            </div>
          </div>

          {/* Input Widget */}
          <div className="py-2">
            {inputMode === 'draw' ? (
              <DrawingCanvas ref={canvasRef} onDrawChange={handleDrawChange} />
            ) : (
              <ImageUploader
                selectedFile={selectedFile}
                onFileSelect={(file) => {
                  setSelectedFile(file);
                  setPrediction(null);
                  setError(null);
                }}
                onClear={() => {
                  setSelectedFile(null);
                  setPrediction(null);
                  setError(null);
                }}
              />
            )}
          </div>

          {/* Action Buttons */}
          <div className="mt-6 flex flex-wrap items-center justify-center gap-2.5">
            <button
              type="button"
              onClick={handlePredict}
              disabled={isLoading}
              className="inline-flex items-center justify-center gap-2 px-5 py-2.5 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              <ScanLine className="w-4 h-4" />
              {isLoading ? 'Recognizing...' : 'Recognize Digit'}
            </button>

            {inputMode === 'draw' && (
              <button
                type="button"
                onClick={handleUndo}
                disabled={isLoading || !canUndo}
                className="inline-flex items-center justify-center gap-1.5 px-3.5 py-2.5 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-200 text-sm font-medium hover:bg-gray-50 dark:hover:bg-gray-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
                title="Undo last stroke"
              >
                <Undo2 className="w-4 h-4" />
                Undo
              </button>
            )}

            <button
              type="button"
              onClick={handleClear}
              disabled={isLoading || (inputMode === 'draw' ? !hasDrawn && !prediction : !selectedFile && !prediction)}
              className="inline-flex items-center justify-center gap-1.5 px-3.5 py-2.5 rounded-lg border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-200 text-sm font-medium hover:bg-gray-50 dark:hover:bg-gray-700 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              <RotateCcw className="w-4 h-4" />
              Clear
            </button>
          </div>
        </section>

        {/* RIGHT COLUMN — RESULTS */}
        <section className="space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-gray-900 dark:text-white">
              Prediction Result
            </h2>
            {prediction && (
              <button
                type="button"
                onClick={handleClear}
                className="text-xs font-medium text-indigo-600 dark:text-indigo-400 hover:text-indigo-700 dark:hover:text-indigo-300"
              >
                Clear &amp; try another
              </button>
            )}
          </div>

          <PredictionResult
            prediction={prediction}
            isLoading={isLoading}
            error={error}
            onRetry={handlePredict}
          />

          {prediction?.probabilities && (
            <ProbabilityChart
              probabilities={prediction.probabilities}
              predictedDigit={prediction.predicted_digit}
              isDark={theme === 'dark'}
            />
          )}
        </section>
      </div>
    </div>
  );
};

export default RecognizePage;
