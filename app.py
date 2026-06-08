import streamlit as st
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from PIL import Image
from html import escape
import re

# Set up page configuration with customized layout
st.set_page_config(page_title="BeautyIQ – AI Skincare Recommender", page_icon="✨", layout="wide")

# Custom CSS for premium glassmorphism, luxury spa aesthetics, and micro-animations
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400..900;1,400..900&family=Plus+Jakarta+Sans:ital,wght@0,200..800;1,200..800&display=swap');
        
        /* General background and font settings */
        .stApp {
            background: radial-gradient(circle at 10% 20%, #13141f 0%, #08090f 90%) !important;
            color: #e2e3eb !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
        }
        
        /* Elegant serif styling for headers */
        h1, h2, h3, .brand-title {
            font-family: 'Playfair Display', serif !important;
            background: linear-gradient(120deg, #e5b3a3 30%, #d4a373 70%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
            letter-spacing: -0.5px;
        }
        
        /* Hero banner style */
        .hero-banner {
            background: linear-gradient(135deg, rgba(229, 179, 163, 0.08) 0%, rgba(138, 129, 248, 0.03) 100%);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 24px;
            padding: 40px;
            text-align: center;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
        }
        
        .hero-subtitle {
            color: #a5a9bc;
            font-size: 1.15rem;
            margin-top: 10px;
            max-width: 600px;
            margin-left: auto;
            margin-right: auto;
        }
        
        /* Stats card grid */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0 40px 0;
        }
        
        .stat-card {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 16px;
            padding: 20px;
            text-align: center;
            transition: all 0.3s ease;
        }
        
        .stat-card:hover {
            border-color: rgba(229, 179, 163, 0.2);
            background: rgba(255, 255, 255, 0.04);
            transform: translateY(-2px);
        }
        
        .stat-val {
            font-family: 'Playfair Display', serif;
            font-size: 2.2rem;
            color: #e5b3a3;
            font-weight: 700;
            margin-bottom: 5px;
        }
        
        .stat-lbl {
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: #a5a9bc;
        }
        
        /* Video wrapper styling */
        .video-container {
            display: flex;
            justify-content: center;
            margin: 30px 0;
        }
        
        video {
            max-width: 800px;
            width: 100%;
            height: auto;
            border-radius: 20px;
            border: 1px solid rgba(255, 255, 255, 0.1);
            box-shadow: 0 15px 40px rgba(0, 0, 0, 0.6);
        }
        
        /* Product Cards Grid and styling */
        .product-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 20px;
            padding: 10px 0;
        }
        
        .product-card {
            background: rgba(255, 255, 255, 0.02);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.06);
            border-radius: 16px;
            transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            height: 480px;
            overflow: hidden;
        }
        
        .product-card:hover {
            transform: translateY(-8px);
            border-color: rgba(229, 179, 163, 0.3);
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.4), 0 0 15px rgba(229, 179, 163, 0.1);
            background: rgba(255, 255, 255, 0.03);
        }
        
        .card-header-gradient {
            height: 70px;
            position: relative;
            display: flex;
            align-items: center;
            justify-content: center;
            border-bottom: 1px solid rgba(255, 255, 255, 0.04);
        }
        
        .category-icon-circle {
            width: 44px;
            height: 44px;
            background: rgba(13, 14, 21, 0.7);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 18px;
        }
        
        .brand-badge {
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 1.5px;
            color: #e5b3a3;
            font-weight: 700;
            margin-bottom: 6px;
        }
        
        .product-title {
            font-family: 'Playfair Display', serif;
            font-size: 1.1rem;
            font-weight: 700;
            color: #ffffff;
            margin-bottom: 8px;
            line-height: 1.35;
            height: 2.7em;
            overflow: hidden;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
        }
        
        .category-badge {
            font-size: 0.65rem;
            font-weight: 700;
            text-transform: uppercase;
            padding: 2px 8px;
            border-radius: 12px;
            margin-right: 6px;
            display: inline-block;
        }
        
        .match-badge {
            background: rgba(138, 129, 248, 0.12);
            color: #a29bfe;
            border: 1px solid rgba(138, 129, 248, 0.3);
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 0.65rem;
            font-weight: 700;
            display: inline-block;
            margin-right: 6px;
        }
        
        .effect-tag {
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.06);
            color: #bcc0d1;
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 0.65rem;
            margin-right: 4px;
            margin-bottom: 4px;
            display: inline-block;
        }
        
        .product-description {
            font-size: 0.8rem;
            color: #9ea2b6;
            line-height: 1.4;
            height: 4.2em;
            overflow: hidden;
            display: -webkit-box;
            -webkit-line-clamp: 3;
            -webkit-box-orient: vertical;
            margin-top: 8px;
            margin-bottom: 0;
        }
        
        .price-tag {
            font-size: 1.15rem;
            font-weight: 800;
            color: #ffffff;
            border-top: 1px solid rgba(255, 255, 255, 0.04);
            padding-top: 10px;
            margin-bottom: 8px;
        }
        
        .cta-button {
            background: linear-gradient(90deg, #e5b3a3, #d4a373);
            color: #0d0e15 !important;
            text-decoration: none !important;
            font-weight: 800;
            padding: 8px 12px;
            border-radius: 8px;
            text-align: center;
            display: block;
            transition: all 0.2s ease;
            font-size: 0.8rem;
            letter-spacing: 0.5px;
        }
        
        .cta-button:hover {
            background: linear-gradient(90deg, #f0c5b7, #e0b485);
            transform: translateY(-1px);
            box-shadow: 0 4px 10px rgba(229, 179, 163, 0.2);
        }
        
        /* Skin Passport Styling */
        .skin-passport {
            background: linear-gradient(135deg, rgba(229, 179, 163, 0.05), rgba(138, 129, 248, 0.05));
            border: 1px solid rgba(229, 179, 163, 0.15);
            border-radius: 20px;
            padding: 24px;
            margin-bottom: 30px;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
            backdrop-filter: blur(8px);
        }
        
        /* Routine builder layout styling */
        .routine-grid {
            display: flex;
            flex-direction: column;
            gap: 24px;
            margin-top: 20px;
        }
        
        .routine-step-container {
            background: rgba(255, 255, 255, 0.015);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 20px;
            padding: 20px;
            display: flex;
            flex-direction: row;
            align-items: center;
            gap: 20px;
            transition: all 0.3s ease;
        }
        
        .routine-step-container:hover {
            border-color: rgba(229, 179, 163, 0.25);
            background: rgba(255, 255, 255, 0.03);
            box-shadow: 0 10px 25px rgba(0,0,0,0.3);
        }
        
        .routine-step-indicator {
            min-width: 60px;
            height: 60px;
            border-radius: 50%;
            background: linear-gradient(135deg, rgba(229, 179, 163, 0.2), rgba(138, 129, 248, 0.2));
            border: 1px solid rgba(229, 179, 163, 0.3);
            display: flex;
            align-items: center;
            justify-content: center;
            font-family: 'Playfair Display', serif;
            font-size: 1.5rem;
            font-weight: 700;
            color: #e5b3a3;
        }
        
        .routine-step-info {
            flex-grow: 1;
        }
        
        .routine-step-meta {
            font-size: 0.75rem;
            text-transform: uppercase;
            color: #d4a373;
            letter-spacing: 1.5px;
            font-weight: 700;
            margin-bottom: 2px;
        }
        
        .routine-step-title {
            font-family: 'Playfair Display', serif;
            font-size: 1.25rem;
            color: #ffffff;
            margin-bottom: 8px;
            font-weight: 700;
        }
        
        /* Form fields custom styling */
        .stSelectbox div[data-baseweb="select"] {
            background-color: rgba(255, 255, 255, 0.03) !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            border-radius: 10px !important;
            color: #ffffff !important;
        }
        
        .stMultiSelect div[data-baseweb="select"] {
            background-color: rgba(255, 255, 255, 0.03) !important;
            border: 1px solid rgba(255, 255, 255, 0.1) !important;
            border-radius: 10px !important;
        }
        
        /* Ingredient glossary cards */
        .glossary-card {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(255, 255, 255, 0.05);
            border-radius: 16px;
            padding: 20px;
            height: 100%;
            transition: all 0.3s ease;
            cursor: pointer;
        }
        
        .glossary-card:hover {
            border-color: rgba(138, 129, 248, 0.3);
            background: rgba(138, 129, 248, 0.02);
            transform: translateY(-3px);
        }
        
        .glossary-title {
            font-size: 1.2rem;
            font-weight: 700;
            color: #ffffff;
            margin-bottom: 8px;
            font-family: 'Playfair Display', serif;
        }
        
        .glossary-tag {
            background: rgba(229, 179, 163, 0.1);
            color: #e5b3a3;
            border: 1px solid rgba(229, 179, 163, 0.2);
            padding: 1px 6px;
            border-radius: 4px;
            font-size: 0.65rem;
            display: inline-block;
            margin-bottom: 8px;
        }
        
        /* Streamlit buttons custom overrides */
        .stButton button {
            background: linear-gradient(90deg, #8a81f8, #6c5ce7) !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            border-radius: 10px !important;
            border: none !important;
            padding: 10px 24px !important;
            transition: all 0.2s ease !important;
        }
        
        .stButton button:hover {
            transform: scale(1.02) !important;
            box-shadow: 0 5px 15px rgba(138, 129, 248, 0.3) !important;
        }
        
        /* Custom scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
        }
        ::-webkit-scrollbar-track {
            background: #08090f;
        }
        ::-webkit-scrollbar-thumb {
            background: rgba(229, 179, 163, 0.2);
            border-radius: 4px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: rgba(229, 179, 163, 0.4);
        }
    </style>
""", unsafe_allow_html=True)

# Helper function to get clean UI style matching categories
def get_category_style(category):
    cat = str(category).lower()
    if 'cleans' in cat or 'wash' in cat or 'soap' in cat:
        return {
            "icon": "🧼",
            "bg": "linear-gradient(135deg, rgba(74, 222, 128, 0.15) 0%, rgba(34, 197, 94, 0.05) 100%)",
            "theme": "Cleanser",
            "badge_color": "#4ade80"
        }
    elif 'toner' in cat or 'mist' in cat:
        return {
            "icon": "💦",
            "bg": "linear-gradient(135deg, rgba(96, 165, 250, 0.15) 0%, rgba(59, 130, 246, 0.05) 100%)",
            "theme": "Toner",
            "badge_color": "#60a5fa"
        }
    elif 'serum' in cat or 'treatment' in cat or 'ampoule' in cat or 'essence' in cat:
        return {
            "icon": "🧪",
            "bg": "linear-gradient(135deg, rgba(192, 132, 252, 0.15) 0%, rgba(147, 51, 234, 0.05) 100%)",
            "theme": "Serum & Treatment",
            "badge_color": "#c084fc"
        }
    elif 'moistur' in cat or 'cream' in cat or 'lotion' in cat or 'night' in cat:
        return {
            "icon": "🧴",
            "bg": "linear-gradient(135deg, rgba(244, 114, 182, 0.15) 0%, rgba(219, 39, 119, 0.05) 100%)",
            "theme": "Moisturizer",
            "badge_color": "#f472b6"
        }
    elif 'sun' in cat or 'uv' in cat:
        return {
            "icon": "☀️",
            "bg": "linear-gradient(135deg, rgba(253, 224, 71, 0.15) 0%, rgba(234, 179, 8, 0.05) 100%)",
            "theme": "Sunscreen",
            "badge_color": "#fde047"
        }
    elif 'mask' in cat:
        return {
            "icon": "🎭",
            "bg": "linear-gradient(135deg, rgba(45, 212, 191, 0.15) 0%, rgba(13, 148, 136, 0.05) 100%)",
            "theme": "Mask",
            "badge_color": "#2dd4bf"
        }
    else:
        return {
            "icon": "✨",
            "bg": "linear-gradient(135deg, rgba(229, 179, 163, 0.15) 0%, rgba(212, 163, 115, 0.05) 100%)",
            "theme": "Skincare",
            "badge_color": "#e5b3a3"
        }

# Initialise Session State variables
if 'favorites' not in st.session_state:
    st.session_state.favorites = set()
if 'selected_ingredient' not in st.session_state:
    st.session_state.selected_ingredient = ""
if 'active_tab_index' not in st.session_state:
    st.session_state.active_tab_index = 0
if 'routine_generated' not in st.session_state:
    st.session_state.routine_generated = False
if 'skin_profile' not in st.session_state:
    st.session_state.skin_profile = None

# Caching dataset loading
@st.cache_data
def load_skincare_data():
    df = pd.read_csv("export_skincare.csv", encoding='utf-8', index_col=None)
    df["notable_effects"] = df["notable_effects"].fillna("unknown")
    df["benefits"] = df["benefits"].fillna("")
    df["brand"] = df["brand"].fillna("BeautyIQ Essentials")
    df["price"] = df["price"].fillna("$25.00")
    df["product_category"] = df["product_category"].fillna("other")
    return df

# Caching TF-IDF and similarity matrix
@st.cache_resource
def get_ml_vectors(df):
    vectorizer = TfidfVectorizer(stop_words='english')
    effect_vectors = vectorizer.fit_transform(df['notable_effects'])
    cosine_sim = cosine_similarity(effect_vectors)
    cosine_sim_df = pd.DataFrame(cosine_sim, index=df['product_name'], columns=df['product_name'])
    return vectorizer, effect_vectors, cosine_sim_df

# Load the resources
skincare = load_skincare_data()
vectorizer, effect_vectors, cosine_sim_df = get_ml_vectors(skincare)

# Define callback function to shift tabs
def set_active_tab(tab_name):
    tabs_mapping = {"Home": 0, "Recommendations": 1, "Skin Care Essentials": 2, "My Vanity": 3}
    st.session_state.active_tab_index = tabs_mapping.get(tab_name, 0)
    st.session_state.main_navigation = tab_name

# Layout navigation tabs. Native Streamlit controls avoid custom component
# frontend timeouts from streamlit-option-menu.
nav_options = ["Home", "Recommendations", "Skin Care Essentials", "My Vanity"]
selected_tab = st.radio(
    "Navigation",
    nav_options,
    index=st.session_state.active_tab_index,
    horizontal=True,
    label_visibility="collapsed",
    key="main_navigation",
)
st.session_state.active_tab_index = nav_options.index(selected_tab)

# Render HTML product cards
def display_product_card(product_row, match_score=None, container=None):
    raw_name = product_row['product_name']
    raw_brand = product_row['brand']
    raw_price = product_row['price']
    raw_category = product_row['product_category']
    raw_url = product_row['product_href']
    raw_benefits = product_row['benefits']
    raw_effects = product_row['notable_effects']
    
    name = escape(str(raw_name))
    brand = escape(str(raw_brand))
    price = escape(str(raw_price))
    category = escape(str(raw_category))
    url = escape(str(raw_url), quote=True)
    benefits = escape(str(raw_benefits))
    effects = str(raw_effects)
    
    style = get_category_style(raw_category)
    
    # Process effects tags (show first 3)
    effects_list = [escape(e.strip().title()) for e in effects.split(',') if e.strip()][:3]
    effects_html = "".join([f'<span class="effect-tag">{effect}</span>' for effect in effects_list])
    
    match_html = ""
    if match_score is not None:
        match_html = f'<div class="match-badge">✨ {int(match_score)}% Match</div>'
        
    favorite_id = str(product_row.name)
    is_favorite = favorite_id in st.session_state.favorites or raw_name in st.session_state.favorites
    fav_icon = "❤️ Remove" if is_favorite else "🖤 Save to Vanity"
    fav_key = f"fav_btn_{favorite_id}"
    
    card_html = f"""
    <div class="product-card">
        <div>
            <div class="card-header-gradient" style="background: {style['bg']}">
                <div class="category-icon-circle" style="color: {style['badge_color']}; border-color: {style['badge_color']};">{style['icon']}</div>
            </div>
            <div style="padding: 16px;">
                <div class="brand-badge">{brand}</div>
                <div class="product-title" title="{name}">{name}</div>
                <div style="margin-bottom: 12px; display: flex; align-items: center;">
                    {match_html}
                    <span class="category-badge" style="border: 1px solid {style['badge_color']}; color: {style['badge_color']}; background: {style['bg']};">{style['theme']}</span>
                </div>
                <div style="margin-bottom: 8px;">
                    {effects_html}
                </div>
                <p class="product-description">{benefits}</p>
            </div>
        </div>
        <div style="padding: 0 16px 16px 16px;">
            <div class="price-tag">{price}</div>
            <a href="{url}" target="_blank" class="cta-button">Shop on Ulta</a>
        </div>
    </div>
    """
    
    if container is not None:
        with container:
            st.html(card_html)
            # Render native interactive Streamlit button aligned at the card bottom
            if st.button(fav_icon, key=fav_key, use_container_width=True):
                if is_favorite:
                    st.session_state.favorites.discard(favorite_id)
                    st.session_state.favorites.discard(raw_name)
                else:
                    st.session_state.favorites.add(favorite_id)
                st.rerun()
    else:
        st.html(card_html)
        if st.button(fav_icon, key=fav_key, use_container_width=True):
            if is_favorite:
                st.session_state.favorites.discard(favorite_id)
                st.session_state.favorites.discard(raw_name)
            else:
                st.session_state.favorites.add(favorite_id)
            st.rerun()


# ==================== HOME TAB ====================
if selected_tab == "Home":
    st.session_state.active_tab_index = 0
    
    st.markdown("""
        <div class="hero-banner">
            <h1>BeautyIQ</h1>
            <div class="hero-subtitle">Discover premium, tailored skincare routines powered by content-based AI analysis of product active ingredients.</div>
        </div>
    """, unsafe_allow_html=True)
    
    # Dataset statistics
    n_products = len(skincare)
    n_brands = skincare['brand'].nunique()
    n_categories = skincare['product_category'].nunique()
    
    st.markdown(f"""
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-val">{n_products}</div>
                <div class="stat-lbl">Curated Skincare Products</div>
            </div>
            <div class="stat-card">
                <div class="stat-val">{n_brands}</div>
                <div class="stat-lbl">Premium Beauty Brands</div>
            </div>
            <div class="stat-card">
                <div class="stat-val">{n_categories}</div>
                <div class="stat-lbl">Routine Categories</div>
            </div>
            <div class="stat-card">
                <div class="stat-val">Content-Based</div>
                <div class="stat-lbl">AI Filtering Engine</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Styled Video
    st.markdown('<div class="video-container">', unsafe_allow_html=True)
    st.video("skincare.mp4", start_time=1)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Get Started CTA
    col1, col2, col3 = st.columns([1,2,1])
    with col2:
        st.markdown("<p style='text-align: center; color: #a5a9bc;'>Ready to analyze your skin type and receive your custom routine passport?</p>", unsafe_allow_html=True)
        if st.button("Unlock Personalized recommendations", use_container_width=True):
            set_active_tab("Recommendations")
            st.rerun()


# ==================== RECOMMENDATIONS TAB ====================
elif selected_tab == "Recommendations":
    st.session_state.active_tab_index = 1
    
    st.markdown('<h2 style="margin-bottom: 25px;">Personalized Recommendation Engine</h2>', unsafe_allow_html=True)
    
    # Handle incoming Glossary search callback
    if st.session_state.selected_ingredient:
        st.info(f"🔍 Filtering products by active ingredient: **{st.session_state.selected_ingredient}**")
        if st.button("Clear Ingredient Filter"):
            st.session_state.selected_ingredient = ""
            st.rerun()
            
    rec_type = st.radio("Choose Recommendation Method:", ["AI Skin Profile Analyzer & Routine Builder", "Search & Filter Single Products"], horizontal=True)
    
    # ------------------ METHOD A: SKIN WIZARD & ROUTINE BUILDER ------------------
    if rec_type == "AI Skin Profile Analyzer & Routine Builder":
        st.write("---")
        st.write("### 🧬 Step 1: Tell Us About Your Skin")
        
        col1, col2 = st.columns(2)
        with col1:
            skin_type = st.selectbox(
                'Select Your Skin Type:', 
                options=['Normal Skin', 'Dry Skin', 'Oily Skin', 'Combination Skin', 'Sensitive Skin']
            )
            age_group = st.selectbox(
                'Select Your Age Group:', 
                options=['Under 20', '20-30', '31-45', '46+']
            )
            
        with col2:
            prob = st.multiselect(
                'Select Your Skin Concerns (Problems):', 
                options=[
                    "Dull Skin", "Acne", "Scars", "Pigmentation", "Wrinkles", "Scaling", "Back Acne", 
                    "Lines", "Pores", "Eczema", "Acne Scars", "Large Pores", "Dark Spots",
                    "Fine Lines And Wrinkles", "Blackheads", "Uneven Skin Tone", "Redness", "Sagging Skin", 
                    "White Heads", "Black Heads"
                ],
                default=["Acne", "Dull Skin"] if "Acne" in skincare['notable_effects'].str.title() else []
            )
            
            desired_effects = st.multiselect(
                'Desired Therapeutic Effects:', 
                options=[
                    "Brightening", "Anti-Aging", "Pore Care", "Hydrating", "Soothing", 
                    "Oil Control", "Exfoliating", "Skin Barrier Restoration", "Redness Reduction"
                ],
                default=["Hydrating"]
            )
            
        if st.button("Analyze & Build My Routine", use_container_width=True):
            # Calculate metrics for the Skin Passport
            hydration_need = "Medium"
            if skin_type == "Dry Skin":
                hydration_need = "High"
            elif skin_type == "Oily Skin":
                hydration_need = "Lightweight Gel Hydration"
                
            exfoliation_frequency = "1-2x per week"
            if skin_type in ["Dry Skin", "Sensitive Skin"]:
                exfoliation_frequency = "1x per week (gentle)"
            elif skin_type == "Oily Skin":
                exfoliation_frequency = "2-3x per week"
                
            warnings = []
            if skin_type == "Sensitive Skin":
                warnings.append("Avoid high concentration Retinols or heavy physical scrubs.")
            if "Acne" in prob:
                warnings.append("Look for Non-Comedogenic labels.")
            if not warnings:
                warnings.append("No critical sensitivity warnings.")
                
            st.session_state.skin_profile = {
                "type": skin_type,
                "age": age_group,
                "hydration": hydration_need,
                "exfoliate": exfoliation_frequency,
                "warnings": warnings,
                "concerns": prob,
                "effects": desired_effects
            }
            st.session_state.routine_generated = True
            
        if st.session_state.routine_generated and st.session_state.skin_profile:
            profile = st.session_state.skin_profile
            
            # Render Skin Passport
            st.markdown(f"""
                <div class="skin-passport">
                    <h3 style="margin-top:0; color:#e5b3a3;">📋 Your Personal Skin Passport</h3>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin-top: 15px;">
                        <div>
                            <span style="color:#a5a9bc; font-size:0.85rem;">Skin Type Profile</span><br/>
                            <strong style="font-size:1.1rem; color:#ffffff;">{profile['type']}</strong>
                        </div>
                        <div>
                            <span style="color:#a5a9bc; font-size:0.85rem;">Exfoliation Guidelines</span><br/>
                            <strong style="font-size:1.1rem; color:#ffffff;">{profile['exfoliate']}</strong>
                        </div>
                        <div>
                            <span style="color:#a5a9bc; font-size:0.85rem;">Hydration Level</span><br/>
                            <strong style="font-size:1.1rem; color:#ffffff;">{profile['hydration']}</strong>
                        </div>
                        <div>
                            <span style="color:#a5a9bc; font-size:0.85rem;">Special Warnings</span><br/>
                            <strong style="font-size:0.95rem; color:#f87171;">{', '.join(profile['warnings'])}</strong>
                        </div>
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
            st.write("### 🛍️ Your Personalized 5-Step AI Skincare Routine")
            
            # Algorithm to pick the single best product for each step of the routine
            steps = [
                ("Step 1: Cleanser", "cleanser", "wash|cleans|soap"),
                ("Step 2: Toner", "toner", "toner|mist"),
                ("Step 3: Serum", "serum", "serum|treatment|essence|ampoule"),
                ("Step 4: Moisturizer", "moisturizer", "moisturizer|cream|lotion"),
                ("Step 5: Sunscreen", "sunscreen", "sunscreen|uv|sun")
            ]
            
            for step_lbl, cat_name, type_regex in steps:
                # 1. Filter candidates for this step
                if cat_name == "moisturizer":
                    cand = skincare[skincare['product_category'].str.lower().isin(['moisturizer', 'cream', 'lotion'])]
                    cand = cand[~cand['product_type'].str.contains('eye|neck|body|hand|lip|foot|bath', case=False, na=False)]
                else:
                    cand = skincare[
                        (skincare['product_category'].str.lower() == cat_name) |
                        (skincare['product_type'].str.contains(type_regex, case=False, na=False))
                    ]
                
                if cand.empty:
                    cand = skincare.copy()
                
                # Filter by skin type
                skin_col = profile['type'].lower()
                if skin_col in cand.columns:
                    compatible_cand = cand[cand[skin_col] == 1]
                    if not compatible_cand.empty:
                        cand = compatible_cand
                
                # Compute scores
                scores = []
                input_effects_query = " ".join(profile['concerns'] + profile['effects'])
                
                # TF-IDF Cosine Similarity for general matching
                if input_effects_query.strip():
                    input_vec = vectorizer.transform([input_effects_query])
                    # Fit transform of this step's subset
                    subset_effect_vectors = vectorizer.transform(cand['notable_effects'])
                    sim_scores = cosine_similarity(input_vec, subset_effect_vectors).flatten()
                else:
                    sim_scores = [0.0] * len(cand)
                
                idx = 0
                for db_idx, row in cand.iterrows():
                    score = sim_scores[idx] * 40.0 # Weight for cosine similarity
                    
                    effects_text = str(row['notable_effects']).lower()
                    desc_text = str(row['description']).lower()
                    
                    # Add query matching score
                    for concern in profile['concerns']:
                        if concern.lower() in effects_text: score += 15.0
                        if concern.lower() in desc_text: score += 5.0
                    for effect in profile['effects']:
                        if effect.lower() in effects_text: score += 20.0
                        if effect.lower() in desc_text: score += 5.0
                        
                    scores.append((db_idx, score))
                    idx += 1
                
                scores.sort(key=lambda x: x[1], reverse=True)
                best_product_idx = scores[0][0]
                best_product = cand.loc[best_product_idx]
                
                # Render step block
                col_step, col_card = st.columns([1, 4])
                with col_step:
                    st.markdown(f"""
                        <div style="height:100px; display:flex; align-items:center; justify-content:center;">
                            <div class="routine-step-indicator">{step_lbl.split(':')[0].replace('Step ', '')}</div>
                        </div>
                        <div style="text-align:center; font-weight:700; color:#e5b3a3;">{step_lbl.split(':')[1]}</div>
                    """, unsafe_allow_html=True)
                
                with col_card:
                    # Render the product card
                    # Calculate mock match percentage based on score normalized
                    match_pct = min(98.0, 60.0 + (scores[0][1] / 1.5))
                    display_product_card(best_product, match_score=match_pct)
                    st.write("")
                    
    # ------------------ METHOD B: SEARCH & FILTER GRID ------------------
    else:
        st.write("---")
        st.write("### 🔍 Filter and Explore Skincare Products")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            category = col1.selectbox('Select Product Category:', options=["All Categories"] + sorted([c.title() for c in skincare['product_category'].unique()]))
        with col2:
            skin_type = col2.selectbox('Select Skin Type Compatibility:', options=['All Skin Types', 'Normal Skin', 'Dry Skin', 'Oily Skin', 'Combination Skin', 'Sensitive Skin'])
        with col3:
            search_query = col3.text_input("Search Brand or Product Name:", value=st.session_state.selected_ingredient)
            
        # Select Desired Effects with intersection check (fixing exact match bug)
        unique_effects = set()
        skincare['notable_effects'].dropna().str.split(',').apply(
            lambda items: unique_effects.update([re.sub(r'[^a-zA-Z0-9\s]', '', item).strip() for item in items])
        )
        opsi_ne = sorted(list(unique_effects))
        selected_options = st.multiselect('Select Target Effects (Optional):', opsi_ne)
        
        # Filter logic
        filtered_df = skincare.copy()
        
        if category != "All Categories":
            filtered_df = filtered_df[filtered_df['product_category'].str.title() == category]
            
        if skin_type != "All Skin Types":
            skin_col = skin_type.lower()
            if skin_col in filtered_df.columns:
                filtered_df = filtered_df[filtered_df[skin_col] == 1]
            else:
                filtered_df = filtered_df[filtered_df['skintype'].str.contains(skin_type, case=False, na=False)]
                
        if search_query:
            filtered_df = filtered_df[
                (filtered_df['product_name'].str.contains(search_query, case=False, na=False)) |
                (filtered_df['brand'].str.contains(search_query, case=False, na=False)) |
                (filtered_df['description'].str.contains(search_query, case=False, na=False))
            ]
            
        # Substring intersection check for desired effects (Fixes isin bug)
        if selected_options:
            def matches_selected_effects(row_effects):
                if pd.isna(row_effects):
                    return False
                row_eff_clean = re.sub(r'[^a-zA-Z0-9\s,]', '', str(row_effects)).lower()
                return any(opt.lower() in row_eff_clean for opt in selected_options)
            filtered_df = filtered_df[filtered_df["notable_effects"].apply(matches_selected_effects)]
            
        st.write("---")
        st.write(f"Showing **{len(filtered_df)}** matching products:")
        
        # Display in a beautiful grid of cards
        if filtered_df.empty:
            st.warning("No products found matching your active filters. Try broadening your criteria!")
        else:
            # Create a 3-column layout grid
            cols = st.columns(3)
            idx = 0
            for _, row in filtered_df.head(60).iterrows():
                # Alternate columns
                col_container = cols[idx % 3]
                display_product_card(row, container=col_container)
                idx += 1


# ==================== SKIN CARE ESSENTIALS TAB ====================
elif selected_tab == "Skin Care Essentials":
    st.session_state.active_tab_index = 2
    
    st.markdown('<h2 style="margin-bottom: 25px;">Skincare Essentials & Ingredient Glossary</h2>', unsafe_allow_html=True)
    
    # ------------------ INGREDIENT GLOSSARY (FUNCTIONAL ADD) ------------------
    st.write("### 🧪 Interactive Ingredient Library")
    st.write("Click an active ingredient below to learn about its properties and immediately find matching products:")
    
    # Grid of ingredients
    glossary = [
        {
            "name": "Niacinamide",
            "type": "Vitamin B3",
            "desc": "Improves skin texture, strengthens the barrier, controls sebum, and fades hyperpigmentation.",
            "skin_types": "Oily, Combination, Normal, Sensitive",
            "search_term": "Niacinamide"
        },
        {
            "name": "Retinol",
            "type": "Vitamin A",
            "desc": "Stimulates collagen production and cell turnover. Reduces fine lines, wrinkles, and acne.",
            "skin_types": "Normal, Dry, Combination (Introduce slowly)",
            "search_term": "Retinol"
        },
        {
            "name": "Salicylic Acid",
            "type": "BHA (Beta Hydroxy Acid)",
            "desc": "Penetrates deep into pores to dissolve sebum and dead skin. Exceptional for fighting acne/blackheads.",
            "skin_types": "Oily, Combination, Acne-Prone",
            "search_term": "Salicylic"
        },
        {
            "name": "Hyaluronic Acid",
            "type": "Humectant",
            "desc": "Draws moisture deep into the skin, holding up to 1000x its weight in water. Plumps and hydrates.",
            "skin_types": "All Skin Types (Dry skin essential)",
            "search_term": "Hyaluronic"
        },
        {
            "name": "Vitamin C",
            "type": "Antioxidant",
            "desc": "Brightens dull skin, neutralizes environmental free radicals, and inhibits melanin production to fade spots.",
            "skin_types": "All Skin Types",
            "search_term": "Vitamin C"
        },
        {
            "name": "Centella Asiatica",
            "type": "Botanical (Cica)",
            "desc": "Soothes inflammation, speeds up skin healing, and calms redness. Excellent for damaged skin barriers.",
            "skin_types": "Sensitive, Dry, Acne-Prone",
            "search_term": "Cica"
        }
    ]
    
    col_g1, col_g2, col_g3 = st.columns(3)
    col_gs = [col_g1, col_g2, col_g3]
    
    for i, ing in enumerate(glossary):
        with col_gs[i % 3]:
            st.markdown(f"""
                <div class="glossary-card">
                    <div class="glossary-title">🧪 {ing['name']}</div>
                    <div class="glossary-tag">{ing['type']}</div>
                    <p style="font-size: 0.8rem; color: #a5a9bc; min-height: 80px;">{ing['desc']}</p>
                    <p style="font-size: 0.75rem; color: #d4a373;"><strong>Best for:</strong> {ing['skin_types']}</p>
                </div>
            """, unsafe_allow_html=True)
            if st.button(f"Find products with {ing['name']}", key=f"glossary_btn_{ing['name']}", use_container_width=True):
                st.session_state.selected_ingredient = ing['search_term']
                set_active_tab("Recommendations")
                st.rerun()
                
    st.write("---")
    
    # Tips & Tricks Expanders
    st.write("### 📖 Step-by-Step Skincare Guide")
    
    col_tips1, col_tips2 = st.columns([1, 1])
    with col_tips1:
        st.image("imagepic.jpg", use_container_width=True, caption="Skin Care Essentials")
        
    with col_tips2:
        with st.expander("1. Facial Wash / Cleansing"):
            st.write("""
            - Wash no more than twice daily: once in the morning and once before bed.
            - Choose a pH-balanced face wash recommended for your skin type to protect your barrier.
            - Avoid harsh scrubbing; use your fingertips in gentle circular motions.
            """)
        with st.expander("2. Toner / Balancing"):
            st.write("""
            - Apply immediately after cleansing on slightly damp skin for better absorption.
            - Hydrating toners restore natural moisture; exfoliating toners help clear pores.
            """)
        with st.expander("3. Serum / Target Treatments"):
            st.write("""
            - Tailor your serum to specific goals (e.g., Retinol for lines, Vitamin C for brightening).
            - Pat gently into the skin and allow it to dry for 60 seconds before moisturizing.
            """)
        with st.expander("4. Moisturizer / Hydration"):
            st.write("""
            - Locks in hydration and prevents Trans-Epidermal Water Loss (TEWL).
            - Match texture to skin: lightweight gels for oily skin, rich creams for dry skin.
            """)
        with st.expander("5. Sunscreen / Daily Protection"):
            st.write("""
            - The most critical skincare step. Protects against UVA (aging), UVB (burning), and blue light.
            - Reapply every 2-3 hours if outdoors.
            """)
        with st.expander("6. Golden Rules for Skin Health"):
            st.write("""
            - **Avoid Frequent Changes**: Constantly switching products stresses the skin barrier. Stick with a routine for 4-6 weeks.
            - **Consistency**: Long-term results rely on consistent, twice-daily habits.
            - **Consultation**: For severe acne or skin issues, always consult a certified dermatologist.
            """)


# ==================== MY VANITY TAB ====================
elif selected_tab == "My Vanity":
    st.session_state.active_tab_index = 3
    
    st.markdown('<h2 style="margin-bottom: 25px;">My Vanity Shelf</h2>', unsafe_allow_html=True)
    st.write("Manage your favorited products and download your personalized skincare routine list:")
    
    if not st.session_state.favorites:
        st.markdown("""
            <div style="background: rgba(255,255,255,0.01); border: 1px dashed rgba(255,255,255,0.1); border-radius: 16px; padding: 60px; text-align: center;">
                <h3 style="color: #a5a9bc;">🤍 Your Vanity is Empty</h3>
                <p style="color: #6c6d7d; max-width: 400px; margin: 10px auto;">Browse the recommendations or search products, then save them here to design your custom shelf.</p>
            </div>
        """, unsafe_allow_html=True)
        if st.button("Explore Products Now", use_container_width=True):
            set_active_tab("Recommendations")
            st.rerun()
    else:
        # Load favorited rows
        favorite_ids = {str(item) for item in st.session_state.favorites}
        fav_products = skincare[
            skincare.index.astype(str).isin(favorite_ids) |
            skincare['product_name'].isin(st.session_state.favorites)
        ]
        
        # Action buttons
        col_act1, col_act2 = st.columns(2)
        with col_act1:
            if st.button("Clear Vanity Shelf", use_container_width=True):
                st.session_state.favorites.clear()
                st.rerun()
                
        with col_act2:
            # Format text for copying/exporting routine
            routine_text = "🌸 MY PERSONAL BEAUTYIQ SKINCARE ROUTINE 🌸\n\n"
            for _, row in fav_products.iterrows():
                routine_text += f"- [{row['product_category'].upper()}] {row['brand']} - {row['product_name']} ({row['price']})\n"
                routine_text += f"  Benefits: {row['benefits']}\n  Shop: {row['product_href']}\n\n"
            
            st.download_button(
                label="📥 Download Routine Text",
                data=routine_text,
                file_name="beautyiq_skincare_routine.txt",
                mime="text/plain",
                use_container_width=True
            )
            
        st.write("---")
        st.write(f"You have **{len(fav_products)}** saved products:")
        
        # Render favorites in grid
        cols = st.columns(3)
        idx = 0
        for _, row in fav_products.iterrows():
            col_container = cols[idx % 3]
            display_product_card(row, container=col_container)
            idx += 1
