from flask import Flask, request, render_template_string, send_file
import subprocess
import os
import glob
import io

app = Flask(__name__)

# Path to cookies.txt
COOKIES_FILE = "cookies.txt"
if not os.path.exists(COOKIES_FILE):
    raise FileNotFoundError(f"{COOKIES_FILE} not found. Please put it in the same folder as app.py")

# Folder on F: drive to store videos temporarily
DOWNLOAD_FOLDER = r"F:\\yt_temp"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# HTML form
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>YouTube Downloader</title>
</head>
<body style="font-family: Arial; text-align:center; margin-top:50px;">
    <h1>📥 YouTube Downloader</h1>
    <form method="POST">
        <input type="text" name="url" placeholder="Enter YouTube URL" required style="width:400px;">
        <br><br>
        <button type="submit">Download</button>
    </form>
    {% if message %}
        <p>{{ message }}</p>
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        url = request.form.get("url")
        if url:
            try:
                # Download video directly to F:\yt_temp
                subprocess.run([
                    "yt-dlp",
                    "--cookies", COOKIES_FILE,
                    "-o", os.path.join(DOWNLOAD_FOLDER, "%(title)s.%(ext)s"),
                    url
                ], check=True)

                # Find the downloaded file
                files = glob.glob(os.path.join(DOWNLOAD_FOLDER, "*"))
                if not files:
                    return "❌ No file downloaded"

                file_path = files[0]

                # Read into memory
                with open(file_path, "rb") as f:
                    file_bytes = io.BytesIO(f.read())

                # Get filename for download
                filename = os.path.basename(file_path)

                # Delete file from F: after reading
                os.remove(file_path)

                return send_file(file_bytes, as_attachment=True, download_name=filename)

            except subprocess.CalledProcessError as e:
                return f"❌ Error: {e}"
    return render_template_string(HTML_PAGE)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)















