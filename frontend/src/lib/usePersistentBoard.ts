import { useCallback, useEffect, useRef, useState } from "react";
import { fetchBoard, saveBoard } from "@/lib/api";
import type { BoardData } from "@/lib/kanban";

const RENAME_DEBOUNCE_MS = 500;

export function usePersistentBoard() {
  const [board, setBoard] = useState<BoardData | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const boardRef = useRef<BoardData | null>(null);
  const renameTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const saveVersionRef = useRef(0);

  const loadBoard = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await fetchBoard();
      boardRef.current = data;
      setBoard(data);
    } catch {
      setError("Failed to load board.");
      setBoard(null);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadBoard();
    return () => {
      if (renameTimerRef.current) {
        clearTimeout(renameTimerRef.current);
      }
    };
  }, [loadBoard]);

  const persistBoard = useCallback(async (nextBoard: BoardData) => {
    const version = ++saveVersionRef.current;
    setIsSaving(true);
    setError(null);

    try {
      const saved = await saveBoard(nextBoard);
      if (version !== saveVersionRef.current) {
        return;
      }
      boardRef.current = saved;
      setBoard(saved);
    } catch {
      if (version === saveVersionRef.current) {
        setError("Failed to save changes.");
      }
    } finally {
      if (version === saveVersionRef.current) {
        setIsSaving(false);
      }
    }
  }, []);

  const applyChange = useCallback(
    (updater: (current: BoardData) => BoardData, options?: { debounce?: boolean }) => {
      const current = boardRef.current;
      if (!current) {
        return;
      }

      const next = updater(current);
      boardRef.current = next;
      setBoard(next);

      if (options?.debounce) {
        if (renameTimerRef.current) {
          clearTimeout(renameTimerRef.current);
        }
        renameTimerRef.current = setTimeout(() => {
          void persistBoard(next);
        }, RENAME_DEBOUNCE_MS);
        return;
      }

      if (renameTimerRef.current) {
        clearTimeout(renameTimerRef.current);
        renameTimerRef.current = null;
      }

      void persistBoard(next);
    },
    [persistBoard]
  );

  const replaceBoard = useCallback((nextBoard: BoardData) => {
    if (renameTimerRef.current) {
      clearTimeout(renameTimerRef.current);
      renameTimerRef.current = null;
    }
    saveVersionRef.current += 1;
    boardRef.current = nextBoard;
    setBoard(nextBoard);
    setIsSaving(false);
    setError(null);
  }, []);

  return {
    board,
    isLoading,
    isSaving,
    error,
    loadBoard,
    applyChange,
    replaceBoard,
  };
}
