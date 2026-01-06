import streamlit as st

st.title("Hello Council DA Tool")
st.write("If you see this, Streamlit is working!")

import streamlit as st
import pdfplumber
import pandas as pd
import openai

# Load OpenAI API key from secrets.toml
openai.api_key = st.secrets["OPENAI_API_KEY"]

st.title("Council DA Pre-Assessment Tool")
st.write("Upload one or more PDFs to generate summaries and compliance info.")

# Upload PDFs
uploaded_files = st.file_uploader(
    "Choose PDF files",
    type="pdf",
    accept_multiple_files=True
)

if uploaded_files:
    results = []

    for uploaded_file in uploaded_files:
        st.write(f"Processing: {uploaded_file.name}")
        try:
            # Extract text from PDF
            with pdfplumber.open(uploaded_file) as pdf:
                text = ""
                for page in pdf.pages:
                    text += page.extract_text() or ""

            if not text.strip():
                ai_summary = "Error: PDF appears empty or unreadable."
            else:
                # Send text to OpenAI for summary
                response = openai.ChatCompletion.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "system", "content": "You are a planning compliance assistant."},
                        {"role": "user", "content": f"Summarize the following DA info: {text}"}
                    ],
                    temperature=0
                )
                ai_summary = response.choices[0].message.content

            # Add result
            results.append({
                "filename": uploaded_file.name,
                "ai_summary": ai_summary
            })

        except Exception as e:
            results.append({
                "filename": uploaded_file.name,
                "ai_summary": f"Error processing PDF: {e}"
            })

    # Show results in table
    df_results = pd.DataFrame(results)
    st.dataframe(df_results)

    # Download CSV
    csv = df_results.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download CSV",
        data=csv,
        file_name="DA_summary_batch.csv",
        mime="text/csv"
    )

force redeploy
