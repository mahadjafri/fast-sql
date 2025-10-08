import * as vscode from "vscode";
import { spawn } from "child_process";
import * as path from "path";

// Global debounce timer
let debounceTimer: NodeJS.Timeout | undefined;
const DEBOUNCE_DELAY = 300; // ms

export function activate(context: vscode.ExtensionContext) {
  console.log(
    "SQL Autocompletion extension is now active (Alternative Version)"
  );

  const provider = vscode.languages.registerCompletionItemProvider(
    { scheme: "file", language: "sql" },
    {
      async provideCompletionItems(
        document: vscode.TextDocument,
        position: vscode.Position,
        token: vscode.CancellationToken
      ): Promise<vscode.CompletionItem[]> {
        console.log("=== provideCompletionItems called (Alternative) ===");

        // Clear any existing debounce timer
        if (debounceTimer) {
          clearTimeout(debounceTimer);
        }

        return new Promise((resolve) => {
          debounceTimer = setTimeout(async () => {
            if (token.isCancellationRequested) {
              console.log("Request cancelled during debounce.");
              resolve([]);
              return;
            }

            try {
              const fullText = document.getText();
              const cursorOffset = document.offsetAt(position);
              const textUpToCursor = fullText.substring(0, cursorOffset);

              // Show loading indicator while the backend processes
              const suggestion = await vscode.window.withProgress(
                {
                  location: vscode.ProgressLocation.Notification,
                  title: "AI is thinking...",
                  cancellable: false,
                },
                () =>
                  callPythonBackend(
                    context,
                    textUpToCursor,
                    fullText,
                    cursorOffset
                  )
              );

              console.log(`Raw suggestion from Python: "${suggestion}"`);

              if (suggestion && suggestion.trim().length > 0) {
                // Determine the range of the word being typed by the user
                const wordRange = document.getWordRangeAtPosition(position);

                // ** THE CRITICAL FIX IS HERE **
                // The LLM provides the full completed word, so we use it directly.
                const fullSuggestion = suggestion.trim();

                // Create a more detailed CompletionItem
                const completionItem = new vscode.CompletionItem(
                  // Use a CompletionItemLabel object for richer display
                  {
                    label: fullSuggestion,
                    detail: " (AI)",
                    description: "AI-Generated SQL",
                  },
                  vscode.CompletionItemKind.Text
                );

                // Tell VS Code what text to use for filtering
                completionItem.filterText = fullSuggestion;

                // Tell VS Code what text to insert
                completionItem.insertText = fullSuggestion;

                // Tell VS Code what range of text to replace.
                // This replaces the entire word the user was typing.
                completionItem.range = wordRange;

                console.log(
                  `Created CompletionItem: label='${fullSuggestion}', insertText='${fullSuggestion}'`
                );
                resolve([completionItem]);
              } else {
                console.log("No valid suggestion returned from Python.");
                resolve([]);
              }
            } catch (error) {
              console.error("Error getting SQL completion:", error);
              vscode.window.showErrorMessage(`SQL AI Error: ${error}`);
              resolve([]);
            }
          }, DEBOUNCE_DELAY);
        });
      },
    }
  );

  context.subscriptions.push(provider);
}

function callPythonBackend(
  context: vscode.ExtensionContext,
  textUpToCursor: string,
  fullText: string,
  cursorOffset: number
): Promise<string> {
  return new Promise((resolve, reject) => {
    const config = vscode.workspace.getConfiguration("sql-ai");
    const pythonPath = config.get<string>("pythonPath");
    const scriptPath = config.get<string>("scriptPath");

    if (!pythonPath || !scriptPath) {
      return reject(
        new Error("Python path or script path not configured in settings.")
      );
    }

    const inputData = JSON.stringify({
      textUpToCursor,
      fullText,
      cursorOffset,
    });

    const pythonProcess = spawn(pythonPath, [scriptPath]);
    let outputData = "";
    let errorData = "";

    pythonProcess.stdout.on("data", (data) => (outputData += data.toString()));
    pythonProcess.stderr.on("data", (data) => (errorData += data.toString()));

    pythonProcess.on("close", (code) => {
      console.log(
        `Python process closed with code ${code}. Stderr: ${errorData}`
      );
      if (code !== 0) {
        return reject(
          new Error(
            `Python process exited with code ${code}. Error: ${errorData}`
          )
        );
      }
      resolve(outputData.trim());
    });

    pythonProcess.on("error", (err) => reject(err));

    pythonProcess.stdin.write(inputData);
    pythonProcess.stdin.end();

    // Increased timeout for safety
    setTimeout(() => {
      pythonProcess.kill();
      reject(new Error("Python process timed out after 20 seconds."));
    }, 20000);
  });
}

export function deactivate() {
  console.log("SQL Autocompletion extension is now deactivated");
  if (debounceTimer) {
    clearTimeout(debounceTimer);
  }
}
