// extension.ts

import * as vscode from "vscode";
import { spawn } from "child_process";

// Debouncing variables
let debounceTimer: NodeJS.Timeout | undefined;
const DEBOUNCE_DELAY = 250; // 250ms delay

/**
 * Activates the SQL autocompletion extension.
 */
export function activate(context: vscode.ExtensionContext) {
  console.log("SQL Autocompletion extension is now active");

  // Register the completion provider for SQL files - NO TRIGGER CHARACTERS = triggers on every keystroke
  const provider = vscode.languages.registerCompletionItemProvider(
    { scheme: "file", language: "sql" },
    {
      async provideCompletionItems(
        document: vscode.TextDocument,
        position: vscode.Position,
        token: vscode.CancellationToken,
        completionContext: vscode.CompletionContext
      ): Promise<vscode.CompletionItem[]> {
        console.log("=== provideCompletionItems called ===");

        // Clear any existing debounce timer
        if (debounceTimer) {
          clearTimeout(debounceTimer);
          console.log("Cleared existing debounce timer");
        }

        // Return a promise that resolves after the debounce delay
        return new Promise((resolve) => {
          debounceTimer = setTimeout(async () => {
            console.log("Debounce timer fired - processing completion request");

            // Check if the request was cancelled during the debounce period
            if (token.isCancellationRequested) {
              console.log("Request was cancelled during debounce period");
              resolve([]);
              return;
            }

            // Get the full text of the document
            const fullText = document.getText();

            // Get the current cursor position
            const cursorOffset = document.offsetAt(position);

            // Get the text up to the cursor position
            const textUpToCursor = fullText.substring(0, cursorOffset);

            // Get the word range at the current position - CRITICAL FIX for prefix mismatch
            const wordRange = document.getWordRangeAtPosition(position);
            console.log("=== WORD RANGE ANALYSIS ===");
            console.log(
              `Word range at position: ${
                wordRange
                  ? `${wordRange.start.line}:${wordRange.start.character}-${wordRange.end.line}:${wordRange.end.character}`
                  : "null"
              }`
            );
            if (wordRange) {
              const currentWord = document.getText(wordRange);
              console.log(`Current word being typed: "${currentWord}"`);
            }

            console.log("=== USER INPUT CAPTURED ===");
            console.log(`Full text length: ${fullText.length}`);
            console.log(`Cursor offset: ${cursorOffset}`);
            console.log(`Text up to cursor: "${textUpToCursor}"`);
            console.log(`Text up to cursor length: ${textUpToCursor.length}`);

            try {
              // Use withProgress to show loading indicator while calling Python backend
              const suggestion = await vscode.window.withProgress(
                {
                  location: vscode.ProgressLocation.Notification,
                  title: "AI is thinking...",
                  cancellable: false,
                },
                async (progress) => {
                  progress.report({ message: "Fetching SQL completion..." });
                  console.log(
                    "Progress notification shown, calling Python backend"
                  );

                  return await callPythonBackend(
                    context.extensionPath,
                    textUpToCursor,
                    fullText,
                    cursorOffset
                  );
                }
              );

              console.log("=== PYTHON BACKEND RESPONSE ===");
              console.log(`Raw suggestion received: "${suggestion}"`);
              console.log(`Suggestion type: ${typeof suggestion}`);
              console.log(
                `Suggestion length: ${
                  suggestion ? suggestion.length : "null/undefined"
                }`
              );
              console.log(
                `Trimmed suggestion: "${
                  suggestion ? suggestion.trim() : "null/undefined"
                }"`
              );

              // If we received a valid suggestion, create a completion item
              if (suggestion && suggestion.trim().length > 0) {
                console.log("=== CREATING COMPLETION ITEM ===");
                console.log(
                  `Creating completion item with suggestion: "${suggestion}"`
                );

                const completionItem = new vscode.CompletionItem(
                  suggestion,
                  vscode.CompletionItemKind.Text
                );

                // Set the text to be inserted
                completionItem.insertText = suggestion;

                // CRITICAL FIX: Set the range property to replace the current word
                if (wordRange) {
                  completionItem.range = wordRange;
                  console.log(
                    `Set completion range to replace word at: ${wordRange.start.line}:${wordRange.start.character}-${wordRange.end.line}:${wordRange.end.character}`
                  );
                } else {
                  // If no word range, create a range from current position
                  completionItem.range = new vscode.Range(position, position);
                  console.log(
                    `No word range found, using current position: ${position.line}:${position.character}`
                  );
                }

                // Add a description
                completionItem.detail = "🤖 AI SQL completion";
                completionItem.documentation = new vscode.MarkdownString(
                  `**AI-powered completion**\n\nSuggestion: \`${suggestion}\``
                );

                // Set sort text to prioritize this suggestion
                completionItem.sortText = "0";

                // Make it appear at the top
                completionItem.preselect = true;

                console.log("Completion item created successfully:");
                console.log(`- Label: "${completionItem.label}"`);
                console.log(`- Insert text: "${completionItem.insertText}"`);
                console.log(`- Detail: "${completionItem.detail}"`);
                console.log(`- Sort text: "${completionItem.sortText}"`);
                console.log(`- Preselect: ${completionItem.preselect}`);
                console.log(
                  `- Range: ${
                    completionItem.range
                      ? `${completionItem.range.start.line}:${completionItem.range.start.character}-${completionItem.range.end.line}:${completionItem.range.end.character}`
                      : "null"
                  }`
                );

                resolve([completionItem]);
                return;
              } else {
                console.log(
                  "No valid suggestion received - returning empty array"
                );
                console.log(`Suggestion was: "${suggestion}"`);
              }
            } catch (error) {
              console.error("=== ERROR IN COMPLETION PROCESS ===");
              console.error("Error getting SQL completion:", error);
              console.error("Error details:", {
                message:
                  error instanceof Error ? error.message : "Unknown error",
                stack: error instanceof Error ? error.stack : "No stack trace",
              });

              // Show error in a non-intrusive way
              vscode.window.showErrorMessage(
                `SQL AI Completion failed: ${error}`,
                {
                  modal: false,
                }
              );
            }

            console.log("Resolving with empty array");
            resolve([]);
          }, DEBOUNCE_DELAY);
        });
      },
    }
    // NO TRIGGER CHARACTERS - this ensures it triggers on EVERY keystroke
  );

  // Add the provider to subscriptions so it gets disposed properly
  context.subscriptions.push(provider);
}

