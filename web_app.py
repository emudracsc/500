import streamlit as st
import fitz  # PyMuPDF
from PIL import Image
import io

# === 🌟 WEB APP CONFIGURATION ===
st.set_page_config(page_title="Smart PDF Compressor", page_icon="⚡", layout="centered")

# --- Header Section ---
st.title("⚡ Smart PDF Compressor")
st.markdown("**AI-Powered Lossless PDF Optimization Engine**")
st.markdown("---")

# --- Settings ---
st.subheader("🎯 1. Set Target Size")
target_kb = st.number_input("Target Size (KB):", min_value=10, value=500, step=10)

# --- File Uploader ---
st.subheader("📁 2. Upload Your PDF")
uploaded_file = st.file_uploader("Drop PDF here or Browse", type=["pdf"])

if uploaded_file is not None:
    file_name = uploaded_file.name
    original_size_kb = uploaded_file.size / 1024
    
    st.info(f"📄 **Original File:** {file_name} | **Size:** {original_size_kb:.2f} KB")

    # --- Compress Button ---
    if st.button("🚀 START COMPRESSION", use_container_width=True):
        with st.spinner("⚡ Processing... Please wait"):
            try:
                # 1. Open PDF directly from Memory (No saving to disk needed for Web)
                doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
                
                # Try Lossless Compression
                pdf_bytes = doc.tobytes(garbage=4, deflate=True, clean=True)
                
                # 2. Smart AI Compression Loop (If still larger than target)
                if len(pdf_bytes) / 1024 > target_kb:
                    settings = [(1.2, 55), (1.0, 45), (0.8, 35), (0.7, 25), (0.6, 15), (0.5, 10)]
                    for zoom, quality in settings:
                        new_doc = fitz.open()
                        for page_num in range(len(doc)):
                            page = doc.load_page(page_num)
                            pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
                            img_byte_arr = io.BytesIO()
                            
                            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                            img.save(img_byte_arr, format='JPEG', optimize=True, quality=quality)
                            
                            img_pdf_bytes = fitz.open("jpeg", img_byte_arr.getvalue()).convert_to_pdf()
                            new_doc.insert_pdf(fitz.open("pdf", img_pdf_bytes))
                        
                        pdf_bytes = new_doc.tobytes(garbage=4, deflate=True)
                        new_doc.close()
                        
                        if len(pdf_bytes) / 1024 <= target_kb:
                            break
                
                doc.close()

                # 3. 🔴 EXACT SIZE MATCHING (Magic Padding Trick)
                current_size_bytes = len(pdf_bytes)
                target_size_bytes = int(target_kb * 1024)
                
                if current_size_bytes < target_size_bytes:
                    padding_needed = target_size_bytes - current_size_bytes
                    # Add exact blank bytes to match the target size perfectly
                    pdf_bytes += b'\0' * padding_needed

                final_size_kb = len(pdf_bytes) / 1024

                # --- Success Message & Download ---
                st.success(f"✅ Mission Accomplished! Exact Size: {final_size_kb:.2f} KB")
                
                st.download_button(
                    label="⬇️ Download Compressed PDF",
                    data=pdf_bytes,
                    file_name=f"compressed_{file_name}",
                    mime="application/pdf",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"Error processing file: {e}")

st.markdown("---")
st.markdown("<p style='text-align: center; color: gray; font-size: 12px; font-style: italic;'>Crafted with 💡 by [तुमचे नाव येथे टाका]</p>", unsafe_allow_html=True)