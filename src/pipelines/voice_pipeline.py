from resemblyzer import VoiceEncoder, preprocess_wav
import numpy as np
import io
import librosa
import streamlit as st

@st.cache_resource
def load_voice_encoder():
    return VoiceEncoder()

def get_voice_embedding(audio_bytes):
    try:
        # Load cached VoiceEncoder
        encoder = load_voice_encoder()
        
        # Load audio bytes into a float array at 16kHz
        audio, sr = librosa.load(io.BytesIO(audio_bytes), sr=16000)
        
        # Preprocess waveform & extract 256-d embedding vector
        wav = preprocess_wav(audio)
        embedding = encoder.embed_utterance(wav)
        
        return embedding.tolist()
    
    except Exception as e:
        st.error(f"Voice recog error: {str(e)}")
        return None
    
    
import numpy as np

def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    
    if norm_a == 0 or norm_b == 0:
        return 0.0
        
    return float(np.dot(a, b) / (norm_a * norm_b))

def identify_speaker(new_embedding, candidates_dict, threshold=0.65):
    if new_embedding is None or not candidates_dict: 
        return None, 0.0 

    best_sid = None 
    best_score = -1.0 

    for sid, stored_embedding in candidates_dict.items(): 
        if stored_embedding is not None:
            similarity = cosine_similarity(new_embedding, stored_embedding)
            if similarity > best_score: 
                best_score = similarity 
                best_sid = sid 

    if best_score >= threshold:
        return best_sid, best_score 

    return None, best_score 

def process_bulk_audio(audio_bytes, candidates_dict, threshold=0.65):

    try:
        encoder = load_voice_encoder()

        audio, sr = librosa.load(io.BytesIO(audio_bytes), sr=16000)
        segments = librosa.effects.split(audio, top_db=30)

        identified_results = {}

        for start, end in segments:

            if (end-start) < sr * 0.5:
                continue
            segment_audio = audio[start:end]
            wav = preprocess_wav(segment_audio)
            embedding = encoder.embed_utterance(wav)
            
            sid, score = identify_speaker(embedding, candidates_dict, threshold)

            if sid:
                if sid not in identified_results or score > identified_results[sid]:
                    identified_results[sid] = score

        return identified_results
    except Exception as e:
        st.error('Bulk process error')