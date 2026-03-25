import * as vscode from "vscode";
import { spawn, ChildProcess } from "child_process";

// Persistent Python backend process
let persistentProcess: ChildProcess | null = null;
let requestCounter = 0;
const pendingRequests = new Map<string, { resolve: (s: string) => void; reject: (e: Error) => void }>();
let stdoutBuffer = "";

// Status bar item for subtle in-flight indicator
let statusBarItem: vscode.StatusBarItem;

function startPythonProcess(context: vscode.ExtensionContext): void {
  const config = vscode.workspace.getConfiguration("sql-ai");
  const pythonPath = config.get<string>("pythonPath");
  const scriptPath = config.get<string>("scriptPath");

  if (!pythonPath || !scriptPath) {
    console.error("SQL AI: pythonPath or scriptPath not configured.");
    return;
  }

  persistentProcess = spawn(pythonPath, [scriptPath]);
  console.log("SQL AI: Python backend process started.");

  persistentProcess.stdout!.on("data", (data: Buffer) => {
    stdoutBuffer += data.toString();
    // Process all complete lines in the buffer
    let newlineIdx: number;
    while ((newlineIdx = stdoutBuffer.indexOf("\n")) !== -1) {
      const line = stdoutBuffer.slice(0, newlineIdx).trim();
      stdoutBuffer = stdoutBuffer.slice(newlineIdx + 1);
      if (!line) continue;
      try {
        const parsed = JSON.parse(line) as { requestId: string; suggestion: string };
        const pending = pendingRequests.get(parsed.requestId);
        if (pending) {
          pendingRequests.delete(parsed.requestId);
          pending.resolve(parsed.suggestion ?? "");
        }
      } catch (e) {
        console.error("SQL AI: Failed to parse backend response line:", line, e);
      }
    }
  });

  persistentProcess.stderr!.on("data", (data: Buffer) => {
    console.log("SQL AI backend:", data.toString());
  });

  persistentProcess.on("exit", (code) => {
    console.warn(`SQL AI: Python process exited with code ${code}. Will respawn on next request.`);
    persistentProcess = null;
    // Reject all in-flight requests
    for (const [, pending] of pendingRequests) {
      pending.reject(new Error("Python process exited unexpectedly."));
    }
    pendingRequests.clear();
    stdoutBuffer = "";
  });

  persistentProcess.on("error", (err) => {
    console.error("SQL AI: Failed to spawn Python process:", err);
    persistentProcess = null;
  });
}

function callPythonBackend(
  context: vscode.ExtensionContext,
  textUpToCursor: string,
  fullText: string,
  cursorOffset: number,
  token: vscode.CancellationToken
): Promise<string> {
  // Respawn if the process died
  if (!persistentProcess) {
    startPythonProcess(context);
  }

  if (!persistentProcess) {
    return Promise.reject(new Error("Could not start Python backend process."));
  }

  const requestId = `req_${++requestCounter}`;
  const inputLine = JSON.stringify({ requestId, textUpToCursor, fullText, cursorOffset }) + "\n";

  return new Promise((resolve, reject) => {
    // Per-request timeout
    const timeoutHandle = setTimeout(() => {
      if (pendingRequests.has(requestId)) {
        pendingRequests.delete(requestId);
        reject(new Error("SQL AI: Request timed out after 20 seconds."));
      }
    }, 20000);

    // Clean up timeout when request completes
    pendingRequests.set(requestId, {
      resolve: (s) => { clearTimeout(timeoutHandle); resolve(s); },
      reject: (e) => { clearTimeout(timeoutHandle); reject(e); },
    });

    // Register cancellation — remove from pending and resolve empty
    token.onCancellationRequested(() => {
      if (pendingRequests.has(requestId)) {
        pendingRequests.delete(requestId);
        clearTimeout(timeoutHandle);
        resolve("");
      }
    });

    try {
      persistentProcess!.stdin!.write(inputLine);
    } catch (e) {
      pendingRequests.delete(requestId);
      clearTimeout(timeoutHandle);
      reject(e);
    }
  });
}

export function activate(context: vscode.ExtensionContext) {
  console.log("SQL AI: Extension activating.");

  statusBarItem = vscode.window.createStatusBarItem(vscode.StatusBarAlignment.Right, 100);
  context.subscriptions.push(statusBarItem);

  // Start the backend process eagerly so first request has no startup delay
  startPythonProcess(context);

  const provider = vscode.languages.registerInlineCompletionItemProvider(
    { scheme: "file", language: "sql" },
    {
      async provideInlineCompletionItems(
        document: vscode.TextDocument,
        position: vscode.Position,
        _context: vscode.InlineCompletionContext,
        token: vscode.CancellationToken
      ): Promise<vscode.InlineCompletionItem[]> {
        if (token.isCancellationRequested) {
          return [];
        }

        const fullText = document.getText();
        const cursorOffset = document.offsetAt(position);
        const textUpToCursor = fullText.substring(0, cursorOffset);

        // Skip trivially short inputs
        if (textUpToCursor.trim().length < 2) {
          return [];
        }

        statusBarItem.text = "$(loading~spin) SQL AI";
        statusBarItem.show();

        try {
          const suggestion = await callPythonBackend(
            context,
            textUpToCursor,
            fullText,
            cursorOffset,
            token
          );

          if (token.isCancellationRequested || !suggestion || suggestion.trim().length === 0) {
            return [];
          }

          const fullSuggestion = suggestion.trim();

          // Replace the partial word being typed with the full suggestion
          const wordRange = document.getWordRangeAtPosition(position);
          const replaceRange = wordRange
            ? new vscode.Range(wordRange.start, position)
            : new vscode.Range(position, position);

          return [new vscode.InlineCompletionItem(fullSuggestion, replaceRange)];
        } catch (error) {
          console.error("SQL AI: Error getting completion:", error);
          return [];
        } finally {
          statusBarItem.hide();
        }
      },
    }
  );

  context.subscriptions.push(provider);
}

export function deactivate() {
  if (persistentProcess) {
    persistentProcess.kill();
    persistentProcess = null;
  }
  pendingRequests.clear();
}
