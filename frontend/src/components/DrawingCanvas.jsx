import React, {
  forwardRef,
  useCallback,
  useEffect,
  useImperativeHandle,
  useRef,
  useState,
} from 'react';
import { CANVAS_BG, CANVAS_SIZE, STROKE_COLOR, STROKE_WIDTH } from '../utils/constants';

const DrawingCanvas = forwardRef(({ onDrawChange }, ref) => {
  const canvasRef = useRef(null);
  const isDrawingRef = useRef(false);
  const historyRef = useRef([]);
  const [hasDrawn, setHasDrawn] = useState(false);
  const [canUndo, setCanUndo] = useState(false);

  const fillBackground = useCallback((ctx, width, height) => {
    ctx.fillStyle = CANVAS_BG;
    ctx.fillRect(0, 0, width, height);
  }, []);

  // Initialize canvas with dark background on mount
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d', { willReadFrequently: true });
    fillBackground(ctx, canvas.width, canvas.height);
    historyRef.current = [ctx.getImageData(0, 0, canvas.width, canvas.height)];
  }, [fillBackground]);

  const getCoordinates = useCallback((e) => {
    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;

    if (e.touches && e.touches.length > 0) {
      return {
        x: (e.touches[0].clientX - rect.left) * scaleX,
        y: (e.touches[0].clientY - rect.top) * scaleY,
      };
    }

    return {
      x: (e.clientX - rect.left) * scaleX,
      y: (e.clientY - rect.top) * scaleY,
    };
  }, []);

  const startDrawing = useCallback(
    (e) => {
      const canvas = canvasRef.current;
      if (!canvas) return;
      const ctx = canvas.getContext('2d', { willReadFrequently: true });
      const { x, y } = getCoordinates(e);

      isDrawingRef.current = true;
      ctx.strokeStyle = STROKE_COLOR;
      ctx.lineWidth = STROKE_WIDTH;
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';

      ctx.beginPath();
      ctx.moveTo(x, y);
      // Draw a dot in case the user just clicks/taps
      ctx.lineTo(x + 0.01, y + 0.01);
      ctx.stroke();

      if (!hasDrawn) {
        setHasDrawn(true);
      }
    },
    [getCoordinates, hasDrawn]
  );

  const draw = useCallback(
    (e) => {
      if (!isDrawingRef.current) return;
      const canvas = canvasRef.current;
      if (!canvas) return;
      const ctx = canvas.getContext('2d', { willReadFrequently: true });
      const { x, y } = getCoordinates(e);

      ctx.lineTo(x, y);
      ctx.stroke();
    },
    [getCoordinates]
  );

  const stopDrawing = useCallback(() => {
    if (!isDrawingRef.current) return;
    isDrawingRef.current = false;

    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d', { willReadFrequently: true });
    ctx.closePath();

    // Save snapshot for Undo
    const snapshot = ctx.getImageData(0, 0, canvas.width, canvas.height);
    historyRef.current.push(snapshot);
    if (historyRef.current.length > 25) {
      historyRef.current.shift();
    }
    setCanUndo(historyRef.current.length > 1);
    onDrawChange?.(true);
  }, [onDrawChange]);

  // Attach non-passive touch listeners so drawing doesn't scroll the page on mobile
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const handleTouchStart = (e) => {
      e.preventDefault();
      startDrawing(e);
    };
    const handleTouchMove = (e) => {
      e.preventDefault();
      draw(e);
    };
    const handleTouchEnd = (e) => {
      e.preventDefault();
      stopDrawing();
    };

    canvas.addEventListener('touchstart', handleTouchStart, { passive: false });
    canvas.addEventListener('touchmove', handleTouchMove, { passive: false });
    canvas.addEventListener('touchend', handleTouchEnd, { passive: false });

    return () => {
      canvas.removeEventListener('touchstart', handleTouchStart);
      canvas.removeEventListener('touchmove', handleTouchMove);
      canvas.removeEventListener('touchend', handleTouchEnd);
    };
  }, [startDrawing, draw, stopDrawing]);

  useImperativeHandle(
    ref,
    () => ({
      getImageData: () => {
        const canvas = canvasRef.current;
        return canvas ? canvas.toDataURL('image/png') : null;
      },
      clearCanvas: () => {
        const canvas = canvasRef.current;
        if (!canvas) return;
        const ctx = canvas.getContext('2d', { willReadFrequently: true });
        fillBackground(ctx, canvas.width, canvas.height);
        historyRef.current = [ctx.getImageData(0, 0, canvas.width, canvas.height)];
        setHasDrawn(false);
        setCanUndo(false);
        onDrawChange?.(false);
      },
      undo: () => {
        const canvas = canvasRef.current;
        if (!canvas || historyRef.current.length <= 1) return;
        const ctx = canvas.getContext('2d', { willReadFrequently: true });
        historyRef.current.pop();
        const previous = historyRef.current[historyRef.current.length - 1];
        ctx.putImageData(previous, 0, 0);
        const stillHasDrawing = historyRef.current.length > 1;
        setHasDrawn(stillHasDrawing);
        setCanUndo(stillHasDrawing);
        onDrawChange?.(stillHasDrawing);
      },
      hasContent: () => hasDrawn,
      canUndo: () => canUndo,
    }),
    [fillBackground, hasDrawn, canUndo, onDrawChange]
  );

  return (
    <div className="flex flex-col items-center">
      <div className="relative w-full max-w-[300px] aspect-square rounded-xl overflow-hidden border border-gray-300 dark:border-gray-700 bg-gray-900">
        <canvas
          ref={canvasRef}
          width={CANVAS_SIZE}
          height={CANVAS_SIZE}
          onMouseDown={startDrawing}
          onMouseMove={draw}
          onMouseUp={stopDrawing}
          onMouseLeave={stopDrawing}
          className="drawing-canvas w-full h-full block"
          aria-label="Drawing canvas for handwritten digit"
        />
        {!hasDrawn && (
          <div className="pointer-events-none absolute inset-0 flex items-center justify-center">
            <span className="text-xs text-gray-400 select-none">
              Draw a single digit from 0 to 9
            </span>
          </div>
        )}
      </div>
      <p className="mt-2 text-xs text-gray-500 dark:text-gray-400 text-center">
        Use mouse or touch to draw a centered digit
      </p>
    </div>
  );
});

DrawingCanvas.displayName = 'DrawingCanvas';

export default DrawingCanvas;
