import streamlit as st


def inject_page_styles():
    st.markdown("""
    <style>
        .block-container {max-width:1280px; padding-top:2rem; padding-bottom:4rem;}
        [data-testid="stSidebar"] {border-right:1px solid rgba(128,128,128,.16);}
        .page-head {padding:1.5rem 1.7rem; border-radius:20px; color:white; margin-bottom:1.4rem;
            background:linear-gradient(125deg,#082f49 0%,#0369a1 62%,#14b8a6 100%);
            box-shadow:0 14px 40px rgba(2,132,199,.18);}
        .page-head h1 {margin:0 0 .3rem; font-size:clamp(1.8rem,4vw,2.6rem);}
        .page-head p {margin:0; opacity:.84;}
    </style>
    """, unsafe_allow_html=True)


def page_header(title, subtitle):
    st.markdown(
        f'<div class="page-head"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )
