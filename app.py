import streamlit as st
from google import genai
from youtube_transcript_api import YouTubeTranscriptApi
from pypdf import PdfReader
from fpdf import FPDF
import re

st.set_page_config(page_title="All-in-One Study AI", page_icon="🎓", layout="wide")
st.title("🎓 All-in-One Study & PDF Notes Assistant")

api_key = st.sidebar.text_input("Free Gemini API Key dalein:", type="password").strip()
st.sidebar.markdown("[Free API Key yahan se lein](https://aistudio.google.com)")

def get_client(key):
    if key.startswith("AQ."):
        return genai.Client(vertexai=True, api_key=key)
    return genai.Client(api_key=key)

def create_pdf(title, content):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 15)
    clean_title = title.encode('latin-1', 'replace').decode('latin-1')
    pdf.cell(0, 10, clean_title, ln=True, align="C")
    pdf.ln(5)
    pdf.set_font("Arial", size=11)
    clean_text = content.encode('latin-1', 'replace').decode('latin-1')
    pdf.multi_cell(0, 7, clean_text)
    return bytes(pdf.output())

def get_youtube_id(url):
    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url)
    return match.group(1) if match else None

tab1, tab2, tab3 = st.tabs(["📝 Topic & Question Answer", "🎥 YouTube Video Notes", "📄 PDF se Notes / Q&A"])

with tab1:
    subject = st.selectbox("Subject chunein:", ["Zoology", "Botany", "Chemistry", "SSC CHSL (GS/Math/Reasoning)", "Other"])
    question = st.text_area("Apna Topic ya Question likhein:")
    if st.button("Answer aur Notes Banao", key="btn1"):
        if not api_key:
            st.warning("Pehle left sidebar mein API Key dalein.")
        elif not question:
            st.warning("Koi topic ya question likhein.")
        else:
            try:
                client = get_client(api_key)
                with st.spinner("Notes taiyar ho rahe hain..."):
                    prompt = f"Subject: {subject}\nQuery: {question}\n\nExplain clearly in simple English so it exports cleanly to PDF. Include: 1. Direct Answer & Concept, 2. Structured Exam Notes (bullet points), 3. 5 Practice MCQs with answers."
                    res = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
                    st.markdown(res.text)
                    pdf_data = create_pdf(f"{subject} Notes", res.text)
                    st.download_button("📥 Download PDF", pdf_data, "topic_notes.pdf", "application/pdf")
            except Exception as e:
                st.error(f"Error aaya: {e}")

with tab2:
    yt_url = st.text_input("YouTube Video ka Link paste karein:")
    if st.button("Video se Notes Banao", key="btn2") and api_key and yt_url:
        vid_id = get_youtube_id(yt_url)
        if not vid_id:
            st.error("Sahi YouTube link dalein.")
        else:
            try:
                with st.spinner("Video ka transcript padhkar notes ban rahe hain..."):
                    transcript_list = YouTubeTranscriptApi.get_transcript(vid_id, languages=['hi', 'en'])
                    full_text = " ".join([t['text'] for t in transcript_list])
                    client = get_client(api_key)
                    prompt = f"Convert this YouTube lecture transcript into clean, structured exam notes in English with headings, bullet points, key formulas/facts, and a quick summary:\n\n{full_text[:25000]}"
                    res = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
                    st.markdown(res.text)
                    pdf_data = create_pdf("YouTube Lecture Notes", res.text)
                    st.download_button("📥 Download Video Notes PDF", pdf_data, "youtube_notes.pdf", "application/pdf")
            except Exception as e:
                st.error(f"Error: {e}")

with tab3:
    uploaded_pdf = st.file_uploader("Apni Book ya Notes ki PDF upload karein:", type=["pdf"])
    pdf_task = st.text_input("Is PDF se kya chahiye?", value="Make detailed exam-oriented short notes from this PDF")
    if st.button("PDF Process Karein", key="btn3") and api_key and uploaded_pdf:
        try:
            with st.spinner("PDF padhkar notes ban rahe hain..."):
                reader = PdfReader(uploaded_pdf)
                pdf_text = ""
                for page in reader.pages[:15]:
                    pdf_text += page.extract_text() or ""
                client = get_client(api_key)
                prompt = f"Task: {pdf_task}\nWrite output in clean English for PDF export:\n\n{pdf_text[:25000]}"
                res = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
                st.markdown(res.text)
                pdf_data = create_pdf("PDF Summary Notes", res.text)
                st.download_button("📥 Download Summary PDF", pdf_data, "pdf_summary.pdf", "application/pdf")
        except Exception as e:
            st.error(f"Error: {e}")
            
