from typing import List, TypedDict, Optional
from langgraph.graph import StateGraph, END
import time
import random
import re

# Try to import ddgs
try:
    from ddgs import DDGS
except ImportError:
    try:
        from duckduckgo_search import DDGS
    except ImportError:
        DDGS = None

class SearchState(TypedDict):
    vibe: str
    location: str
    fabric: str
    gender: Optional[str]
    budget: Optional[str]
    occasion: Optional[str]
    search_results: Optional[List[dict]]

# CURATED PAKISTANI STORES DATABASE - 40+ Verified E-commerce sites
PAKISTANI_STORES = {
    "premium": [
        {"name": "Khaadi", "url": "https://khaadi.com", "desc": "Premium Pakistani fashion"},
        {"name": "Sapphire", "url": "https://sapphire.com.pk", "desc": "Trendy premium wear"},
        {"name": "Gul Ahmed", "url": "https://gulahmed.com", "desc": "Quality fabrics & pret"},
        {"name": "Alkaram Studio", "url": "https://alkaramstudio.com", "desc": "Designer collections"},
        {"name": "BeechTree", "url": "https://beechtreepk.com", "desc": "Elegant pret"},
        {"name": "Khaadi Men", "url": "https://khaadi.com/pk_en/men", "desc": "Men's premium fashion"},
        {"name": "Sana Safinaz", "url": "https://sanasafinaz.com", "desc": "Luxury designer wear"},
        {"name": "Maria B.", "url": "https://mariab.pk", "desc": "Designer formal wear"},
        {"name": "Zaha", "url": "https://zaha.com.pk", "desc": "Edgy contemporary fashion"},
        {"name": "Cross Stitch", "url": "https://crossstitch.pk", "desc": "Fine unstitched & pret"},
        {"name": "Élan", "url": "https://elan.pk", "desc": "High-end luxury fashion"},
        {"name": "Faraz Manan", "url": "https://farazmanan.com", "desc": "World-class bridal & couture"},
    ],
    "mid_range": [
        {"name": "Outfitters", "url": "https://outfitters.com.pk", "desc": "Youth casual fashion"},
        {"name": "Limelight", "url": "https://limelight.pk", "desc": "Affordable trendy wear"},
        {"name": "Bonanza Satrangi", "url": "https://bonanzasatrangi.com", "desc": "Diverse fashion"},
        {"name": "Ideas", "url": "https://ideas.com.pk", "desc": "Mid-range fashion"},
        {"name": "Breakout", "url": "https://breakout.com.pk", "desc": "Western streetwear"},
        {"name": "J.", "url": "https://j.com.pk", "desc": "Traditional & formal"},
        {"name": "Edenrobe", "url": "https://edenrobe.com", "desc": "Family fashion"},
        {"name": "Ethnic", "url": "https://ethnic.pk", "desc": "Modern ethnic wear"},
        {"name": "Generation", "url": "https://generation.com.pk", "desc": "Artistic ethnic fashion"},
        {"name": "Cambridge", "url": "https://cambridge.com.pk", "desc": "Men's formal & casual"},
        {"name": "ChenOne", "url": "https://chenone.com", "desc": "Lifestyle & fashion"},
    ],
    "budget": [
        {"name": "Imtiaz", "url": "https://imtiaz.com.pk", "desc": "Budget fashion"},
        {"name": "Naheed", "url": "https://naheed.pk", "desc": "Diverse budget options"},
        {"name": "Al-Karam Fabrics", "url": "https://alkaramfabrics.com", "desc": "Affordable unstitched"},
        {"name": "Stylo", "url": "https://stylo.pk", "desc": "Shoes & affordable pret"},
        {"name": "Borjan", "url": "https://borjan.com.pk", "desc": "Footwear & accessories"},
    ],
    "men": [
        {"name": "Bonanza Satrangi", "url": "https://bonanzasatrangi.com", "desc": "Leading men's brand"},
        {"name": "J.", "url": "https://j.com.pk", "desc": "Men's kurtas & formal"},
        {"name": "Breakout", "url": "https://breakout.com.pk", "desc": "Youth men's casual"},
        {"name": "Outfitters Men", "url": "https://outfitters.com.pk", "desc": "Men's streetwear"},
        {"name": "Uniworth", "url": "https://uniworthshop.com", "desc": "Men's formal attire"},
        {"name": "Monark", "url": "https://monark.com.pk", "desc": "Modern men's fashion"},
        {"name": "Charcoal", "url": "https://charcoal.com.pk", "desc": "Premium men's clothing"},
        {"name": "Diners", "url": "https://diners.com.pk", "desc": "Classic men's wear"},
    ],
    "women": [
        {"name": "Khaadi", "url": "https://khaadi.com", "desc": "Women's premium pret"},
        {"name": "Limelight", "url": "https://limelight.pk", "desc": "Affordable fashion"},
        {"name": "Sapphire", "url": "https://sapphire.com.pk", "desc": "Designer wear"},
        {"name": "Ethnic", "url": "https://ethnic.pk", "desc": "Modern ethnic wear"},
        {"name": "Image", "url": "https://image.com.pk", "desc": "Chikankari specialists"},
        {"name": "Zelbury", "url": "https://zelbury.com", "desc": "Women's lifestyle fashion"},
        {"name": "BeechTree", "url": "https://beechtreepk.com", "desc": "Women's pret"},
    ]
}

