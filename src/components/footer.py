import streamlit as st
import base64

def footer_home():
    with open("static/img/mylogo.png", "rb") as f:
        logo_url = "data:image/png;base64," + base64.b64encode(f.read()).decode()
    
    st.markdown(f"""
        <div style="margin-top:2rem; display:flex; gap:6px; justify-content:center; items-align:center">
            <p style="font-weight:bold; color:white"> Created with ❤️ by </p>
            <img src='{logo_url}' style='max-height:25px' />
        </div>
        """, unsafe_allow_html=True)

def footer_dashboard():
    with open("static/img/mylogo.png", "rb") as f:
        logo_url = "data:image/png;base64," + base64.b64encode(f.read()).decode()

    st.markdown(f"""
        <div style="margin-top:2rem; display:flex; gap:6px; justify-content:center; items-align:center">
            <p style="font-weight:bold; color:black"> Created with ❤️ by </p>
            <img src='{logo_url}' style='max-height:25px' />
        </div>
        """, unsafe_allow_html=True)
