import os
import requests
import pandas as pd
import zipfile
from flask import Flask, render_template, request, send_from_directory

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

FILE_TYPES = {
    "ppt": ([".ppt", ".pptx"], "downloaded_ppts", "all_ppts.zip"),
    "pdf": ([".pdf"], "downloaded_pdfs", "all_pdfs.zip"),
    "doc": ([".doc", ".docx"], "downloaded_docs", "all_docs.zip")
}

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def download_files(filetype, extensions, output_folder, zip_file, df, logs):
    col_name = None
    for col in df.columns:
        if filetype in col.lower():
            col_name = col
            break

    if col_name is None:
        logs.append(f"⚠️ No column for {filetype.upper()} links.")
        return None

    links = df[col_name].dropna().tolist()
    os.makedirs(output_folder, exist_ok=True)

    downloaded_files = []
    for i, url in enumerate(links, start=1):
        extension = os.path.splitext(url.split("?")[0])[1].lower()
        if extension not in extensions:
            extension = extensions[-1]
        file_name = f"{filetype}_{i}{extension}"
        file_path = os.path.join(output_folder, file_name)

        try:
            logs.append(f"⬇️ Downloading {url} ...")
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()

            with open(file_path, "wb") as f:
                f.write(response.content)

            if os.path.getsize(file_path) > 1000:
                downloaded_files.append(file_path)
                logs.append(f"✅ Saved: {file_path}")
            else:
                logs.append(f"⚠️ Skipped (empty/corrupt): {file_path}")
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
    else:
        logs.append(f"⚠️ No {filetype.upper()}s downloaded.")
        return None


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files["excel_file"]
        if not file:
            return "No file uploaded", 400

        # Save uploaded file
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(file_path)

        # 🔹 Extract base name (without extension)
        base_name = os.path.splitext(file.filename)[0]

        df = pd.read_excel(file_path, sheet_name="Sheet1")

        logs = []
        zip_files = []
        for filetype, (extensions, folder, zipfile_name) in FILE_TYPES.items():
            # 🔹 Customize folder and zip names using user file name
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
