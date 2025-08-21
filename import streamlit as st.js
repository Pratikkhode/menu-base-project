import streamlit as st
import random

# --- Custom CSS for gradient background ---
st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        min-height: 100vh;
    }
    .quote-box {
        background: #fffbe7;
        border-radius: 12px;
        padding: 2rem;
        margin: 2rem 0;
        box-shadow: 0 4px 24px rgba(0,0,0,0.08);
        font-size: 1.2rem;
        text-align: center;
        color: #222;
    }
    .author {
        color: #888;
        font-size: 1rem;
        margin-top: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🌟 Random Inspiring Quotes Generator")
st.write("Click the button below to get a dose of inspiration!")

quotes = [
    {"quote": "The only way to do great work is to love what you do.", "author": "Steve Jobs"},
    {"quote": "Success is not final, failure is not fatal: It is the courage to continue that counts.", "author": "Winston Churchill"},
    {"quote": "Your time is limited, so don’t waste it living someone else’s life.", "author": "Steve Jobs"},
    {"quote": "Believe you can and you’re halfway there.", "author": "Theodore Roosevelt"},
    {"quote": "Dream big and dare to fail.", "author": "Norman Vaughan"},
    {"quote": "What you get by achieving your goals is not as important as what you become by achieving your goals.", "author": "Zig Ziglar"},
    {"quote": "Act as if what you do makes a difference. It does.", "author": "William James"},
    {"quote": "Happiness is not something ready made. It comes from your own actions.", "author": "Dalai Lama"},
    {"quote": "It always seems impossible until it’s done.", "author": "Nelson Mandela"},
    {"quote": "If you want to lift yourself up, lift up someone else.", "author": "Booker T. Washington"},
]

if st.button("✨ Show Me a Quote!"):
    q = random.choice(quotes)
    st.markdown(f"""
        <div class="quote-box">
            “{q['quote']}”
            <div class="author">— {q['author']}</div>
        </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
        <div class="quote-box">
            “Be yourself; everyone else is already taken.”
            <div class="author">— Oscar Wilde</div>
        </div>
    """, unsafe_allow_html=True)

st.write("Made with ❤️ using Streamlit.")

# End of app.py
