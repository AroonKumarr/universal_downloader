# Universal Downloader (Flask)

A lightweight Flask app that reads an **Excel file of links** and downloads **PDF, PPT/PPTX, and DOC/DOCX** files in bulk. Successfully downloaded files are **zipped** and offered back to the user for download. Designed for quick research/workflows where you curate links in Excel and want everything saved locally in one go.

---

## ✨ Features
- Upload an Excel file (`.xlsx` recommended)
- **Auto-detects** the sheet if `Sheet1` is missing
- Finds columns whose names contain `pdf`, `ppt`, or `doc`
- Downloads with a desktop browser **User-Agent** header and a timeout
- Skips very small/empty files (≤ 1 KB) to avoid corrupt downloads
- Saves files into per-upload folders named from your Excel file name
- **Zips** each filetype into `outputs/` for easy downloading
- Clear verbose **logs** shown on the result page

---

## 🗂️ Project Structure (expected)
```
universal_downloader/
├─ app.py
├─ requirements.txt
├─ .gitignore
├─ README.md              
├─ templates/
│  ├─ index.html          # Upload form
│  └─ result.html         # Shows logs + zip download buttons
├─ static/                
├─ uploads/               # Auto-created, holds uploaded Excel files
└─ outputs/               # Auto-created, holds zip archives
```

> **Note:** `uploads/` and `outputs/` are created on startup. They are intentionally ignored by Git.

---

## ⚙️ Tech Stack
- **Flask** – web server & routing
- **pandas** – read Excel
- **openpyxl** – engine for `.xlsx`
- **requests** – download files with headers/timeouts

Optional (for legacy `.xls`): `xlrd==2.0.1`

---

## 🚀 Getting Started

### 1) Create & activate a virtual environment (Windows)
```powershell
cd C:\Users\aroon\Desktop\universal_downloader
python -m venv venv
.\venv\Scripts\Activate
```

### 2) Install dependencies
```bash
pip install -r requirements.txt
# If you need to read old .xls files:
# pip install xlrd==2.0.1
```

### 3) Run the app
```bash
python app.py
```
Open your browser at **http://127.0.0.1:5000/**.

---

## 📥 Excel Format
The app scans column names (case-insensitive) and looks for any column whose name **contains**:
- `pdf` → treated as PDF links
- `ppt` → treated as PPT/PPTX links
- `doc` → treated as DOC/DOCX links

**Example (works fine):**

| pdf links | doc links | ppt links |
|-----------|-----------|-----------|
| https://.../file1.pdf | https://.../file1.docx | https://.../slides1.pptx |
| https://.../file2.pdf | | https://.../slides2.ppt |

- You can leave cells empty.
- The sheet may be any name; the app tries `Sheet1` first and then auto-detects.

---

## 🧭 How It Works (Flow)
1. Upload your Excel file on `/`.
2. The app saves it into `uploads/` with a safe filename.
3. For each filetype (PDF/DOC/PPT):
   - Finds the matching column by name
   - Iterates rows and downloads to a per-upload folder, e.g. `yourfile_downloaded_pdfs/`
   - Skips files ≤ 1 KB
   - Creates a zip in `outputs/`, e.g. `yourfile_all_pdfs.zip`
4. The result page shows logs and provides buttons to download the zips via `/download/<filename>`.

---

## 🔌 Endpoints
- `GET /` – upload page
- `POST /` – handle Excel upload (form field name: `excel_file`)
- `GET /download/<filename>` – serve a zip from `outputs/`

---

## 🛠️ Configuration
Open `app.py` and adjust:

```python
FILE_TYPES = {
    "ppt": ([".ppt", ".pptx"], "downloaded_ppts", "all_ppts.zip"),
    "pdf": ([".pdf"], "downloaded_pdfs", "all_pdfs.zip"),
    "doc": ([".doc", ".docx"], "downloaded_docs", "all_docs.zip")
}

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
# Minimum size check is currently 1000 bytes inside download logic
# Timeout per request is 30 seconds
```

You can change:
- Allowed extensions per type
- Zip names and destination folders
- User-Agent header
- Timeout and minimum-size threshold

---

## ✅ Good Practices for Links
- Make sure each URL points **directly** to the file (not to an HTML page that then serves a file)
- Test a few links manually in your browser
- Prefer `https://` links
- Some hosts may block automated downloads or require cookies/auth; those won’t work without additional handling

---

## 🧹 Troubleshooting
**`FileNotFoundError: uploads\\<file>.xlsx`**
- Always upload via the web form. The app saves into `uploads/` automatically. Don’t bypass the form unless you also update the code to read local files.

**`⚠️ No column for PDF/PPT/DOC links found.`**
- Ensure your column header contains the keyword: `pdf`, `ppt`, or `doc`.

**`❌ Failed: ... → 404`**
- The URL is dead or not publicly accessible. Replace with a working direct download link.

**Excel read failures**
- Ensure `openpyxl` is installed for `.xlsx`.
- For very old `.xls`, install `xlrd==2.0.1`.

**Corrupt or 0–byte files**
- The app skips files ≤ 1 KB. If your server returns HTML or a blocked response, the skip is expected.

---

## 📦 Requirements
See `requirements.txt`:
```
Flask==3.1.2
pandas==2.3.2
openpyxl==3.1.5
requests==2.32.5
```
> Optional for legacy `.xls`: `xlrd==2.0.1`

---

## 🤝 Contributing
PRs and issues are welcome. Please:
1. Open an issue describing the change/bug
2. Fork the repo and create a feature branch
3. Add tests or a clear reproduction if possible
4. Open a PR with a concise description and screenshots/logs where helpful

---

## 📜 License
Choose a license (MIT is a common choice). Add a `LICENSE` file or select one via GitHub’s UI.

---

## 💡 Roadmap ideas
- Live progress via Server-Sent Events (SSE) or websockets
- Retry/backoff and per-host rules
- Parallel downloads with rate limiting
- CSV/Google Sheets support
- Basic auth/cookies support for protected endpoints

---

## 🧪 Sample Testing
If you need sample Excel files for testing, create an `.xlsx` with three columns named like `pdf links`, `doc links`, `ppt links` and paste a few **direct** links. The app will handle the rest.

