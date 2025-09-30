# Healthcare Voice Form Assistant

This project is a Streamlit-based healthcare assistant that uses speech-to-text and LLMs to auto-fill patient forms.

Users can speak into their mic, and the app extracts relevant details like name, age, symptoms, doctor, and appointment time into a structured form, ready to download as CSV.

## Features

Voice input: Record patient details using browser mic.

AI-powered extraction:

    Transcribes speech using Groq Whisper API.

    Extracts structured form fields using Google Gemini 1.5 Flash.

Auto-filled medical form with fields like name, age, gender, doctor, symptoms, etc.

Export as CSV for easy storage and processing.

Healthcare-focused prompts ensure accuracy and normalization (e.g., DOB → DD-MM-YYYY).

## Tech Stack

Streamlit
 → UI & app framework

streamlit-mic-recorder
 → Browser mic recording

Groq Whisper API
 → Fast transcription

Google Gemini API
 → LLM-based field extraction

Pandas
 → Data handling & CSV export

## Project Structure

 healthcare-voice-form/
 ┣ app.py              # Main Streamlit app
 ┣ assistant.mp4       # Avatar video
 ┣ requirements.txt    # Python dependencies
 ┣ .env.example        # Example environment file
 ┗ README.md           # Project documentation


##  Started

### 1. Clone the Repository
### 2. Create Virtual Environment & Install Dependencies
### 3. Setup Environment Variables
### 4. Run the App

## Example Workflow

    Open the app and play the avatar video.

    Record details via mic.

    AI extracts information and auto-fills the form.

    Download the form as CSV.

## Requirements

Python 3.9+

Streamlit

Groq API key

Google Gemini API key

## Future Improvements

Add database integration (MySQL/Postgres).

Support multi-language transcription.

Integrate with hospital appointment systems.