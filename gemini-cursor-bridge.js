const { exec } = require('child_process');
const vscode = require('vscode');

function activate(context) {
    // Registrar comando para usar Gemini CLI directamente desde Cursor
    let disposable = vscode.commands.registerCommand('gemini.askGemini', function () {
        const editor = vscode.window.activeTextEditor;
        if (editor) {
            const selection = editor.selection;
            const text = editor.document.getText(selection);
            
            // Usar Gemini CLI instalado en el sistema
            exec(`gemini "${text}"`, (error, stdout, stderr) => {
                if (error) {
                    vscode.window.showErrorMessage(`Error: ${error.message}`);
                    return;
                }
                if (stderr) {
                    vscode.window.showWarningMessage(`Warning: ${stderr}`);
                    return;
                }
                
                // Mostrar respuesta de Gemini
                vscode.window.showInformationMessage(stdout);
                
                // O insertar respuesta en el editor
                editor.edit(editBuilder => {
                    editBuilder.insert(editor.selection.end, '\n\n// Gemini Response:\n' + stdout);
                });
            });
        }
    });

    context.subscriptions.push(disposable);

    // Registrar proveedor de completado con Gemini
    let completionProvider = vscode.languages.registerCompletionItemProvider('*', {
        provideCompletionItems(document, position) {
            return new Promise((resolve, reject) => {
                const line = document.lineAt(position);
                const prompt = line.text;
                
                exec(`gemini "${prompt}"`, (error, stdout, stderr) => {
                    if (error) {
                        reject(error);
                        return;
                    }
                    
                    const completion = new vscode.CompletionItem(stdout);
                    completion.kind = vscode.CompletionItemKind.Text;
                    completion.detail = 'Gemini AI Suggestion';
                    
                    resolve([completion]);
                });
            });
        }
    });

    context.subscriptions.push(completionProvider);
}

function deactivate() {}

module.exports = {
    activate,
    deactivate
};

