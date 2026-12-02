PERSONAL SEARCH ENGINE - RUN IN VS CODE (WINDOWS)

1. Extract this folder.
2. Open VS Code.
3. Select File > Open Folder and open the folder named "DSA project"
   (the folder containing app.py).
4. Open Terminal > New Terminal.
5. Check that Python is installed:
       py --version
   If this command is not found, install Python from https://www.python.org/downloads/
   and enable "Add Python to PATH" during installation.
6. Create a virtual environment:
       py -m venv .venv
7. Activate it in PowerShell:
       .venv\Scripts\Activate.ps1
   If PowerShell blocks activation, use Command Prompt terminal:
       .venv\Scripts\activate.bat
8. Install dependencies:
       py -m pip install -r requirements.txt
9. Start the application:
       py app.py
10. Open this address in your browser:
       http://127.0.0.1:5000

To stop the server, press Ctrl+C in the VS Code terminal.

The project uses Flask and PyMuPDF. It includes sample indexed AI/ML notes.
Uploaded PDFs are stored in the project's data files.
Keep app.py, data, static, and templates together in the same project folder.