# BLOCKED DOMAINS - Aggressive filtering
BLOCKED_DOMAINS = [
    'blog', 'news', 'magazine', 'tribune', 'dawn', 'geo', 'thenews', 'express',
    'pinterest', 'instagram', 'facebook', 'tiktok', 'youtube',
    'medium', 'reddit', 'quora', 'buzzfeed', 'cosmopolitan', 'voguesouthasia',
    'somethingfunky', 'missmalini', 'style', 'lifestyle', 'fashionbeauty',
    'propakistani', 'mangobaaz', 'brandsynario', 'hipinpakistan'
]

def is_actual_store(url: str) -> bool:
    """Check if URL is an actual store (not blog/SEO)"""
    url_lower = url.lower()
    
    # Block known bad domains
    for blocked in BLOCKED_DOMAINS:
        if blocked in url_lower:
            return False
    
    # Check if it looks like a blog/article
    blog_indicators = ['/blog/', '/article/', '/news/', '/top-10-', '/best-of-']
    for indicator in blog_indicators:
        if indicator in url_lower:
            return False
            
    # Prefer actual store paths
    store_indicators = ['/shop', '/product', '/collection', '/categories', '/item', 'cart', 'checkout']
    
    # Prefer .pk domains for local brands
    if '.pk' in url_lower:
        return True
    
    # Check known brand domains
    brands = ['khaadi', 'sapphire', 'gulahmed', 'outfitters', 'limelight', 
              'beechtree', 'alkaram', 'bonanza', 'chenone', 'j.', 'breakout',
              'ethnic', 'mariab', 'elan', 'uniworth', 'diners', 'cambridge']
    for brand in brands:
        if brand in url_lower:
            return True
    
    # E-commerce indicators
    for word in store_indicators:
        if word in url_lower:
            return True
    
    return False

def get_stores(gender: Optional[str], budget: Optional[str]) -> List[dict]:
    """Get appropriate stores based on gender and budget"""
    stores = []
    
    # Add budget-tier stores
    budget_val = 5000
    if budget:
        nums = re.findall(r'\d+', budget)
        if nums: budget_val = int(nums[0])
        
    if budget_val < 3000:
        stores.extend(PAKISTANI_STORES.get("budget", []))
    elif budget_val < 8000:
        stores.extend(PAKISTANI_STORES.get("mid_range", []))
    else:
        stores.extend(PAKISTANI_STORES.get("premium", []))
    
    # Add gender-specific stores
    if gender == 'male':
        stores.extend(PAKISTANI_STORES.get("men", []))
    elif gender == 'female':
        stores.extend(PAKISTANI_STORES.get("women", []))
    
    # Always mix in a few premium/mid-range defaults if the list is short
    if len(stores) < 5:
        stores.extend(PAKISTANI_STORES.get("mid_range", [])[:3])
    
    # Remove duplicates
    seen = set()
    unique = []
    for s in stores:
        if s['url'] not in seen:
            seen.add(s['url'])
            unique.append(s)
    
    return unique[:15]

