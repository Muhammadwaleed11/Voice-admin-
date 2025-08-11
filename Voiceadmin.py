import streamlit as st
import requests
import os
import time
from datetime import datetime
import base64

# Configuration
BACKEND_URL = "http://localhost:3000"  # Update with your backend URL
DEFAULT_VOICE = "21m00Tcm4TlvDq8ikWAM"  # Default voice ID (Rachel from ElevenLabs)

# Helper functions
def autoplay_audio(file_path):
    with open(file_path, "rb") as f:
        data = f.read()
        b64 = base64.b64encode(data).decode()
        md = f"""
            <audio controls autoplay>
            <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
            </audio>
            """
        st.markdown(md, unsafe_allow_html=True)

def get_voices():
    response = requests.get(f"{BACKEND_URL}/voices")
    return response.json() if response.status_code == 200 else None

def synthesize_voice(text, voice_id, settings=None, title=None):
    payload = {
        "script": text,
        "voice": voice_id,
        "voiceSettings": settings or {},
        "projectTitle": title or f"Voiceover {datetime.now().strftime('%Y-%m-%d')}"
    }
    response = requests.post(f"{BACKEND_URL}/synthesize", json=payload)
    return response.json() if response.status_code == 200 else None

def get_projects():
    response = requests.get(f"{BACKEND_URL}/projects")
    return response.json() if response.status_code == 200 else None

# Main App
def main():
    st.set_page_config(page_title="Unlimited AI Voice Studio", page_icon="🎙️", layout="wide")

    # Initialize session state
    if "voices" not in st.session_state:
        st.session_state.voices = None
    if "projects" not in st.session_state:
        st.session_state.projects = None
    if "current_project" not in st.session_state:
        st.session_state.current_project = None
    if "processing" not in st.session_state:
        st.session_state.processing = False

    # Sidebar
    with st.sidebar:
        st.image("https://elevenlabs.io/images/logo-black.svg", width=150)
        st.title("Unlimited AI Voice Studio")
        st.success("🎉 100% FREE - No Limits - No Credits - No Tokens")
        
        # Quick info
        st.markdown("""
        **Features:**
        - Unlimited voice generation
        - Up to 10 hours continuous audio
        - No registration required
        - Commercial use allowed
        """)

    # Main Content
    st.markdown("""
    <style>
    .big-font {
        font-size:18px !important;
    }
    </style>
    """, unsafe_allow_html=True)
 # Load voices if not loaded
    if not st.session_state.voices:
        voices_data = get_voices()
        if voices_data and voices_data.get("success"):
            st.session_state.voices = voices_data["voices"]

    # Main tabs
    tab1, tab2 = st.tabs(["Create Voiceover", "My Projects"])
    
    with tab1:
        st.header("🎙️ Create Unlimited Voiceovers")
        st.markdown('<p class="big-font">Generate up to 10 hours of continuous audio in one click</p>', unsafe_allow_html=True)
        
        # Voice selection
        if st.session_state.voices:
            voice_options = {v["name"]: v["voice_id"] for v in st.session_state.voices}
            selected_voice_name = st.selectbox(
                "Select Voice",
                options=list(voice_options.keys()),
                index=0
            )
            selected_voice_id = voice_options[selected_voice_name]
            
            # Show voice details
            selected_voice = next(v for v in st.session_state.voices if v["name"] == selected_voice_name)
            with st.expander("Voice Details"):
                col1, col2 = st.columns(2)
                col1.write(f"**Category:** {selected_voice.get('category', 'N/A')}")
                col1.write(f"**Accent:** {selected_voice.get('accent', 'N/A')}")
                col2.write(f"**Age:** {selected_voice.get('age', 'N/A')}")
                col2.write(f"**Description:** {selected_voice.get('description', 'N/A')}")
                
                if selected_voice.get("preview_url"):
                    st.audio(selected_voice["preview_url"], format="audio/mp3")
        else:
            st.warning("Loading voices...")
            selected_voice_id = DEFAULT_VOICE
        
        # Voice settings
        with st.expander("Advanced Voice Settings"):
            col1, col2, col3 = st.columns(3)
            stability = col1.slider("Stability", 0.0, 1.0, 0.7, 0.01)
            similarity = col2.slider("Similarity Boost", 0.0, 1.0, 0.8, 0.01)
            style = col3.slider("Style", 0.0, 1.0, 0.2, 0.01)
            speaker_boost = st.checkbox("Speaker Boost", value=True)
            
            voice_settings = {
                "stability": stability,
                "similarity_boost": similarity,
                "style": style,
                "use_speaker_boost": speaker_boost
            }
        
        # Text input - larger area for long scripts
        text = st.text_area(
            "Enter your text (up to 360,000 characters ≈ 10 hours audio)",
            height=300,
            placeholder="Paste your long script here...",
            help="For best results, break into paragraphs with blank lines between them"
        )
        
        # Project title
        project_title = st.text_input(
            "Project Title (optional)",
            value=f"Voiceover {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        )
        
        # Submit button
        if st.button("Generate Voiceover", disabled=st.session_state.processing):
            if not text.strip():
                st.error("Please enter some text")
            else:
                st.session_state.processing = True
                with st.spinner("Generating voiceover... (This may take several minutes for long texts)"):
                    result = synthesize_voice(
                        text,
                        selected_voice_id,
                        voice_settings,
                        project_title
                    )
                    
                    if result and result.get("success"):
                        st.success("Voiceover generated successfully!")
                        st.session_state.projects = None  # Force reload projects
                        
                        # Download link
                        audio_url = f"{BACKEND_URL}{result['downloadUrl']}"
                        st.audio(audio_url, format="audio/mp3")
                        
                        # Show stats
                        col1, col2 = st.columns(2)
                        col1.metric("Characters Processed", len(text))
                        col2.metric("Processing Time", f"{result['processingTime']/1000:.1f} seconds")
                      # Auto-download for long files
                        if len(text) > 10000:  # For very long scripts
                            audio_bytes = requests.get(audio_url).content
                            st.download_button(
                                label="Download Large File",
                                data=audio_bytes,
                                file_name=f"long_voiceover_{datetime.now().strftime('%Y%m%d')}.mp3",
                                mime="audio/mpeg"
                            )
                    else:
                        st.error("Failed to generate voiceover. Please try again.")
                st.session_state.processing = False
    
    with tab2:
        st.header("📂 My Generated Voiceovers")
        
        projects_data = get_projects()
        if projects_data and projects_data.get("success"):
            st.session_state.projects = projects_data["projects"]
            for project in st.session_state.projects:
                with st.expander(f"{project['title']} - {project['created_at']}"):
                    col1, col2 = st.columns([3, 1])
                    col1.write(f"**Voice:** {project['voice_name']}")
                    col1.write(f"**Status:** {project['status']}")
                    
                    if project['audio_file']:
                        audio_url = f"{BACKEND_URL}/downloads/{project['audio_file']}"
                        col1.audio(audio_url, format="audio/mp3")
                        
                        # Download button
                        audio_bytes = requests.get(audio_url).content
                        col2.download_button(
                            label="Download",
                            data=audio_bytes,
                            file_name=project['audio_file'],
                            mime="audio/mpeg"
                        )
                    
                    if col2.button("Delete", key=f"del_{project['id']}"):
                        response = requests.delete(f"{BACKEND_URL}/projects/{project['id']}")
                        if response.status_code == 200:
                            st.success("Project deleted")
                            st.session_state.projects = None  # Force reload
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.error("Failed to delete project")
        else:
            st.info("No projects found. Create your first voiceover!")

if __name__ == "__main__":
    main()
```
