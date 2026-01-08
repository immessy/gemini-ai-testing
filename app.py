import os
import streamlit as st
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from google import genai

st.set_page_config(page_title="Spotify Judge", page_icon="🎵", layout="centered")

st.title("🎵 The AI Music Critic")
st.write("I will judge your Spotify history using Gemini. Be warned: I am harsh.")

st.sidebar.header("Configuration")
gemini_key = st.sidebar.text_input("Gemini API Key", type="password")
spotify_client_id = st.sidebar.text_input("Spotify Client ID", type="password")
spotify_client_secret = st.sidebar.text_input("Spotify Client Secret", type="password")

REDIRECT_URI = "http://127.0.0.1:8888/callback"

def get_spotify_data(sp):
    try:
        results = sp.current_user_top_tracks(limit=20, time_range='short_term')
        track_list = []
        for idx, item in enumerate(results['items']):
            track = item['name']
            artist = item['artists'][0]['name']
            track_list.append(f"{idx+1}. {track} by {artist}")
        return "\n".join(track_list)
    except Exception as e:
        st.error(f"Error fetching Spotify data: {e}")
        return None

def get_gemini_judgment(history_text, api_key):
    try:
        client = genai.Client(api_key=api_key)
        
        prompt = f"""
        You are a snobby, high-brow music critic. 
        Here is a user's recent top 20 listening history:
        
        {history_text}
        
        Please provide a response with the following structure:
        1. **The Vibe:** One sentence describing their current mood.
        2. **The Roast:** A 2-3 sentence roast about their specific questionable choices.
        3. **The Verdict:** Is this taste GOOD or BAD?
        4. **Score:** Rate it out of 10.
        """

        response = client.models.generate_content(
            model="gemini-flash-latest",
            contents=prompt
        )
        return response.text
        
    except Exception as e:
        st.error(f"Gemini Error: {e}")
        return None

if gemini_key and spotify_client_id and spotify_client_secret:
    sp_oauth = SpotifyOAuth(
        client_id=spotify_client_id,
        client_secret=spotify_client_secret,
        redirect_uri=REDIRECT_URI,
        scope="user-top-read",
        cache_handler=spotipy.cache_handler.MemoryCacheHandler() 
    )

    if st.button("Judge My Taste 🚀"):
        st.info("Authenticating with Spotify... check your browser!")
        
        try:
            sp = spotipy.Spotify(auth_manager=sp_oauth)
            
            with st.spinner("Raiding your listening history..."):
                history_text = get_spotify_data(sp)
            
            if history_text:
                st.success("History captured! Asking the judge...")
                with st.expander("View Raw Data"):
                    st.text(history_text)
                
                with st.spinner("Consulting Gemini..."):
                    verdict = get_gemini_judgment(history_text, gemini_key)
                    
                if verdict:
                    st.divider()
                    st.markdown(verdict)
                    st.balloons()
                    
        except Exception as e:
            st.error(f"An error occurred: {e}")
            st.write("Tip: Ensure your Redirect URI is set to http://127.0.0.1:8888/callback in the Spotify Dashboard.")

else:
    st.warning("👈 Please enter your API keys in the sidebar to proceed.")