import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
import networkx as nx

# ---------- TAXONOMY FUNCTIONS ----------
def get_taxonomy(scientific_name):
    """Fetch taxonomy data from GBIF API"""
    url = f"https://api.gbif.org/v1/species/match?name={scientific_name}"
    response = requests.get(url).json()
    return response

def taxonomy_table(data):
    """Format taxonomy ranks into DataFrame"""
    tax_ranks = ["kingdom", "phylum", "class", "order", "family", "genus", "species"]
    taxonomy = {rank.capitalize(): data.get(rank, "Unknown") for rank in tax_ranks}
    return pd.DataFrame(list(taxonomy.items()), columns=["Rank 🌱", "Name ✨"])

def taxonomy_tree(data):
    """Draw taxonomy tree using NetworkX"""
    G = nx.DiGraph()
    ranks = ["kingdom", "phylum", "class", "order", "family", "genus", "species"]
    prev = None
    for rank in ranks:
        node = data.get(rank, None)
        if node:
            G.add_node(node)
            if prev:
                G.add_edge(prev, node)
            prev = node
    
    fig, ax = plt.subplots(figsize=(7, 5))
    pos = nx.spring_layout(G, k=0.6, seed=42)
    nx.draw(
        G, pos, 
        with_labels=True, 
        node_color="#A1E3A1",  # pastel green
        node_size=2500, 
        font_size=10, 
        font_weight="bold", 
        edge_color="#666666",
        linewidths=1,
        ax=ax
    )
    plt.title("🌳 Taxonomy Tree", fontsize=14, fontweight="bold")
    st.pyplot(fig)

def get_species_image(scientific_name):
    """Fetch image from Wikimedia Commons API"""
    search_url = f"https://en.wikipedia.org/w/api.php?action=query&titles={scientific_name}&prop=pageimages&format=json&pithumbsize=500"
    response = requests.get(search_url).json()
    pages = response.get("query", {}).get("pages", {})
    for _, v in pages.items():
        if "thumbnail" in v:
            return v["thumbnail"]["source"]
    return None

# ---------- STREAMLIT APP ----------
st.set_page_config(page_title="Taxonomy Explorer 🌿", page_icon="🌸", layout="centered")

# Header
st.markdown(
    """
    <div style="text-align:center;">
        <h1 style="color:#5C3D99;">🌸 Taxonomy Explorer 🌿</h1>
        <p style="font-size:18px;">Type in a species name and watch the tree of life bloom 🌱✨</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Input
query = st.text_input("🔍 Enter scientific/common name (e.g., Panthera leo, Rosa):")

if query:
    data = get_taxonomy(query)
    
    # Taxonomy Table
    df = taxonomy_table(data)
    st.markdown("### 📊 Taxonomy Table")
    st.dataframe(df, use_container_width=True)

    # Taxonomy Tree
    st.markdown("### 🌳 Taxonomy Tree")
    taxonomy_tree(data)

    # Bonus: Species info card
    if "usageKey" in data:
        st.markdown(
            f"""
            <div style="background-color:#FFF0F5; padding:15px; border-radius:15px;">
                <h3 style="color:#5C3D99;">✨ Species Info ✨</h3>
                <p><b>Scientific Name:</b> {data.get("scientificName", "Unknown")}</p>
                <p><b>Rank:</b> {data.get("rank", "Unknown")}</p>
                <p><b>Status:</b> {data.get("status", "Unknown")}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Deluxe: Species Image
    image_url = get_species_image(data.get("scientificName", query))
    if image_url:
        st.markdown("### 🖼️ Species Image")
        st.image(image_url, caption=f"{data.get('scientificName', query)}", use_container_width=True)
    else:
        st.info("No image found 😢")
