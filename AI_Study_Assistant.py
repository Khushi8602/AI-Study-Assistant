import streamlit as st
from google import genai
import os
from dotenv import load_dotenv
import PyPDF2  # New library to handle PDFs

# Load the .env file
load_dotenv(override=True)
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    st.error("🚨 Could not find the GOOGLE_API_KEY. Please check your .env file.")
    st.stop()

# Initialize the modern Gemini Client
client = genai.Client(api_key=api_key)

# Configure a wider page layout for better readability
st.set_page_config(page_title="AI Study Assistant", page_icon="📚", layout="centered")
st.title("📚 AI Study Assistant")
st.write("Your all-in-one tool for planning, testing, and summarizing.")

# Create navigation tabs for our three features
tab1, tab2, tab3 = st.tabs(["📅 Study Planner", "🧠 Quiz Generator", "📄 PDF Summarizer"])

# ==========================================
# TAB 1: STUDY PLANNER
# ==========================================
with tab1:
    st.header("Generate a Custom Study Plan")
    topic = st.text_input("What do you want to learn?", key="plan_topic")
    days = st.slider("How many days do you have?", 1, 30, 7)

    if st.button("Generate Study Plan"):
        if topic:
            with st.spinner("Crafting your study plan..."):
                prompt = f"Act as an expert tutor. Create a structured, day-by-day study plan for {topic} spread across {days} days."
                try:
                    response = client.models.generate_content(
                        model='gemini-3.5-flash',
                        contents=prompt
                    )
                    st.success("Plan Generated!")
                    st.markdown(response.text)
                except Exception as e:
                    st.error(f"API Error: {e}")
        else:
            st.warning("Please enter a topic.")

# ==========================================
# TAB 2: QUIZ GENERATOR
# ==========================================
with tab2:
    st.header("Test Your Knowledge")
    quiz_topic = st.text_input("What topic should I quiz you on?", key="quiz_topic")
    difficulty = st.selectbox("Select Difficulty:", ["Beginner", "Intermediate", "Advanced"])
    num_questions = st.slider("Number of questions:", 3, 30, 5)

    if st.button("Generate Quiz"):
        if quiz_topic:
            with st.spinner("Generating questions and answers..."):
                prompt = f"Create a {num_questions}-question {difficulty} level quiz about {quiz_topic}. Format it clearly. First, list all the questions. Then, add a clear separator, and provide the answer key with brief explanations at the bottom."
                try:
                    response = client.models.generate_content(
                        model='gemini-3.5-flash',
                        contents=prompt
                    )
                    st.success("Quiz Generated! No peeking at the answers until you're done.")
                    st.markdown(response.text)
                except Exception as e:
                    st.error(f"API Error: {e}")
        else:
            st.warning("Please enter a topic to be quizzed on.")

# ==========================================
# TAB 3: PDF SUMMARIZER
# ==========================================
with tab3:
    st.header("Read & Summarize Documents")
    uploaded_file = st.file_uploader("Upload a PDF document", type="pdf")
    summary_style = st.radio("How do you want it summarized?",
                             ["Bullet Points", "Detailed Essay", "Explain Like I'm 5"])

    if st.button("Summarize PDF"):
        if uploaded_file is not None:
            with st.spinner("Reading and summarizing your document..."):
                try:
                    # 1. Extract text from the uploaded PDF
                    pdf_reader = PyPDF2.PdfReader(uploaded_file)
                    extracted_text = ""
                    for page in pdf_reader.pages:
                        extracted_text += page.extract_text() + "\n"

                    # 2. Build the prompt with the extracted text
                    prompt = f"Please summarize the following document using this style: {summary_style}.\n\nDocument Text:\n{extracted_text}"

                    # 3. Call the modern Gemini API
                    response = client.models.generate_content(
                        model='gemini-3.5-flash',
                        contents=prompt
                    )
                    st.success("Summary Complete!")
                    st.markdown(response.text)
                except Exception as e:
                    st.error(f"Error processing PDF or calling API: {e}")
        else:
            st.warning("Please upload a PDF file first.")
