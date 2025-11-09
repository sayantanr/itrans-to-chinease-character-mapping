import streamlit as st
import zipfile
import io
import os
from concurrent.futures import ThreadPoolExecutor

# ===============================
# Streamlit Page Config
# ===============================
st.set_page_config(
    page_title="English ➜ Chinese Character Converter (6-Core Optimized)",
    page_icon="🈶",
    layout="centered"
)

st.title("🈶 English → Chinese Character Converter (6-Core Optimized)")
st.write("Upload a ZIP file with .txt files. Each English letter is replaced with the mapped Chinese character using 6 parallel threads.")

# ===============================
# English → Chinese Mapping
# ===============================
char_map = {
    'A': '安', 'B': '百', 'C': '成', 'D': '德', 'E': '恩', 'F': '福', 'G': '光',
    'H': '和', 'I': '一', 'J': '金', 'K': '开', 'L': '力', 'M': '明', 'N': '南',
    'O': '欧', 'P': '平', 'Q': '强', 'R': '荣', 'S': '山', 'T': '天', 'U': '宇',
    'V': '文', 'W': '王', 'X': '信', 'Y': '义', 'Z': '中'
}
for k, v in list(char_map.items()):
    char_map[k.lower()] = v

# ===============================
# Converter Function
# ===============================
def convert_file(name, data):
    """Convert a single .txt file's text content."""
    try:
        text = data.decode("utf-8", errors="ignore")
        converted = "".join([char_map.get(ch, ch) for ch in text])
        return name, converted
    except Exception as e:
        return name, f"[Error converting file: {e}]"

# ===============================
# File Upload + Parallel Processing
# ===============================
uploaded_zip = st.file_uploader("📂 Upload ZIP containing .txt files", type=["zip"])

if uploaded_zip:
    with zipfile.ZipFile(uploaded_zip, "r") as zip_ref:
        text_files = [f for f in zip_ref.namelist() if f.lower().endswith(".txt")]
        output_buffer = io.BytesIO()

        with zipfile.ZipFile(output_buffer, "w", zipfile.ZIP_DEFLATED) as output_zip:
            # Process with 6 parallel threads
            with ThreadPoolExecutor(max_workers=6) as executor:
                futures = []
                for name in text_files:
                    try:
                        data = zip_ref.read(name)
                        futures.append(executor.submit(convert_file, name, data))
                    except:
                        pass

                progress = st.progress(0)
                total = len(futures)
                done_count = 0

                for f in futures:
                    name, result = f.result()
                    output_zip.writestr(name, result)
                    done_count += 1
                    progress.progress(done_count / total)

        st.success("✅ Conversion completed using 6 parallel threads!")
        st.download_button(
            label="⬇️ Download Converted ZIP",
            data=output_buffer.getvalue(),
            file_name="converted_chinese_texts.zip",
            mime="application/zip"
        )
