import React, { useEffect, useState } from 'react';
import { getModelInfo, getMetrics } from '../services/api';
import { API_BASE_URL } from '../utils/constants';
import LoadingSpinner from './LoadingSpinner';
import ErrorMessage from './ErrorMessage';

const ModelInformation = () => {
  const [modelInfo, setModelInfo] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [infoData, metricsData] = await Promise.all([
        getModelInfo(),
        getMetrics(),
      ]);
      setModelInfo(infoData);
      setMetrics(metricsData);
    } catch (err) {
      setError(
        typeof err === 'string'
          ? err
          : 'Could not load model information from the backend.'
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  if (loading) {
    return <LoadingSpinner text="Loading model information..." />;
  }

  if (error) {
    return <ErrorMessage message={error} onRetry={fetchData} />;
  }

  const defaultLayers = [
    { name: 'flatten', type: 'Flatten', output_shape: '(None, 784)', parameters: 0, activation: '—' },
    { name: 'dense_128', type: 'Dense', output_shape: '(None, 128)', parameters: 100480, activation: 'relu' },
    { name: 'dense_64', type: 'Dense', output_shape: '(None, 64)', parameters: 8256, activation: 'relu' },
    { name: 'output', type: 'Dense', output_shape: '(None, 10)', parameters: 650, activation: 'softmax' },
  ];

  const layers = modelInfo?.layers?.length ? modelInfo.layers : defaultLayers;
  const metricsAvailable = Boolean(metrics?.available);

  const formatPct = (val) =>
    val !== undefined && val !== null ? `${(val * 100).toFixed(2)}%` : 'N/A';

  const formatNum = (val) =>
    val !== undefined && val !== null ? Number(val).toFixed(4) : 'N/A';

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white tracking-tight">
          Model Information &amp; Evaluation
        </h1>
        <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
          Architecture details, training configuration, and real evaluation metrics from the MNIST test set.
        </p>
      </div>

      {/* Dataset & Training Configuration */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <section className="rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 p-6 transition-colors">
          <h2 className="text-sm font-semibold text-gray-900 dark:text-white mb-4">
            Dataset Specification
          </h2>
          <dl className="space-y-2.5 text-sm">
            <div className="flex justify-between">
              <dt className="text-gray-500 dark:text-gray-400">Dataset</dt>
              <dd className="font-medium text-gray-900 dark:text-gray-100">{modelInfo?.dataset || 'MNIST'}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-gray-500 dark:text-gray-400">Image Size</dt>
              <dd className="font-medium text-gray-900 dark:text-gray-100">28 × 28 (grayscale)</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-gray-500 dark:text-gray-400">Classes</dt>
              <dd className="font-medium text-gray-900 dark:text-gray-100">{modelInfo?.num_classes || 10} (digits 0–9)</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-gray-500 dark:text-gray-400">Data Split</dt>
              <dd className="font-medium text-gray-900 dark:text-gray-100">48k Train / 12k Val / 10k Test</dd>
            </div>
          </dl>
        </section>

        <section className="rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 p-6 transition-colors">
          <h2 className="text-sm font-semibold text-gray-900 dark:text-white mb-4">
            Training Configuration
          </h2>
          <dl className="space-y-2.5 text-sm">
            <div className="flex justify-between">
              <dt className="text-gray-500 dark:text-gray-400">Model Type</dt>
              <dd className="font-medium text-gray-900 dark:text-gray-100">
                {modelInfo?.architecture_type || 'Feedforward Neural Network'}
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-gray-500 dark:text-gray-400">Optimizer</dt>
              <dd className="font-medium text-gray-900 dark:text-gray-100">{modelInfo?.optimizer || 'Adam'}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-gray-500 dark:text-gray-400">Loss Function</dt>
              <dd className="font-medium text-gray-900 dark:text-gray-100">
                {modelInfo?.loss_function || 'Categorical Cross-Entropy'}
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-gray-500 dark:text-gray-400">Status</dt>
              <dd className="font-medium text-gray-900 dark:text-gray-100">
                {modelInfo?.training_status === 'trained' ? 'Trained & Loaded' : 'Not Trained'}
              </dd>
            </div>
          </dl>
        </section>
      </div>

      {/* Neural Network Architecture */}
      <section className="rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 overflow-hidden transition-colors">
        <div className="px-6 py-4 border-b border-gray-200 dark:border-gray-800 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-gray-900 dark:text-white">
            Neural Network Architecture
          </h2>
          {modelInfo?.total_parameters !== undefined && (
            <span className="text-xs text-gray-500 dark:text-gray-400">
              Total Parameters: {modelInfo.total_parameters.toLocaleString()}
            </span>
          )}
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-gray-50 dark:bg-gray-800/70 text-xs uppercase text-gray-500 dark:text-gray-400 border-b border-gray-200 dark:border-gray-800">
              <tr>
                <th className="px-6 py-3 font-medium">Layer</th>
                <th className="px-6 py-3 font-medium">Type</th>
                <th className="px-6 py-3 font-medium">Activation</th>
                <th className="px-6 py-3 font-medium">Output Shape</th>
                <th className="px-6 py-3 font-medium text-right">Parameters</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
              {layers.map((layer) => (
                <tr key={layer.name}>
                  <td className="px-6 py-3 font-mono text-xs text-gray-800 dark:text-gray-200">{layer.name}</td>
                  <td className="px-6 py-3 text-gray-700 dark:text-gray-300">{layer.type}</td>
                  <td className="px-6 py-3 text-gray-700 dark:text-gray-300">{layer.activation || '—'}</td>
                  <td className="px-6 py-3 font-mono text-xs text-gray-600 dark:text-gray-400">{layer.output_shape}</td>
                  <td className="px-6 py-3 text-right text-gray-700 dark:text-gray-300">
                    {(layer.parameters ?? layer.params ?? 0).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Evaluation Metrics */}
      <section className="rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 p-6 transition-colors">
        <div className="flex flex-wrap items-center justify-between gap-2 mb-5">
          <h2 className="text-sm font-semibold text-gray-900 dark:text-white">
            Evaluation Metrics
          </h2>
          {metrics?.training_date && (
            <span className="text-xs text-gray-500 dark:text-gray-400">
              Trained on {new Date(metrics.training_date).toLocaleString()}
            </span>
          )}
        </div>

        {!metricsAvailable ? (
          <div className="rounded-lg bg-gray-50 dark:bg-gray-800/60 border border-gray-200 dark:border-gray-700 p-6 text-center">
            <p className="text-sm font-medium text-gray-700 dark:text-gray-200">
              Evaluation metrics are not available yet.
            </p>
            <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
              Run the training script (<code className="font-mono">python -m app.ml.train</code>) to train the model and generate real metrics.
            </p>
          </div>
        ) : (
          <div className="space-y-6">
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4">
              <div className="rounded-lg border border-gray-200 dark:border-gray-800 p-4">
                <span className="text-xs text-gray-500 dark:text-gray-400">Train Accuracy</span>
                <p className="mt-1 text-xl font-bold text-gray-900 dark:text-white">
                  {formatPct(metrics.training_accuracy)}
                </p>
              </div>
              <div className="rounded-lg border border-gray-200 dark:border-gray-800 p-4">
                <span className="text-xs text-gray-500 dark:text-gray-400">Val Accuracy</span>
                <p className="mt-1 text-xl font-bold text-gray-900 dark:text-white">
                  {formatPct(metrics.validation_accuracy)}
                </p>
              </div>
              <div className="rounded-lg border border-indigo-200 dark:border-indigo-800 bg-indigo-50/40 dark:bg-indigo-950/40 p-4">
                <span className="text-xs text-indigo-700 dark:text-indigo-300 font-medium">Test Accuracy</span>
                <p className="mt-1 text-xl font-bold text-indigo-600 dark:text-indigo-400">
                  {formatPct(metrics.test_accuracy)}
                </p>
              </div>
              <div className="rounded-lg border border-gray-200 dark:border-gray-800 p-4">
                <span className="text-xs text-gray-500 dark:text-gray-400">Train Loss</span>
                <p className="mt-1 text-xl font-bold text-gray-900 dark:text-white">
                  {formatNum(metrics.training_loss)}
                </p>
              </div>
              <div className="rounded-lg border border-gray-200 dark:border-gray-800 p-4">
                <span className="text-xs text-gray-500 dark:text-gray-400">Val Loss</span>
                <p className="mt-1 text-xl font-bold text-gray-900 dark:text-white">
                  {formatNum(metrics.validation_loss)}
                </p>
              </div>
            </div>

            {/* Per-class accuracy */}
            {metrics.per_class_accuracy && (
              <div>
                <h3 className="text-xs font-semibold uppercase tracking-wider text-gray-500 dark:text-gray-400 mb-3">
                  Per-Digit Test Accuracy
                </h3>
                <div className="grid grid-cols-5 sm:grid-cols-10 gap-2">
                  {Object.entries(metrics.per_class_accuracy).map(([digit, acc]) => (
                    <div
                      key={digit}
                      className="rounded-lg border border-gray-200 dark:border-gray-800 p-2.5 text-center"
                    >
                      <div className="text-xs font-semibold text-gray-500 dark:text-gray-400">{digit}</div>
                      <div className="text-xs font-medium text-gray-900 dark:text-gray-100 mt-1">
                        {(acc * 100).toFixed(1)}%
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </section>

      {/* Training Plots & Confusion Matrix */}
      {metricsAvailable && (metrics.training_history_url || metrics.confusion_matrix_url) && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {metrics.training_history_url && (
            <section className="rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 p-6 transition-colors">
              <h2 className="text-sm font-semibold text-gray-900 dark:text-white mb-4">
                Training &amp; Validation Curves
              </h2>
              <div className="rounded-lg bg-white p-1 border border-gray-100 dark:border-gray-800">
                <img
                  src={`${API_BASE_URL}${metrics.training_history_url}`}
                  alt="Training and validation accuracy and loss curves"
                  className="w-full rounded"
                />
              </div>
            </section>
          )}

          {metrics.confusion_matrix_url && (
            <section className="rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 p-6 transition-colors">
              <h2 className="text-sm font-semibold text-gray-900 dark:text-white mb-4">
                Confusion Matrix (Test Set)
              </h2>
              <div className="rounded-lg bg-white p-1 border border-gray-100 dark:border-gray-800">
                <img
                  src={`${API_BASE_URL}${metrics.confusion_matrix_url}`}
                  alt="Confusion matrix on MNIST test set"
                  className="w-full rounded"
                />
              </div>
            </section>
          )}
        </div>
      )}
    </div>
  );
};

export default ModelInformation;
