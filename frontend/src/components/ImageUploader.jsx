import React, { useEffect, useRef, useState } from 'react';
import { Upload, X, Image as ImageIcon } from 'lucide-react';
import { MAX_FILE_SIZE, SUPPORTED_FORMATS } from '../utils/constants';

const ImageUploader = ({ selectedFile, onFileSelect, onClear }) => {
  const inputRef = useRef(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [validationError, setValidationError] = useState(null);

  useEffect(() => {
    if (!selectedFile) {
      setPreviewUrl(null);
      return;
    }
    const url = URL.createObjectURL(selectedFile);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [selectedFile]);

  const validateAndSelect = (file) => {
    setValidationError(null);
    if (!file) return;

    const ext = '.' + file.name.split('.').pop().toLowerCase();
    if (!SUPPORTED_FORMATS.includes(ext)) {
      setValidationError(
        `Unsupported file format (${ext}). Please upload PNG, JPG, or JPEG.`
      );
      return;
    }

    if (file.size > MAX_FILE_SIZE) {
      setValidationError('File is too large. Maximum allowed size is 5 MB.');
      return;
    }

    onFileSelect(file);
  };

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    validateAndSelect(file);
    e.target.value = '';
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    const file = e.dataTransfer.files?.[0];
    validateAndSelect(file);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
  };

  const formatSize = (bytes) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  };

  return (
    <div className="w-full max-w-[300px] mx-auto">
      <input
        ref={inputRef}
        type="file"
        accept=".png,.jpg,.jpeg,image/png,image/jpeg"
        onChange={handleFileChange}
        className="hidden"
        aria-label="Upload handwritten digit image"
      />

      {!selectedFile ? (
        <button
          type="button"
          onClick={() => inputRef.current?.click()}
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          className={`w-full aspect-square rounded-xl border-2 border-dashed flex flex-col items-center justify-center p-6 text-center transition-colors ${
            dragActive
              ? 'border-indigo-500 bg-indigo-50 dark:bg-indigo-950/40'
              : 'border-gray-300 dark:border-gray-700 bg-gray-50 dark:bg-gray-800/60 hover:border-gray-400 dark:hover:border-gray-600 hover:bg-gray-100/70 dark:hover:bg-gray-800'
          }`}
        >
          <Upload className="w-8 h-8 text-gray-400 dark:text-gray-500 mb-3" />
          <p className="text-sm font-medium text-gray-700 dark:text-gray-200">
            Click to upload or drag &amp; drop
          </p>
          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
            PNG, JPG, or JPEG up to 5 MB
          </p>
        </button>
      ) : (
        <div className="w-full rounded-xl border border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-900 overflow-hidden">
          <div className="relative aspect-square bg-gray-100 dark:bg-gray-800 flex items-center justify-center p-4">
            {previewUrl && (
              <img
                src={previewUrl}
                alt="Uploaded digit preview"
                className="max-w-full max-h-full object-contain rounded"
              />
            )}
            <button
              type="button"
              onClick={() => {
                setValidationError(null);
                onClear();
              }}
              className="absolute top-2.5 right-2.5 p-1.5 rounded-full bg-white/90 dark:bg-gray-800/90 border border-gray-200 dark:border-gray-700 text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white hover:bg-white dark:hover:bg-gray-800 transition-colors"
              title="Remove image"
              aria-label="Remove uploaded image"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
          <div className="px-3 py-2.5 border-t border-gray-100 dark:border-gray-800 flex items-center gap-2 text-xs text-gray-600 dark:text-gray-300">
            <ImageIcon className="w-4 h-4 text-gray-400 dark:text-gray-500 shrink-0" />
            <span className="truncate font-medium">{selectedFile.name}</span>
            <span className="text-gray-400 dark:text-gray-500 ml-auto shrink-0">
              {formatSize(selectedFile.size)}
            </span>
          </div>
        </div>
      )}

      {validationError && (
        <p className="mt-2 text-xs text-red-600 dark:text-red-400 text-center">{validationError}</p>
      )}
    </div>
  );
};

export default ImageUploader;
