import os
import requests
import pandas as pd
import zipfile
from flask import Flask, render_template, request, send_from_directory
from werkzeug.utils import secure_filename

app = Flask(__name__)

# === Config ===
UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

FILE_TYPES = {
    "ppt": ([".ppt", ".pptx"], "downloaded_ppts", "all_ppts.zip"),
    "pdf": ([".pdf"], "downloaded_pdfs", "all_pdfs.zip"),
    "doc": ([".doc", ".docx"], "downloaded_docs", "all_docs.zip")
}

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def download_files(filetype, extensions, output_folder, zip_file, df, logs):
    """Download files of a specific type and zip them"""
    col_name = next((col for col in df.columns if filetype in col.lower()), None)
    if not col_name:
        logs.append(f"⚠️ No column for {filetype.upper()} links found.")
        return None

    links = df[col_name].dropna().tolist()
    os.makedirs(output_folder, exist_ok=True)

    downloaded_files = []
    for i, url in enumerate(links, start=1):
        extension = os.path.splitext(url.split("?")[0])[1].lower()
        if extension not in extensions:
            extension = extensions[-1]  # default fallback extension

        file_name = f"{filetype}_{i}{extension}"
        file_path = os.path.join(output_folder, file_name)

        try:
            logs.append(f"⬇️ Downloading {url} ...")
            response = requests.get(url, headers=HEADERS, timeout=30)
            response.raise_for_status()

            with open(file_path, "wb") as f:
                f.write(response.content)

            if os.path.getsize(file_path) > 1000:
                downloaded_files.append(file_path)
                logs.append(f"✅ Saved: {file_name}")
            else:
                logs.append(f"⚠️ Skipped (empty/corrupt): {file_name}")
                os.remove(file_path)

        except Exception as e:
            logs.append(f"❌ Failed: {url} → {e}")

    if downloaded_files:
        zip_path = os.path.join(OUTPUT_FOLDER, zip_file)
        with zipfile.ZipFile(zip_path, "w") as zipf:
            for file in downloaded_files:
                zipf.write(file, os.path.basename(file))
        logs.append(f"📦 Zipped {filetype.upper()}s → {zip_file}")
        return zip_file

    logs.append(f"⚠️ No {filetype.upper()}s downloaded.")
    return None


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "excel_file" not in request.files:
            return "⚠️ No file uploaded", 400

        file = request.files["excel_file"]
        if file.filename == "":
            return "⚠️ Empty filename", 400

        # Save uploaded Excel file
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(file_path)

        base_name = os.path.splitext(filename)[0]  # remove extension for folder/zip naming

        # === Read Excel file (try Sheet1 first, fallback auto) ===
        try:
            try:
                df = pd.read_excel(file_path, sheet_name="Sheet1")
            except Exception:
                df = pd.read_excel(file_path)
        except Exception as e:
            return f"❌ Failed to read Excel: {e}", 400

        logs = []
        zip_files = []

        # Process PDFs, DOCs, PPTs
        for filetype, (extensions, folder, zipfile_name) in FILE_TYPES.items():
            custom_folder = f"{base_name}_{folder}"
            custom_zip = f"{base_name}_{zipfile_name}"

            zip_file = download_files(filetype, extensions, custom_folder, custom_zip, df, logs)
            if zip_file:
                zip_files.append(zip_file)

        return render_template("result.html", logs=logs, zips=zip_files)

    return render_template("index.html")


@app.route("/download/<filename>")
def download_file(filename):
    return send_from_directory(OUTPUT_FOLDER, filename, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True)