def fashion_search_node(state: SearchState):
    vibe = state.get('vibe', 'minimal')
    location = state.get('location', 'Pakistan')
    fabric = state.get('fabric', 'Cotton')
    gender = state.get('gender')
    budget = state.get('budget')
    occasion = state.get('occasion', 'casual')

    # Search query
    query = f"site:.pk {vibe} {fabric} {occasion} outfit Pakistani brand"
    image_query = f"Pakistani fashion {gender if gender else ''} {vibe} {occasion} {fabric} product photography"

    print(f"DEBUG: Text search: {query}")

    # Get curated stores
    curated_stores = get_stores(gender, budget)

    # Fallback results from curated stores - much richer now
    fallback = []
    for store in curated_stores[:10]:
        fallback.append({
            "title": f"{vibe.capitalize()} {fabric} Piece - {store['name']}",
            "content": f"{store['desc']}. Official Pakistani store collection for {occasion}.",
            "link": store['url'],
            "image": None,
            "source": store['url'].split('//')[-1].split('/')[0],
            "is_store": True
        })

    if DDGS is None:
        print("WARNING: ddgs not installed, using curated stores")
        return {"search_results": fallback}

    try:
        time.sleep(random.uniform(1, 2))

        with DDGS() as ddgs:
            # Use a more specific query to avoid blog spam
            results = list(ddgs.text(query, max_results=25))
        
        # Filter for actual stores only
        filtered = []
        for r in results:
            url = r.get('href', '')
            if is_actual_store(url):
                # Clean up title: remove common SEO suffixes
                title = r.get('title', 'Fashion Store')
                for suffix in [' | ', ' - ', ' – ']:
                    if suffix in title:
                        title = title.split(suffix)[0]
                
                r['title'] = title
                filtered.append(r)
        
        # Limit results
        filtered = filtered[:10]

        # Image search - more targeted
        images = []
        try:
            time.sleep(random.uniform(1, 1.5))
            with DDGS() as ddgs:
                img_results = list(ddgs.images(image_query, max_results=12))
                images = [r.get('thumbnail', '') for r in img_results if '.jpg' in r.get('thumbnail', '').lower() or '.png' in r.get('thumbnail', '').lower()]
        except:
            pass

        # Format results
        formatted = []
        for i, r in enumerate(filtered):
            formatted.append({
                "title": r.get('title', 'Curated Piece'),
                "content": r.get('body', '')[:120] + "...",
                "link": r.get('href', '#'),
                "image": images[i] if i < len(images) else (images[0] if images else None),
                "source": r.get('href', '').split('//')[-1].split('/')[0],
                "is_store": True
            })

        # Fill with curated if search is thin
        if len(formatted) < 5:
            existing_domains = {r['source'] for r in formatted}
            for store in curated_stores:
                domain = store['url'].split('//')[-1].split('/')[0]
                if domain not in existing_domains and len(formatted) < 10:
                    formatted.append({
                        "title": f"{vibe.capitalize()} {fabric} Collection",
                        "content": f"Official {store['name']} collection. {store['desc']}",
                        "link": store['url'],
                        "image": images[len(formatted) % len(images)] if images else None,
                        "source": domain,
                        "is_store": True
                    })

        return {"search_results": formatted if formatted else fallback}

    except Exception as e:
        print(f"Search Error: {e}")
        return {"search_results": fallback}

workflow = StateGraph(SearchState)
workflow.add_node("fashion_search", fashion_search_node)
workflow.set_entry_point("fashion_search")
workflow.add_edge("fashion_search", END)

app = workflow.compile()