function callPythonBackend(
  extensionPath: string,
  textUpToCursor: string,
  fullText: string,
  cursorOffset: number
): Promise<string> {
  return new Promise((resolve, reject) => {
    console.log("=== CALLING PYTHON BACKEND ===");

    // Read settings from VS Code configuration
    const config = vscode.workspace.getConfiguration("sql-ai");
    const pythonPath = config.get<string>("pythonPath");
    const pythonScriptPath = config.get<string>("scriptPath");

    console.log(`Python path from config: "${pythonPath}"`);
    console.log(`Script path from config: "${pythonScriptPath}"`);

    // Check if the paths are configured in settings.json
    if (!pythonPath || !pythonScriptPath) {
      const errorMessage =
        "Python path or script path not set. Please configure 'sql-ai.pythonPath' and 'sql-ai.scriptPath' in your settings.";
      console.error("Configuration error:", errorMessage);
      return reject(new Error(errorMessage));
    }

    console.log(`Calling Python: ${pythonPath} ${pythonScriptPath}`);
    console.log(`Input length: ${textUpToCursor.length}`);

    // Prepare the input data as JSON for easier parsing in Python
    const inputData = JSON.stringify({
      textUpToCursor: textUpToCursor,
      fullText: fullText,
      cursorOffset: cursorOffset,
    });

    console.log("Input data prepared:");
    console.log(inputData);

    // Spawn the Python process using the configured path
    const pythonProcess = spawn(pythonPath, [pythonScriptPath]);

    let outputData = "";
    let errorData = "";

    // Collect data from stdout
    pythonProcess.stdout.on("data", (data) => {
      const dataStr = data.toString();
      outputData += dataStr;
      console.log(`Python stdout chunk: "${dataStr}"`);
    });

    // Collect error data from stderr
    pythonProcess.stderr.on("data", (data) => {
      const errorStr = data.toString();
      errorData += errorStr;
      console.error(`Python stderr: ${errorStr}`);
    });

    // Handle process completion
    pythonProcess.on("close", (code) => {
      console.log("=== PYTHON PROCESS COMPLETED ===");
      console.log(`Python process closed with code: ${code}`);
      console.log(`Complete stdout output: "${outputData}"`);
      console.log(`Complete stderr output: "${errorData}"`);
      console.log(`Output length: ${outputData.length}`);
      console.log(`Output trimmed: "${outputData.trim()}"`);

      if (code !== 0) {
        const errorMsg = `Python process exited with code ${code}. Error: ${errorData}`;
        console.error("Process error:", errorMsg);
        reject(new Error(errorMsg));
        return;
      }

      const trimmedOutput = outputData.trim();
      console.log(`Resolving with: "${trimmedOutput}"`);
      resolve(trimmedOutput);
    });

    // Handle process errors
    pythonProcess.on("error", (error) => {
      console.error(`Python process error: ${error}`);
      reject(new Error(`Failed to start Python process: ${error.message}`));
    });

    // Send the input data to the Python script via stdin
    console.log("Sending input data to Python process via stdin");
    pythonProcess.stdin.write(inputData);
    pythonProcess.stdin.end();
    console.log("Input data sent and stdin closed");

    // FIXED: Increased timeout from 10 seconds to 20 seconds
    setTimeout(() => {
      console.log("Python process timeout - killing process");
      pythonProcess.kill();
      reject(new Error("Python process timeout (20s)"));
    }, 20000); // Increased to 20 seconds to handle slower LLM calls
  });
}

/**
 * Deactivates the extension.
 */
export function deactivate() {
  console.log("SQL Autocompletion extension is now deactivated");

  // Clear any pending debounce timer on deactivation
  if (debounceTimer) {
    clearTimeout(debounceTimer);
    console.log("Cleared debounce timer on deactivation");
  }
}
