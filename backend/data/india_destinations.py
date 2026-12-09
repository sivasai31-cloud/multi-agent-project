from typing import List, Dict, Any, Optional

INDIA_CATEGORIES = [
    "Beaches",
    "Hill Stations",
    "Adventure",
    "Wildlife",
    "Historical Places",
    "Spiritual Tourism",
    "Romantic Getaways",
    "Family Trips",
    "Nature and Waterfalls",
    "Cultural Experiences",
    "Weekend Trips",
    "Budget Destinations",
]

# Curated photographic URLs by theme (Unsplash)
_IMG = {
    "beach": "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?auto=format&fit=crop&w=900&q=80",
    "hill": "https://images.unsplash.com/photo-1626621341517-bbf3d9990a23?auto=format&fit=crop&w=900&q=80",
    "kerala": "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?auto=format&fit=crop&w=900&q=80",
    "heritage": "https://images.unsplash.com/photo-1524492412937-b28074a5d7da?auto=format&fit=crop&w=900&q=80",
    "rajasthan": "https://images.unsplash.com/photo-1477587458883-47145ed94245?auto=format&fit=crop&w=900&q=80",
    "ladakh": "https://images.unsplash.com/photo-1589793907316-f94025b46850?auto=format&fit=crop&w=900&q=80",
    "spiritual": "https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=900&q=80",
    "wildlife": "https://images.unsplash.com/photo-1549366021-9f761d450615?auto=format&fit=crop&w=900&q=80",
    "waterfall": "https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=900&q=80",
    "northeast": "https://images.unsplash.com/photo-1501785888041-af3ef285b470?auto=format&fit=crop&w=900&q=80",
    "city": "https://images.unsplash.com/photo-1570168007204-dfb528c6958f?auto=format&fit=crop&w=900&q=80",
    "kashmir": "https://images.unsplash.com/photo-1595815771614-ade9d652a65d?auto=format&fit=crop&w=900&q=80",
}

def _d(
    name: str,
    state: str,
    desc: str,
    cats: List[str],
    season: str,
    days: str,
    attractions: List[str],
    daily_inr: int,
    suitable: List[str],
    lat: float,
    lon: float,
    img_key: str,
    cuisine: str,
    lang: str,
    popular: bool = False,
    hidden_gem: bool = False,
    weekend: bool = False,
    permit: Optional[str] = None,
    monsoon: str = "Moderate rainfall Jun–Sep; check local road conditions.",
    cultural: str = "Dress modestly at temples and heritage sites; remove footwear before entering.",
) -> Dict[str, Any]:
    return {
        "name": name,
        "state": state,
        "description": desc,
        "categories": cats,
        "best_season": season,
        "recommended_duration": days,
        "popular_attractions": attractions,
        "estimated_daily_inr": daily_inr,
        "suitable_traveler_types": suitable,
        "latitude": lat,
        "longitude": lon,
        "image": _IMG[img_key],
        "regional_cuisine": cuisine,
        "regional_language": lang,
        "is_popular": popular,
        "is_hidden_gem": hidden_gem,
        "is_weekend_getaway": weekend,
        "permit_required": permit,
        "monsoon_advisory": monsoon,
        "cultural_notes": cultural,
    }


INDIA_DESTINATIONS: List[Dict[str, Any]] = [
    # ANDHRA PRADESH
    _d("Visakhapatnam", "Andhra Pradesh", "Coastal port city framed by Eastern Ghats hills, golden beaches, and naval heritage.", ["Beaches", "Family Trips", "Weekend Trips"], "Oct – Mar", "3–4 days", ["RK Beach", "Kailasagiri", "Submarine Museum", "Yarada Beach"], 3200, ["Families", "Couples", "Solo"], 17.6868, 83.2185, "beach", "Andhra coastal seafood, Bamboo Chicken, Pootharekulu", "Telugu", popular=True, weekend=True),
    _d("Araku Valley", "Andhra Pradesh", "Misty Eastern Ghats coffee plantations, tribal museums, and limestone caves.", ["Hill Stations", "Nature and Waterfalls", "Budget Destinations"], "Oct – Mar", "2–3 days", ["Borra Caves", "Coffee Museum", "Katiki Waterfalls", "Padmapuram Gardens"], 2400, ["Nature Lovers", "Families", "Budget"], 18.3273, 82.8775, "hill", "Bamboo Chicken, Araku Filter Coffee, Andhra Meals", "Telugu", hidden_gem=True, weekend=True),
    _d("Vijayawada", "Andhra Pradesh", "Vibrant Krishna River city anchored by Kanaka Durga Temple and historic caves.", ["Spiritual Tourism", "Historical Places", "Weekend Trips"], "Oct – Feb", "2 days", ["Kanaka Durga Temple", "Undavalli Caves", "Prakasam Barrage", "Bhavani Island"], 2600, ["Pilgrims", "Families"], 16.5062, 80.6480, "spiritual", "Guntur Gongura, Vijayawada Biryani, Pesarattu", "Telugu"),
    _d("Tirupati", "Andhra Pradesh", "Sacred pilgrimage town nestled below the Seshachalam hills.", ["Spiritual Tourism", "Family Trips"], "Sep – Mar", "2–3 days", ["Tirumala Venkateswara Temple", "Sri Kapileswara Swamy Temple", "Talakona Waterfall"], 2800, ["Pilgrims", "Families"], 13.6288, 79.4192, "spiritual", "Tirupati Laddu, Andhra Vegetarian Thali", "Telugu", popular=True),
    _d("Srisailam", "Andhra Pradesh", "Nallamala forest shrine perched above the Krishna River gorge and dam.", ["Spiritual Tourism", "Wildlife", "Nature and Waterfalls"], "Oct – Mar", "2 days", ["Mallikarjuna Jyotirlinga", "Srisailam Dam", "Akkamahadevi Caves"], 2200, ["Pilgrims", "Nature Lovers"], 16.0740, 78.8687, "spiritual", "Traditional Andhra Satvik Meals", "Telugu", weekend=True),
    _d("Gandikota", "Andhra Pradesh", "Dramatic red-sandstone Pennar River gorge often called the Grand Canyon of India.", ["Adventure", "Historical Places", "Hidden Gems" if False else "Weekend Trips"], "Oct – Feb", "2 days", ["Gandikota Fort", "Pennar Gorge Viewpoint", "Belum Caves"], 2000, ["Backpackers", "Photographers", "Road Trippers"], 14.8153, 78.2869, "heritage", "Rayalaseema Ragi Sangati, Spicy Natu Kodi", "Telugu", hidden_gem=True, weekend=True),
    _d("Papikondalu", "Andhra Pradesh", "Lush river-gorge hills along the Godavari accessible by scenic boat cruises.", ["Nature and Waterfalls", "Adventure", "Weekend Trips"], "Oct – Mar", "2 days", ["Godavari Boat Cruise", "Perantapalli Ashram", "Papi Hills"], 2500, ["Nature Lovers", "Groups"], 17.5167, 81.4833, "waterfall", "Godavari Fish Curry, Pulihora", "Telugu", hidden_gem=True),
    _d("Horsley Hills", "Andhra Pradesh", "Quiet eucalyptus-scented hill retreat on the Andhra-Karnataka border.", ["Hill Stations", "Weekend Trips", "Budget Destinations"], "Oct – May", "2 days", ["Horsley Hills Viewpoint", "Gali Bandalu", "Kaundinya Wildlife Sanctuary"], 2300, ["Couples", "Weekend Travelers"], 13.6589, 78.4000, "hill", "South Indian Filter Coffee & Tiffins", "Telugu", hidden_gem=True, weekend=True),

    # TELANGANA
    _d("Hyderabad", "Telangana", "City of Nizami palaces, Charminar bazaars, and modern culinary heritage.", ["Historical Places", "Cultural Experiences", "Family Trips"], "Oct – Feb", "3–4 days", ["Charminar", "Golconda Fort", "Chowmahalla Palace", "Ramoji Film City"], 3600, ["Families", "Foodies", "History Buffs"], 17.3850, 78.4867, "heritage", "Hyderabadi Dum Biryani, Haleem, Irani Chai & Osmania Biscuits", "Telugu / Urdu", popular=True),
    _d("Warangal", "Telangana", "Kakatiya dynasty capital celebrated for intricate stone gateways and lakes.", ["Historical Places", "Cultural Experiences", "Weekend Trips"], "Oct – Mar", "2 days", ["Warangal Fort", "Thousand Pillar Temple", "Bhadrakali Temple"], 2200, ["History Buffs", "Families"], 17.9689, 79.5941, "heritage", "Telangana Sarva Pindi, Pachi Pulusu", "Telugu", weekend=True),
    _d("Ramappa Temple", "Telangana", "UNESCO World Heritage Kakatiya sandstone temple famed for floating bricks.", ["Historical Places", "Spiritual Tourism", "Cultural Experiences"], "Oct – Mar", "1–2 days", ["Ramappa Temple", "Ramappa Lake", "Laknavaram Lake"], 2000, ["History Buffs", "Photographers"], 18.2593, 79.9433, "heritage", "Traditional Telangana Rural Cuisine", "Telugu", hidden_gem=True),
    _d("Ananthagiri Hills", "Telangana", "Forested coffee-scented hills and temple trails just west of Hyderabad.", ["Hill Stations", "Nature and Waterfalls", "Weekend Trips"], "Jul – Feb", "1–2 days", ["Anantha Padmanabha Swamy Temple", "Nagasamudram Lake", "Forest Trails"], 1900, ["Weekend Travelers", "Trekkers"], 17.3114, 77.8648, "hill", "Telangana Tiffins & Local Chai", "Telugu", weekend=True),
    _d("Nagarjuna Sagar", "Telangana", "Monumental masonry dam, island Buddhist museum, and Ethipothala Falls.", ["Nature and Waterfalls", "Historical Places", "Weekend Trips"], "Oct – Feb", "1–2 days", ["Nagarjuna Sagar Dam", "Nagarjunakonda Island", "Ethipothala Waterfalls"], 2100, ["Families", "Road Trippers"], 16.5760, 79.3125, "waterfall", "Andhra & Telangana Meals", "Telugu", weekend=True),

    # KERALA
    _d("Munnar", "Kerala", "Rolling emerald tea estates, misty Western Ghats peaks, and spice gardens.", ["Hill Stations", "Romantic Getaways", "Nature and Waterfalls"], "Sep – May", "3–4 days", ["Eravikulam National Park", "Tea Museum", "Mattupetty Dam", "Top Station"], 3500, ["Couples", "Families", "Nature Lovers"], 10.0889, 77.0595, "kerala", "Kerala Sadya, Appam & Stew, Cardamom Chai", "Malayalam", popular=True),
    _d("Alleppey", "Kerala", "Serene palm-fringed backwaters, paddy fields, and traditional houseboats.", ["Romantic Getaways", "Family Trips", "Cultural Experiences"], "Oct – Feb", "2–3 days", ["Vembanad Lake Backwaters", "Marari Beach", "Alappuzha Lighthouse"], 4200, ["Couples", "Families"], 9.4981, 76.3388, "kerala", "Karimeen Pollichathu, Kerala Sadya, Puttu & Kadala", "Malayalam", popular=True),
    _d("Wayanad", "Kerala", "Misty rainforest ridges, prehistoric Edakkal caves, and wildlife reserves.", ["Hill Stations", "Wildlife", "Adventure"], "Oct – May", "3 days", ["Edakkal Caves", "Chembra Peak", "Banasura Sagar Dam", "Soochipara Falls"], 3200, ["Trekkers", "Families", "Couples"], 11.6854, 76.1320, "waterfall", "Malabar Parotta, Wayanad Bamboo Rice Payasam", "Malayalam", weekend=True),
    _d("Kochi", "Kerala", "Historic spice port blending Chinese fishing nets, colonial lanes, and art cafes.", ["Cultural Experiences", "Historical Places", "Family Trips"], "Oct – Mar", "2–3 days", ["Fort Kochi", "Mattancherry Palace", "Jewish Synagogue", "Marine Drive"], 3400, ["Culture Seekers", "Solo", "Families"], 9.9312, 76.2673, "kerala", "Malabar Seafood, Sadya, Filter Coffee", "Malayalam", popular=True),
    _d("Thekkady", "Kerala", "Periyar Tiger Reserve lake safaris and fragrant cardamom-pepper plantations.", ["Wildlife", "Nature and Waterfalls", "Family Trips"], "Oct – Apr", "2–3 days", ["Periyar Wildlife Sanctuary", "Spice Plantations", "Kathakali Cultural Centre"], 3300, ["Wildlife Enthusiasts", "Families"], 9.6031, 77.1615, "wildlife", "Kerala Sadya, Spice-Infused Curries", "Malayalam"),
    _d("Varkala", "Kerala", "Red laterite cliffs overlooking the Arabian Sea with yoga and surf culture.", ["Beaches", "Romantic Getaways", "Budget Destinations"], "Oct – Mar", "2–3 days", ["Varkala Cliff", "Papanasam Beach", "Kappil Lake"], 2800, ["Backpackers", "Couples", "Solo"], 8.7379, 76.7163, "beach", "Coastal Seafood, Banana Leaf Sadya, Smoothie Bowls", "Malayalam", popular=True, weekend=True),
    _d("Kovalam", "Kerala", "Crescent palm beaches and iconic red-and-white lighthouse shoreline.", ["Beaches", "Romantic Getaways", "Family Trips"], "Nov – Feb", "2–3 days", ["Lighthouse Beach", "Hawah Beach", "Samudra Beach"], 3400, ["Couples", "Families"], 8.3988, 76.9820, "beach", "Kerala Fish Curry, Appam, Sadya", "Malayalam"),

    # KARNATAKA
    _d("Bengaluru", "Karnataka", "Garden city of botanical parks, craft cafes, and nearby heritage hills.", ["Cultural Experiences", "Family Trips", "Weekend Trips"], "Oct – Feb", "2–3 days", ["Lalbagh Botanical Garden", "Cubbon Park", "Bangalore Palace", "VV Puram Food Street"], 3800, ["Families", "Solo", "Business"], 12.9716, 77.5946, "city", "Masala Dosa, Bisi Bele Bath, Filter Coffee", "Kannada", popular=True),
    _d("Coorg", "Karnataka", "Misty coffee estates, Abbey Falls, and Kodava hospitality in the Western Ghats.", ["Hill Stations", "Nature and Waterfalls", "Romantic Getaways"], "Oct – Mar", "3 days", ["Abbey Falls", "Raja's Seat", "Dubare Elephant Camp", "Talacauvery"], 3400, ["Couples", "Families", "Weekend Travelers"], 12.3375, 75.8069, "hill", "Kadambuttu, Pandi Curry / Veg Bamboo Shoot Curry, Coorg Coffee", "Kannada / Kodava", popular=True, weekend=True),
    _d("Chikmagalur", "Karnataka", "Birthplace of Indian coffee beneath Mullayanagiri, Karnataka's highest peak.", ["Hill Stations", "Adventure", "Weekend Trips"], "Sep – Mar", "2–3 days", ["Mullayanagiri Peak", "Baba Budangiri", "Hebbe Falls", "Coffee Estates"], 3000, ["Trekkers", "Couples"], 13.3161, 75.7720, "hill", "Akki Rotti, Malnad Vegetarian Meals, Estate Coffee", "Kannada", weekend=True),
    _d("Hampi", "Karnataka", "UNESCO boulder-strewn Vijayanagara empire ruins along the Tungabhadra River.", ["Historical Places", "Cultural Experiences", "Budget Destinations"], "Oct – Feb", "2–3 days", ["Virupaksha Temple", "Vittala Temple Stone Chariot", "Matanga Hill"], 2200, ["Backpackers", "History Buffs", "Photographers"], 15.3350, 76.4600, "heritage", "Jolada Rotti, South Indian Thali, Hippie Island Cafes", "Kannada", popular=True),
    _d("Mysuru", "Karnataka", "Royal Wodeyar palace architecture, silk markets, and serene Chamundi Hills.", ["Historical Places", "Cultural Experiences", "Family Trips"], "Oct – Feb", "2–3 days", ["Mysore Palace", "Chamundi Hill", "Brindavan Gardens", "Devaraja Market"], 3000, ["Families", "History Buffs"], 12.2958, 76.6394, "heritage", "Mysore Pak, Mysore Masala Dosa, Traditional Karnataka Thali", "Kannada", popular=True, weekend=True),
    _d("Gokarna", "Karnataka", "Quiet temple town paired with crescent beaches accessible via coastal trails.", ["Beaches", "Adventure", "Budget Destinations"], "Oct – Mar", "2–3 days", ["Om Beach", "Kudle Beach", "Half Moon Beach", "Mahabaleshwar Temple"], 2400, ["Backpackers", "Solo", "Couples"], 14.5479, 74.3188, "beach", "Karwar Coastal Thali, Beachside Cafes", "Kannada", hidden_gem=True, weekend=True),
    _d("Udupi", "Karnataka", "Sacred Krishna temple town, Malpe islands, and birthplace of Udupi cuisine.", ["Spiritual Tourism", "Beaches", "Budget Destinations"], "Oct – Mar", "2 days", ["Udupi Sri Krishna Matha", "Malpe Beach", "St. Mary's Island", "Kapu Lighthouse"], 2300, ["Families", "Pilgrims", "Foodies"], 13.3409, 74.7421, "beach", "Authentic Udupi Vegetarian Meals, Neer Dosa, Gadbad Ice Cream", "Kannada / Tulu", weekend=True),

    # TAMIL NADU
    _d("Ooty", "Tamil Nadu", "Queen of the Nilgiris with heritage toy train rides and botanical gardens.", ["Hill Stations", "Family Trips", "Romantic Getaways"], "Oct – Jun", "3 days", ["Nilgiri Mountain Railway", "Botanical Gardens", "Ooty Lake", "Doddabetta Peak"], 3300, ["Families", "Couples"], 11.4102, 76.6950, "hill", "Nilgiri Tea, Homemade Chocolates, South Indian Meals", "Tamil", popular=True),
    _d("Kodaikanal", "Tamil Nadu", "Pine-forested Palani Hills centered around a star-shaped lake and misty cliffs.", ["Hill Stations", "Romantic Getaways", "Nature and Waterfalls"], "Oct – Jun", "3 days", ["Kodaikanal Lake", "Coaker's Walk", "Pillar Rocks", "Pine Forest"], 3100, ["Couples", "Families"], 10.2381, 77.4892, "hill", "Tamil Nadu Traditional Meals, Artisanal Cheese & Chocolates", "Tamil", popular=True),
    _d("Chennai", "Tamil Nadu", "Coastal metropolis of Dravidian temples, Marina Beach, and classical music.", ["Cultural Experiences", "Beaches", "Family Trips"], "Nov – Feb", "2–3 days", ["Marina Beach", "Kapaleeshwarar Temple", "Fort St. George", "Mahabalipuram Day Trip"], 3400, ["Families", "Culture Seekers"], 13.0827, 80.2707, "city", "Filter Coffee, Idli-Sambar, Chettinad Cuisine, Traditional Banana Leaf Meals", "Tamil"),
    _d("Madurai", "Tamil Nadu", "Ancient temple city anchored by the towering gopurams of Meenakshi Amman.", ["Spiritual Tourism", "Historical Places", "Cultural Experiences"], "Oct – Mar", "2 days", ["Meenakshi Amman Temple", "Thirumalai Nayakkar Palace", "Gandhi Memorial Museum"], 2500, ["Pilgrims", "History Buffs"], 9.9252, 78.1198, "spiritual", "Jigarthanda, Madurai Kari Dosa / Veg Parotta", "Tamil"),
    _d("Rameswaram", "Tamil Nadu", "Sacred island town linked by Pamban Bridge and windswept Dhanushkodi sands.", ["Spiritual Tourism", "Beaches", "Historical Places"], "Oct – Apr", "2 days", ["Ramanathaswamy Temple", "Dhanushkodi", "Pamban Bridge", "APJ Abdul Kalam Memorial"], 2400, ["Pilgrims", "Families"], 9.2876, 79.3129, "spiritual", "Traditional Tamil Vegetarian Meals & Sea Breeze Cafes", "Tamil"),
    _d("Kanyakumari", "Tamil Nadu", "India's southernmost tip where the Arabian Sea, Bay of Bengal, and Indian Ocean meet.", ["Spiritual Tourism", "Beaches", "Family Trips"], "Oct – Mar", "2 days", ["Vivekananda Rock Memorial", "Thiruvalluvar Statue", "Sunset Point"], 2400, ["Families", "Pilgrims"], 8.0883, 77.5385, "beach", "Tamil & Kerala Coastal Meals, Nendran Chips", "Tamil"),
    _d("Yercaud", "Tamil Nadu", "Quiet Shevaroy Hills coffee town offering serene viewpoints and lake boating.", ["Hill Stations", "Weekend Trips", "Budget Destinations"], "Oct – Jun", "2 days", ["Yercaud Lake", "Lady's Seat", "Kiliyur Falls", "Shevaroy Temple"], 2200, ["Weekend Travelers", "Budget"], 11.7748, 78.2097, "hill", "South Indian Tiffins, Estate Coffee", "Tamil", hidden_gem=True, weekend=True),

    # GOA
    _d("North Goa", "Goa", "Lively coastal stretch of forts, beach clubs, flea markets, and sunset cliffs.", ["Beaches", "Weekend Trips", "Adventure"], "Nov – Feb", "3–4 days", ["Chapora Fort", "Anjuna Flea Market", "Vagator Beach", "Aguada Fort"], 4000, ["Friends", "Solo", "Couples"], 15.5494, 73.7535, "beach", "Goan Fish Curry, Vindaloo, Bebinca, Cafes", "Konkani / English", popular=True, weekend=True),
    _d("South Goa", "Goa", "Tranquil palm-lined coves, heritage mansions, and unhurried coastal luxury.", ["Beaches", "Romantic Getaways", "Family Trips"], "Nov – Feb", "3–4 days", ["Cola Beach", "Cabo de Rama Fort", "Benaulim Beach", "Dudhsagar Day Trip"], 4400, ["Couples", "Families"], 15.1773, 73.9636, "beach", "Goan Seafood Thali, Xacuti, Feni & Poi", "Konkani / English", popular=True),
    _d("Panaji", "Goa", "Charming Fontainhas Latin Quarter, Mandovi riverfront, and heritage churches.", ["Cultural Experiences", "Historical Places", "Weekend Trips"], "Nov – Feb", "2 days", ["Fontainhas Latin Quarter", "Our Lady of the Immaculate Conception", "Old Goa Churches"], 3500, ["Couples", "Culture Seekers"], 15.4909, 73.8278, "heritage", "Goan Bakery Pastries, Chorizo / Veg Ross Omelette", "Konkani / Portuguese", weekend=True),
    _d("Calangute", "Goa", "Bustling golden shoreline known for water sports and beachfront dining.", ["Beaches", "Family Trips", "Weekend Trips"], "Nov – Feb", "2–3 days", ["Calangute Beach", "St. Alex Church", "Water Sports Zone"], 3800, ["Families", "Groups"], 15.5439, 73.7553, "beach", "Goan Seafood, Shack Grills, Veg Thali", "Konkani"),
    _d("Baga", "Goa", "Energetic beach hub with parasailing, boardwalk cafes, and night markets.", ["Beaches", "Adventure", "Weekend Trips"], "Nov – Feb", "2–3 days", ["Baga Beach", "Tito's Lane", "Saturday Night Market"], 3900, ["Friends", "Solo"], 15.5553, 73.7517, "beach", "Goan Seafood & Coastal Street Food", "Konkani"),
    _d("Palolem", "Goa", "Crescent bay framed by forested headlands, silent discos, and kayak coves.", ["Beaches", "Romantic Getaways", "Budget Destinations"], "Nov – Mar", "2–3 days", ["Palolem Beach", "Butterfly Beach", "Cotigao Wildlife Sanctuary"], 3200, ["Couples", "Backpackers"], 15.0100, 74.0232, "beach", "Goan Coconut Curries & Beachfront Cafes", "Konkani"),

    # MAHARASHTRA
    _d("Mumbai", "Maharashtra", "Cosmopolitan Arabian Sea metropolis of Victorian Gothic architecture and coastal promenades.", ["Cultural Experiences", "Historical Places", "Family Trips"], "Nov – Feb", "3 days", ["Gateway of India", "Marine Drive", "Elephanta Caves", "Kala Ghoda"], 4800, ["Families", "Solo", "Foodies"], 19.0760, 72.8777, "city", "Vada Pav, Pav Bhaji, Bombay Sandwich, Coastal Seafood", "Marathi / Hindi", popular=True),
    _d("Pune", "Maharashtra", "Cultural capital blending Peshwa forts, leafy cafes, and Sahyadri hill gateways.", ["Cultural Experiences", "Historical Places", "Weekend Trips"], "Oct – Feb", "2–3 days", ["Shaniwar Wada", "Aga Khan Palace", "Sinhagad Fort", "FC Road"], 3200, ["Families", "Students", "Weekend Travelers"], 18.5204, 73.8567, "city", "Misal Pav, Mastani, Puran Poli", "Marathi", weekend=True),
    _d("Lonavala", "Maharashtra", "Sahyadri ridge escape of misty valleys, Bhaja caves, and monsoon waterfalls.", ["Hill Stations", "Weekend Trips", "Nature and Waterfalls"], "Jul – Feb", "2 days", ["Tiger's Leap", "Karla & Bhaja Caves", "Bhushi Dam", "Lohagad Fort"], 3100, ["Families", "Weekend Travelers"], 18.7557, 73.4091, "hill", "Lonavala Chikki, Hot Corn, Maharashtrian Thali", "Marathi", popular=True, weekend=True),
    _d("Mahabaleshwar", "Maharashtra", "Strawberry farms, Pratapgad Fort, and panoramic Sahyadri valley viewpoints.", ["Hill Stations", "Family Trips", "Romantic Getaways"], "Oct – Jun", "2–3 days", ["Arthur's Seat", "Venna Lake", "Pratapgad Fort", "Mapro Garden"], 3400, ["Families", "Couples"], 17.9237, 73.6586, "hill", "Fresh Strawberries & Cream, Maharashtrian Pithla Bhakri", "Marathi", weekend=True),
    _d("Matheran", "Maharashtra", "Asia's only automobile-free hill station reached by toy train or forest walk.", ["Hill Stations", "Weekend Trips", "Budget Destinations"], "Oct – May", "2 days", ["Panorama Point", "Echo Point", "Charlotte Lake", "Toy Train"], 2700, ["Couples", "Budget", "Weekend Travelers"], 18.9866, 73.2679, "hill", "Local Chikki, Simple Maharashtrian Home Meals", "Marathi", hidden_gem=True, weekend=True),
    _d("Ajanta and Ellora", "Maharashtra", "Extraordinary UNESCO rock-cut Buddhist, Hindu, and Jain cave monuments.", ["Historical Places", "Cultural Experiences", "Spiritual Tourism"], "Oct – Mar", "2–3 days", ["Ellora Caves (Kailasa Temple)", "Ajanta Caves", "Bibi Ka Maqbara", "Daulatabad Fort"], 2900, ["History Buffs", "Families"], 20.0258, 75.1780, "heritage", "Marathwada Thali, Naan Qalia, Tara Pan", "Marathi"),

    # RAJASTHAN
    _d("Jaipur", "Rajasthan", "The Pink City of hilltop forts, astronomical observatories, and royal bazaars.", ["Historical Places", "Cultural Experiences", "Family Trips"], "Oct – Mar", "3 days", ["Amber Fort", "Hawa Mahal", "City Palace", "Jantar Mantar"], 3600, ["Families", "Couples", "History Buffs"], 26.9124, 75.7873, "rajasthan", "Dal Baati Churma, Pyaaz Kachori, Ghewar, Rajasthani Thali", "Hindi / Rajasthani", popular=True),
    _d("Udaipur", "Rajasthan", "City of Lakes framed by white marble palaces and Aravalli sunset hills.", ["Romantic Getaways", "Historical Places", "Cultural Experiences"], "Oct – Mar", "3 days", ["City Palace", "Lake Pichola Boat Ride", "Jag Mandir", "Sajjangarh Monsoon Palace"], 4200, ["Couples", "Families", "Luxury"], 24.5854, 73.7125, "rajasthan", "Rajasthani Thali, Dal Baati, Mewari Veg Curries", "Hindi / Mewari", popular=True),
    _d("Jaisalmer", "Rajasthan", "Golden sandstone living fort rising above the sweeping Thar Desert dunes.", ["Historical Places", "Adventure", "Cultural Experiences"], "Nov – Feb", "2–3 days", ["Jaisalmer Fort", "Sam Sand Dunes", "Patwon Ki Haveli", "Gadisar Lake"], 3300, ["Couples", "Backpackers", "Photographers"], 26.9157, 70.9083, "rajasthan", "Ker Sangri, Gatte ki Sabzi, Rajasthani Thali", "Hindi / Marwari", popular=True),
    _d("Jodhpur", "Rajasthan", "The Blue City crowned by the towering Mehrangarh Fort and stepwells.", ["Historical Places", "Cultural Experiences", "Budget Destinations"], "Oct – Mar", "2–3 days", ["Mehrangarh Fort", "Jaswant Thada", "Toorji Ka Jhalra", "Clock Tower Market"], 3000, ["Solo", "Families", "History Buffs"], 26.2389, 73.0243, "rajasthan", "Mirchi Bada, Makhaniya Lassi, Dal Baati Churma", "Hindi / Marwari"),
    _d("Pushkar", "Rajasthan", "Sacred lakeside town of Brahma Temple, ghats, and bohemian rooftop cafes.", ["Spiritual Tourism", "Cultural Experiences", "Budget Destinations"], "Oct – Mar", "2 days", ["Pushkar Lake", "Brahma Temple", "Savitri Temple Ropeway"], 2200, ["Backpackers", "Solo", "Pilgrims"], 26.4899, 74.5511, "spiritual", "Malpua, Dal Baati, Pure Vegetarian Street Food", "Hindi", hidden_gem=True, weekend=True),
    _d("Mount Abu", "Rajasthan", "Rajasthan's lone hill station famed for marble Dilwara Jain Temples and Nakki Lake.", ["Hill Stations", "Spiritual Tourism", "Weekend Trips"], "Oct – Jun", "2 days", ["Dilwara Temples", "Nakki Lake", "Guru Shikhar", "Sunset Point"], 2800, ["Families", "Couples"], 24.5926, 72.7156, "hill", "Rajasthani & Gujarati Vegetarian Thali", "Hindi", weekend=True),

    # HIMACHAL PRADESH
    _d("Manali", "Himachal Pradesh", "Alpine Kullu Valley hub of cedar forests, Solang slopes, and riverside cafes.", ["Hill Stations", "Adventure", "Romantic Getaways"], "Mar – Jun & Oct – Dec", "3–4 days", ["Solang Valley", "Hadimba Temple", "Atal Tunnel", "Old Manali"], 3400, ["Couples", "Adventure Seekers", "Friends"], 32.2432, 77.1892, "hill", "Siddu, Trout, Himachali Dham, Himalayan Cafes", "Hindi / Pahadi", popular=True, monsoon="Heavy monsoon landslides Jul–Aug; check Rohtang/Atal Tunnel advisories."),
    _d("Shimla", "Himachal Pradesh", "Heritage summer capital of pedestrian Mall Road, Jakhu ridge, and pine trails.", ["Hill Stations", "Family Trips", "Weekend Trips"], "Mar – Jun & Dec – Feb", "3 days", ["The Ridge & Mall Road", "Jakhu Temple", "Kufri", "Kalka-Shimla Toy Train"], 3300, ["Families", "Couples"], 31.1048, 77.1734, "hill", "Chana Madra, Himachali Dham, Bakery Cafes", "Hindi / Pahadi", popular=True, weekend=True),
    _d("Kasol", "Himachal Pradesh", "Parvati Valley riverside hamlet known for Kheerganga treks and mountain stillness.", ["Adventure", "Budget Destinations", "Hill Stations"], "Mar – Jun & Oct – Nov", "2–3 days", ["Chalal Trail", "Manikaran Sahib", "Tosh Village", "Kheerganga Trek"], 2200, ["Backpackers", "Solo", "Trekkers"], 32.0100, 77.3150, "hill", "Israeli-Himalayan Cafes, Siddu, Rajma Chawal", "Hindi / Pahadi", weekend=True),
    _d("Dharamshala", "Himachal Pradesh", "Dhauladhar foothill home of McLeod Ganj monasteries and Triund ridge.", ["Hill Stations", "Spiritual Tourism", "Adventure"], "Mar – Jun & Sep – Dec", "3 days", ["Tsuglagkhang Dalai Lama Temple", "Triund Trek", "Bhagsunag Waterfall", "HPCA Stadium"], 2800, ["Solo", "Trekkers", "Culture Seekers"], 32.2190, 76.3234, "hill", "Tibetan Momos, Thukpa, Kangra Dham", "Hindi / Tibetan"),
    _d("Spiti Valley", "Himachal Pradesh", "High-altitude cold desert of thousand-year-old monasteries and starlit passes.", ["Adventure", "Cultural Experiences", "Hill Stations"], "Jun – Sep", "5–7 days", ["Key Monastery", "Kibber", "Chandratal Lake", "Hikkim Post Office"], 3500, ["Adventure Seekers", "Photographers"], 32.2461, 78.0349, "ladakh", "Thukpa, Butter Tea, Sea Buckthorn Juice", "Hindi / Bhoti", hidden_gem=True, permit="Foreign nationals require Inner Line Permit (ILP) via Reckong Peo/Shimla; roads open Jun–Oct only.", monsoon="Kunzum Pass & Losar routes snowbound Nov–May; verify BRO road status."),
    _d("Dalhousie", "Himachal Pradesh", "Pine-clad colonial hill town bordering Khajjiar's alpine meadows.", ["Hill Stations", "Romantic Getaways", "Family Trips"], "Mar – Jun & Oct – Dec", "2–3 days", ["Khajjiar Meadow", "Dainkund Peak", "St. John's Church", "Kalatop Sanctuary"], 2900, ["Families", "Couples"], 32.5387, 75.9710, "hill", "Himachali Dham, Chamba Rajma", "Hindi / Pahadi"),

    # UTTARAKHAND
    _d("Rishikesh", "Uttarakhand", "Yoga capital on the emerald Ganga offering river rafting and evening Ganga Aarti.", ["Spiritual Tourism", "Adventure", "Weekend Trips"], "Sep – Nov & Feb – May", "2–3 days", ["Laxman Jhula", "Triveni Ghat Ganga Aarti", "White-Water Rafting", "Beatles Ashram"], 2600, ["Solo", "Adventure Seekers", "Families"], 30.0869, 78.2676, "spiritual", "Satvik North Indian Meals, Ayurvedic Cafes, Aloo Puri", "Hindi", popular=True, weekend=True),
    _d("Mussoorie", "Uttarakhand", "Garhwal ridge town overlooking the Doon Valley with misty Camel's Back walks.", ["Hill Stations", "Family Trips", "Weekend Trips"], "Mar – Jun & Oct – Dec", "2–3 days", ["Kempty Falls", "Lal Tibba", "Gun Hill", "Landour Bakehouse"], 3200, ["Families", "Couples"], 30.4598, 78.0644, "hill", "Garhwali Aloo Ke Gutke, Landour Bakery & Chai", "Hindi", popular=True, weekend=True),
    _d("Nainital", "Uttarakhand", "Emerald crater lake town nestled in Kumaon oak forests and snow peaks.", ["Hill Stations", "Family Trips", "Romantic Getaways"], "Mar – Jun & Oct – Dec", "2–3 days", ["Naini Lake", "Naina Devi Temple", "Snow View Point", "Bhimtal"], 3100, ["Families", "Couples"], 29.3919, 79.4542, "hill", "Kumaoni Bhatt ki Churkani, Bal Mithai", "Hindi / Kumaoni", popular=True, weekend=True),
    _d("Auli", "Uttarakhand", "High-altitude Garhwal ski meadows facing Nanda Devi's towering summit.", ["Hill Stations", "Adventure", "Romantic Getaways"], "Dec – Mar & May – Jun", "3 days", ["Auli Ropeway", "Gurso Bugyal", "Nanda Devi Viewpoint", "Joshimath"], 3600, ["Adventure Seekers", "Couples"], 30.5284, 79.5698, "hill", "Garhwali Thali, Hot Pahadi Maggi & Tea", "Hindi", hidden_gem=True),
    _d("Dehradun", "Uttarakhand", "Leafy valley gateway to Mussoorie famed for Robber's Cave and Forest Institute.", ["Family Trips", "Weekend Trips", "Nature and Waterfalls"], "Mar – Jun & Oct – Dec", "2 days", ["Robber's Cave", "Forest Research Institute", "Sahastradhara", "Mindrolling Monastery"], 2800, ["Families", "Weekend Travelers"], 30.3165, 78.0322, "hill", "Garhwali Cuisine, Tibetan Momos, Bakery Rusks", "Hindi", weekend=True),
    _d("Jim Corbett", "Uttarakhand", "India's oldest national park protecting Bengal tigers across riverine sal forests.", ["Wildlife", "Family Trips", "Weekend Trips"], "Nov – Jun", "2–3 days", ["Dhikala Zone Safari", "Bijrani Zone", "Garjia Devi Temple", "Kosi River"], 4500, ["Wildlife Enthusiasts", "Families"], 29.5300, 78.7747, "wildlife", "Kumaoni & North Indian Resort Buffets", "Hindi", popular=True, weekend=True, permit="Safari zone permits must be booked in advance via the official Uttarakhand Forest portal."),

    # JAMMU AND KASHMIR
    _d("Srinagar", "Jammu and Kashmir", "Dal Lake houseboats, Mughal terraced gardens, and saffron-scented Kashmiri heritage.", ["Romantic Getaways", "Cultural Experiences", "Family Trips"], "Apr – Oct", "3–4 days", ["Dal Lake Shikara Ride", "Mughal Gardens", "Shankaracharya Temple", "Old City Markets"], 4200, ["Couples", "Families"], 34.0837, 74.7973, "kashmir", "Kashmiri Wazwan, Kahwa Tea, Nadru Yakhni, Veg Dum Aloo", "Kashmiri / Urdu", popular=True),
    _d("Gulmarg", "Jammu and Kashmir", "Snow-blanketed alpine meadow with one of the world's highest cable cars.", ["Hill Stations", "Adventure", "Romantic Getaways"], "Dec – Mar & May – Sep", "2–3 days", ["Gulmarg Gondola", "Apharwat Peak", "St. Mary's Church"], 4600, ["Couples", "Skiers", "Families"], 34.0484, 74.3805, "kashmir", "Kashmiri Kahwa, Rogan Josh / Kashmiri Pulao", "Kashmiri", popular=True),
    _d("Pahalgam", "Jammu and Kashmir", "Lidder River valley of pine meadows, Betaab Valley, and pony trails.", ["Hill Stations", "Nature and Waterfalls", "Family Trips"], "Apr – Oct", "2–3 days", ["Betaab Valley", "Aru Valley", "Baisaran Meadow", "Lidder River"], 3800, ["Families", "Couples"], 34.0161, 75.3150, "kashmir", "Kashmiri Pulao, Noon Chai, North Indian Meals", "Kashmiri"),
    _d("Sonamarg", "Jammu and Kashmir", "Golden meadow of glaciers, Thajiwas icefalls, and Sind River valleys.", ["Adventure", "Hill Stations", "Nature and Waterfalls"], "May – Oct", "1–2 days", ["Thajiwas Glacier", "Zoji La Approach", "Baltal Valley"], 3500, ["Nature Lovers", "Families"], 34.3033, 75.2932, "kashmir", "Kashmiri Kahwa & Valley Dhabas", "Kashmiri"),

    # LADAKH
    _d("Leh", "Ladakh", "High-altitude Himalayan capital of whitewashed stupas, palaces, and dramatic ridges.", ["Adventure", "Cultural Experiences", "Hill Stations"], "May – Sep", "3–4 days", ["Leh Palace", "Shanti Stupa", "Thiksey Monastery", "Magnetic Hill"], 3800, ["Adventure Seekers", "Solo", "Photographers"], 34.1526, 77.5771, "ladakh", "Thukpa, Momos, Skyu, Apricot Jam & Butter Tea", "Ladakhi / Hindi", popular=True, cultural="Allow 24–48 hours for high-altitude acclimatization upon arrival."),
    _d("Nubra Valley", "Ladakh", "Bactrian camel dunes, Diskit Monastery, and the Shyok-Nubra river confluence.", ["Adventure", "Nature and Waterfalls", "Cultural Experiences"], "May – Sep", "2 days", ["Hunder Sand Dunes", "Diskit Monastery", "Khardung La Pass", "Turtuk Village"], 3900, ["Adventure Seekers", "Road Trippers"], 34.6863, 77.5673, "ladakh", "Ladakhi & Balti Cuisine, Apricot Specialties", "Ladakhi / Balti", permit="Inner Line Permit / Ladakh Autonomous Hill Council environmental fee required for restricted zones."),
    _d("Pangong Lake", "Ladakh", "Luminous high-altitude brackish lake shifting from cobalt to emerald at 4,225m.", ["Adventure", "Nature and Waterfalls", "Romantic Getaways"], "May – Sep", "1–2 days", ["Pangong Tso Shoreline", "Chang La Pass", "Spangmik Viewpoint"], 4000, ["Photographers", "Road Trippers"], 33.7595, 78.6674, "ladakh", "Simple Camp Meals, Ginger-Lemon-Honey Tea", "Ladakhi", popular=True, permit="Inner Line Permit / Protected Area Permit required for Pangong Tso."),
    _d("Tso Moriri", "Ladakh", "Remote Changthang plateau wetland lake surrounded by 6,000m snow peaks.", ["Wildlife", "Adventure", "Nature and Waterfalls"], "Jun – Sep", "2 days", ["Tso Moriri Lake", "Korzok Monastery", "Kiagar Tso"], 3900, ["Wildlife Enthusiasts", "Offbeat Travelers"], 32.9056, 78.3167, "ladakh", "Korzok Homestay Meals, Tsampa, Butter Tea", "Ladakhi", hidden_gem=True, permit="Inner Line Permit / Protected Area Permit mandatory."),

    # WEST BENGAL
    _d("Kolkata", "West Bengal", "City of Joy celebrating grand Victoria-era architecture, tramways, and Bengali sweets.", ["Cultural Experiences", "Historical Places", "Family Trips"], "Oct – Mar", "3 days", ["Victoria Memorial", "Howrah Bridge", "Dakshineswar Temple", "Park Street"], 3300, ["Families", "Culture Seekers", "Foodies"], 22.5726, 88.3639, "city", "Bengali Thali, Kosha Mangsho / Shukto, Rosogolla, Mishti Doi", "Bengali", popular=True),
    _d("Darjeeling", "West Bengal", "Himalayan tea ridges, Kanchenjunga sunrises, and UNESCO Toy Train heritage.", ["Hill Stations", "Romantic Getaways", "Cultural Experiences"], "Mar – May & Oct – Dec", "3 days", ["Tiger Hill Sunrise", "Darjeeling Himalayan Railway", "Batasia Loop", "Happy Valley Tea Estate"], 3200, ["Couples", "Families"], 27.0410, 88.2663, "hill", "Darjeeling First-Flush Tea, Momos, Thukpa, Bengali Meals", "Nepali / Bengali", popular=True),
    _d("Kalimpong", "West Bengal", "Peaceful hillside town of orchid nurseries, monasteries, and Teesta views.", ["Hill Stations", "Budget Destinations", "Weekend Trips"], "Mar – May & Oct – Dec", "2–3 days", ["Deolo Hill", "Zang Dhok Palri Monastery", "Cactus Nursery"], 2600, ["Couples", "Slow Travelers"], 27.0594, 88.4695, "hill", "Lepcha & Tibetan Cuisine, Churpi, Darjeeling Tea", "Nepali / Bengali", hidden_gem=True),
    _d("Sundarbans", "West Bengal", "World's largest mangrove delta and UNESCO biosphere reserve of tidal creeks.", ["Wildlife", "Adventure", "Nature and Waterfalls"], "Nov – Feb", "2–3 days", ["Sajnekhali Watchtower", "Sudhanyakhali", "Dobanki Canopy Walk"], 3600, ["Wildlife Enthusiasts", "Eco-Travelers"], 21.9497, 89.1833, "wildlife", "Bengali River Fish / Veg Thali, Sundarban Honey", "Bengali", permit="Forest entry permit required from West Bengal Forest Department."),

    # SIKKIM
    _d("Gangtok", "Sikkim", "Vibrant ridge capital with cable cars, Rumtek Monastery, and Kanchenjunga vistas.", ["Hill Stations", "Cultural Experiences", "Family Trips"], "Mar – May & Oct – Dec", "3–4 days", ["MG Marg", "Rumtek Monastery", "Tsomgo Lake", "Nathula Pass"], 3400, ["Families", "Couples"], 27.3314, 88.6138, "northeast", "Sikkimese Phagshapa / Veg Thukpa, Gundruk, Momos", "Nepali / Sikkimese", popular=True, permit="Protected Area Permit (PAP) required for Tsomgo Lake & Nathula Pass."),
    _d("Pelling", "Sikkim", "West Sikkim sanctuary with glass skywalk views directly facing Kanchenjunga.", ["Hill Stations", "Nature and Waterfalls", "Romantic Getaways"], "Mar – May & Oct – Dec", "2–3 days", ["Pelling Skywalk", "Pemayangtse Monastery", "Kanchenjunga Falls", "Rabdentse Ruins"], 3000, ["Couples", "Families"], 27.3198, 88.2400, "northeast", "Sikkimese Homestay Meals, Kinema Curry", "Nepali / Lepcha"),
    _d("Lachung", "Sikkim", "High-altitude North Sikkim alpine village gateway to snowy passes.", ["Hill Stations", "Adventure", "Nature and Waterfalls"], "Apr – Jun & Oct – Nov", "2 days", ["Lachung Monastery", "Bhim Nala Falls", "Zero Point"], 3500, ["Adventure Seekers", "Families"], 27.6891, 88.7430, "northeast", "Hot Thukpa, Momos, Local Buckwheat Rotis", "Nepali / Bhutia", hidden_gem=True, permit="Protected Area Permit mandatory for North Sikkim (arrange via registered Sikkim operator)."),
    _d("Yumthang Valley", "Sikkim", "Alpine Valley of Flowers carpeted in rhododendrons beside glacial streams.", ["Nature and Waterfalls", "Adventure", "Hill Stations"], "Apr – Jun", "1–2 days", ["Shingba Rhododendron Sanctuary", "Yumthang Hot Springs", "Zero Point"], 3500, ["Nature Lovers", "Photographers"], 27.8268, 88.6958, "northeast", "Simple Mountain Lodge Meals & Hot Tea", "Nepali / Bhutia", hidden_gem=True, permit="North Sikkim Protected Area Permit mandatory."),

    # ASSAM AND NORTHEAST INDIA
    _d("Guwahati", "Assam", "Brahmaputra riverfront gateway to Northeast India and Kamakhya Temple.", ["Spiritual Tourism", "Cultural Experiences", "Family Trips"], "Oct – Apr", "2 days", ["Kamakhya Temple", "Umananda Island", "Brahmaputra Sunset Cruise", "Assam State Museum"], 3000, ["Families", "Pilgrims"], 26.1445, 91.7362, "northeast", "Assamese Thali, Khar, Masor Tenga / Veg Pitika", "Assamese", popular=True),
    _d("Kaziranga", "Assam", "UNESCO tall-grass floodplain famous for the Indian one-horned rhinoceros.", ["Wildlife", "Family Trips", "Nature and Waterfalls"], "Nov – Apr", "2–3 days", ["Central Kohora Safari", "Western Bagori Safari", "Kaziranga Orchid Park"], 4200, ["Wildlife Enthusiasts", "Families"], 26.5775, 93.1711, "wildlife", "Assamese Joha Rice Thali, Pitha, Assam Tea", "Assamese", popular=True, permit="Park safari entry permits issued at Kaziranga ranges; closed May–Oct."),
    _d("Shillong", "Meghalaya", "Scotland of the East with pine-rimmed lakes, live music cafes, and Khasi markets.", ["Hill Stations", "Cultural Experiences", "Weekend Trips"], "Oct – May", "3 days", ["Umiam Lake", "Ward's Lake", "Elephant Falls", "Laitlum Canyons"], 3200, ["Couples", "Friends", "Families"], 25.5788, 91.8933, "northeast", "Jadoh, Dohneiiong / Veg Khasi Meals, Pinewood Cafes", "Khasi / English", popular=True),
    _d("Cherrapunji", "Meghalaya", "Dramatic limestone canyons, living root bridges, and cascading monsoon waterfalls.", ["Nature and Waterfalls", "Adventure", "Hill Stations"], "Oct – May", "2–3 days", ["Double Decker Living Root Bridge", "Nohkalikai Falls", "Mawsmai Cave", "Wei Sawdong"], 2900, ["Trekkers", "Nature Lovers"], 25.2702, 91.7323, "waterfall", "Khasi Homestay Meals, Local Sohra Orange Honey", "Khasi", popular=True),
    _d("Tawang", "Arunachal Pradesh", "High-altitude Buddhist monastery town cradled in the Eastern Himalayas.", ["Spiritual Tourism", "Adventure", "Hill Stations"], "Mar – Jun & Sep – Nov", "4–5 days", ["Tawang Monastery", "Sela Pass", "Madhuri Lake", "Bum La Pass"], 3600, ["Adventure Seekers", "Culture Seekers"], 27.5861, 91.8594, "northeast", "Monpa Zan, Thukpa, Momos, Butter Tea", "Monpa / Hindi", hidden_gem=True, permit="Inner Line Permit (ILP) required for Indian citizens; PAP for foreign nationals."),
    _d("Ziro Valley", "Arunachal Pradesh", "UNESCO-tentative Apatani terraced paddy valley ringed by pine hills.", ["Cultural Experiences", "Nature and Waterfalls", "Budget Destinations"], "Mar – Oct", "3 days", ["Hong Village", "Meghna Cave Temple", "Kile Pakho", "Tarin Fish Farm"], 2800, ["Slow Travelers", "Culture Seekers"], 27.5449, 93.8197, "northeast", "Apatani Bamboo-Cooked Meals, Kiwi Wine / Herbal Teas", "Apatani / Hindi", hidden_gem=True, permit="Inner Line Permit (ILP) required for Arunachal Pradesh."),
    _d("Kohima", "Nagaland", "Naga hilltop capital celebrated for Hornbill heritage and Dzukou Valley treks.", ["Cultural Experiences", "Adventure", "Hill Stations"], "Oct – May", "3 days", ["Kohima War Cemetery", "Kisama Heritage Village", "Dzukou Valley Trek"], 3100, ["Culture Seekers", "Trekkers"], 25.6751, 94.1086, "northeast", "Naga Bamboo Shoot Curries, Smoked & Veg Tribal Platters", "Nagamese / English", hidden_gem=True, permit="Inner Line Permit (ILP) required for Nagaland."),
    _d("Imphal", "Manipur", "Historic valley capital gateway to Loktak's floating phumdis and Ima Keithel.", ["Cultural Experiences", "Nature and Waterfalls", "Historical Places"], "Oct – Apr", "2–3 days", ["Loktak Lake", "Kangla Fort", "Ima Keithel Women's Market", "Keibul Lamjao Park"], 2900, ["Culture Seekers", "Offbeat Travelers"], 24.8170, 93.9368, "northeast", "Eromba, Kangsoi, Chakhao Black Rice Kheer", "Manipuri", hidden_gem=True),
    _d("Agartala", "Tripura", "Royal palace city of Ujjayanta marble halls and lakeside Neermahal.", ["Historical Places", "Cultural Experiences", "Budget Destinations"], "Oct – Mar", "2–3 days", ["Ujjayanta Palace", "Neermahal Water Palace", "Unakoti Rock Carvings"], 2500, ["History Buffs", "Families"], 23.8315, 91.2868, "heritage", "Mui Borok, Bengali & Tripuri Thali", "Bengali / Kokborok", hidden_gem=True),
    _d("Aizawl", "Mizoram", "Steep-ridged Mizo capital offering misty valley vistas and choir heritage.", ["Hill Stations", "Cultural Experiences", "Budget Destinations"], "Oct – Apr", "2–3 days", ["Solomon's Temple", "Reiek Heritage Village", "Durtlang Hills", "Vantawng Falls"], 2800, ["Offbeat Travelers", "Culture Seekers"], 23.7271, 92.7176, "northeast", "Bai (Steamed Veg Stew), Sawhchiar, Mizo Meals", "Mizo / English", hidden_gem=True, permit="Inner Line Permit (ILP) required for Mizoram."),

    # UTTAR PRADESH
    _d("Varanasi", "Uttar Pradesh", "Timeless Ganga ghats, dawn boat rides, silk weavers, and Sarnath stupas.", ["Spiritual Tourism", "Cultural Experiences", "Historical Places"], "Oct – Mar", "2–3 days", ["Dashashwamedh Ghat Ganga Aarti", "Kashi Vishwanath Temple", "Sarnath", "Assi Ghat"], 2600, ["Culture Seekers", "Pilgrims", "Photographers"], 25.3176, 82.9739, "spiritual", "Kachori Sabzi, Banarasi Chaat, Malaiyyo, Lassi", "Hindi", popular=True),
    _d("Agra", "Uttar Pradesh", "Mughal architectural pinnacle of the Taj Mahal, Agra Fort, and Fatehpur Sikri.", ["Historical Places", "Romantic Getaways", "Weekend Trips"], "Oct – Mar", "2 days", ["Taj Mahal", "Agra Fort", "Mehtab Bagh", "Fatehpur Sikri"], 3300, ["Couples", "Families", "History Buffs"], 27.1767, 78.0081, "heritage", "Agra Petha, Bedai & Jalebi, Mughlai Cuisine", "Hindi", popular=True, weekend=True, cultural="Taj Mahal is closed on Fridays; book timed entry online via ASI."),
    _d("Lucknow", "Uttar Pradesh", "City of Nawabs celebrated for Bara Imambara, chikankari, and tehzeeb.", ["Cultural Experiences", "Historical Places", "Family Trips"], "Oct – Mar", "2–3 days", ["Bara Imambara", "Rumi Darwaza", "Hazratganj", "British Residency"], 3000, ["Foodies", "History Buffs", "Families"], 26.8467, 80.9462, "heritage", "Tunday Kebabi / Veg Galouti, Basket Chaat, Makhan Malai", "Hindi / Urdu"),
    _d("Ayodhya", "Uttar Pradesh", "Sacred Sarayu River city home to Ram Janmabhoomi Mandir and tranquil ghats.", ["Spiritual Tourism", "Family Trips"], "Oct – Mar", "2 days", ["Shri Ram Janmabhoomi Mandir", "Hanuman Garhi", "Saryu Ghat Aarti", "Kanak Bhawan"], 2500, ["Pilgrims", "Families"], 26.7922, 82.1998, "spiritual", "Traditional Awadhi Satvik Vegetarian Thali", "Hindi", popular=True),
    _d("Prayagraj", "Uttar Pradesh", "Sacred Triveni Sangam confluence of the Ganga, Yamuna, and mythical Saraswati.", ["Spiritual Tourism", "Historical Places"], "Oct – Mar", "2 days", ["Triveni Sangam", "Allahabad Fort", "Anand Bhavan", "Khusro Bagh"], 2400, ["Pilgrims", "History Buffs"], 25.4358, 81.8464, "spiritual", "Allahabadi Chaat, Guava Specialties, North Indian Thali", "Hindi"),
    _d("Mathura and Vrindavan", "Uttar Pradesh", "Twin Yamuna heritage towns of Krishna temples, evening aartis, and Holi culture.", ["Spiritual Tourism", "Weekend Trips", "Budget Destinations"], "Oct – Mar", "2 days", ["Prem Mandir", "Banke Bihari Temple", "Krishna Janmabhoomi", "Vishram Ghat"], 2200, ["Pilgrims", "Families", "Weekend Travelers"], 27.4924, 77.6737, "spiritual", "Mathura Peda, Lassi, Pure Vegetarian Braj Thali", "Hindi", weekend=True),

    # MADHYA PRADESH
    _d("Bhopal", "Madhya Pradesh", "City of Lakes linking Upper Lake sunsets with Bhimbetka and Sanchi Stupa.", ["Historical Places", "Family Trips", "Cultural Experiences"], "Oct – Mar", "2–3 days", ["Upper Lake (Bhojtal)", "Sanchi Stupa Day Trip", "Bhimbetka Rock Shelters", "Van Vihar"], 2800, ["Families", "History Buffs"], 23.2599, 77.4126, "heritage", "Bhopali Poha Jalebi, Sulemani Chai, Bhopali Cuisine", "Hindi"),
    _d("Indore", "Madhya Pradesh", "India's cleanest city and legendary night street-food capital near Mandu & Maheshwar.", ["Cultural Experiences", "Family Trips", "Weekend Trips"], "Oct – Mar", "2 days", ["Sarafa Bazaar", "Chappan Dukan", "Rajwada Palace", "Lal Bagh Palace"], 2800, ["Foodies", "Families"], 22.7196, 75.8577, "city", "Indori Poha, Garadu, Bhutte Ka Kees, Dal Bafla", "Hindi"),
    _d("Khajuraho", "Madhya Pradesh", "UNESCO Chandela sandstone temple complex celebrated for sculptural mastery.", ["Historical Places", "Cultural Experiences", "Spiritual Tourism"], "Oct – Mar", "2 days", ["Western Group of Temples", "Raneh Falls", "Panna National Park"], 2900, ["History Buffs", "Photographers"], 24.8318, 79.9199, "heritage", "Bundelkhandi Thali, Local Bakery Cafes", "Hindi", popular=True),
    _d("Pachmarhi", "Madhya Pradesh", "Satpura's verdant Queen of Hills with sandstone caves and Silver Falls.", ["Hill Stations", "Nature and Waterfalls", "Weekend Trips"], "Oct – Jun", "2–3 days", ["Bee Falls", "Dhoopgarh Sunset", "Pandav Caves", "Jata Shankar"], 2600, ["Families", "Nature Lovers"], 22.4674, 78.4346, "waterfall", "North Indian & Malwa Vegetarian Meals", "Hindi", hidden_gem=True, weekend=True),
    _d("Ujjain", "Madhya Pradesh", "Ancient Shipra River city home to Mahakaleshwar Jyotirlinga.", ["Spiritual Tourism", "Historical Places"], "Oct – Mar", "2 days", ["Mahakaleshwar Temple", "Mahakal Lok Corridor", "Ram Ghat", "Kal Bhairav"], 2400, ["Pilgrims", "Families"], 23.1765, 75.7885, "spiritual", "Malwa Dal Bafla, Poha, Satvik Meals", "Hindi"),
    _d("Kanha National Park", "Madhya Pradesh", "Sal-and-bamboo meadows that inspired The Jungle Book, rich in tigers and barasingha.", ["Wildlife", "Family Trips", "Nature and Waterfalls"], "Oct – Jun", "2–3 days", ["Kisli Zone Safari", "Mukki Zone Safari", "Bamni Dadar Sunset"], 4600, ["Wildlife Enthusiasts", "Families"], 22.3345, 80.6115, "wildlife", "Central Indian Lodge Dining", "Hindi", permit="Advance MP Online safari permit required; closed Jul–Sep."),

    # GUJARAT
    _d("Ahmedabad", "Gujarat", "India's first UNESCO World Heritage City of pols, stepwells, and Sabarmati Ashram.", ["Historical Places", "Cultural Experiences", "Family Trips"], "Nov – Feb", "2–3 days", ["Sabarmati Ashram", "Adalaj Stepwell", "Sidi Saiyyed Mosque", "Manek Chowk"], 3100, ["Families", "Culture Seekers"], 23.0225, 72.5714, "heritage", "Gujarati Thali, Khaman Dhokla, Fafda-Jalebi, Khakhra", "Gujarati"),
    _d("Rann of Kutch", "Gujarat", "Surreal white salt desert glowing under full-moon skies during Rann Utsav.", ["Cultural Experiences", "Adventure", "Romantic Getaways"], "Nov – Feb", "2–3 days", ["White Rann (Dhordo)", "Kalo Dungar", "Bhuj Handicraft Villages"], 4200, ["Couples", "Photographers", "Families"], 23.7337, 69.8597, "rajasthan", "Kutchi Dabeli, Bajra Rotlo, Gujarati Thali", "Gujarati / Kutchi", popular=True, permit="Online BSF/Dhordo White Rann entry permit required (available at Bhirandiyara checkpost/online)."),
    _d("Statue of Unity", "Gujarat", "World's tallest statue set beside the Narmada Sardar Sarovar Dam and Valley of Flowers.", ["Family Trips", "Weekend Trips", "Nature and Waterfalls"], "Oct – Mar", "1–2 days", ["Statue of Unity Viewing Gallery", "Sardar Sarovar Dam", "Jungle Safari", "Laser Light Show"], 3200, ["Families", "Weekend Travelers"], 21.8380, 73.7191, "city", "Gujarati Thali, Ekta Food Court", "Gujarati", weekend=True),
    _d("Somnath", "Gujarat", "Arabian Sea shore temple housing the first of the twelve sacred Jyotirlingas.", ["Spiritual Tourism", "Beaches", "Family Trips"], "Oct – Mar", "1–2 days", ["Somnath Temple", "Triveni Sangam", "Bhalka Tirth"], 2400, ["Pilgrims", "Families"], 20.8880, 70.4012, "spiritual", "Kathiyawadi & Gujarati Vegetarian Thali", "Gujarati"),
    _d("Dwarka", "Gujarat", "Coastal kingdom of Dwarkadhish Temple, Bet Dwarka island, and Gomti Ghat.", ["Spiritual Tourism", "Historical Places", "Beaches"], "Oct – Mar", "2 days", ["Dwarkadhish Temple", "Bet Dwarka", "Nageshwar Jyotirlinga", "Sudama Setu"], 2500, ["Pilgrims", "Families"], 22.2442, 68.9685, "spiritual", "Gujarati Thali, Coastal Kathiyawadi Meals", "Gujarati"),
    _d("Gir National Park", "Gujarat", "The world's last natural sanctuary of the majestic Asiatic lion.", ["Wildlife", "Family Trips"], "Dec – Mar", "2 days", ["Gir Jungle Trail Safari", "Devalia Safari Park", "Kamleshwar Dam"], 4000, ["Wildlife Enthusiasts", "Families"], 21.1243, 70.8242, "wildlife", "Kathiyawadi Ringan Olo, Bajra Rotlo, Gujarati Thali", "Gujarati", permit="Online Gir safari permit mandatory; closed mid-Jun to mid-Oct."),

    # ODISHA
    _d("Puri", "Odisha", "Sacred Bay of Bengal beach city of Jagannath Temple and timeless Rath Yatra heritage.", ["Spiritual Tourism", "Beaches", "Family Trips"], "Oct – Mar", "2–3 days", ["Jagannath Temple", "Puri Golden Beach", "Raghurajpur Artist Village"], 2600, ["Pilgrims", "Families"], 19.8135, 85.8312, "spiritual", "Mahaprasad, Dalma, Chhena Poda, Odisha Seafood", "Odia", popular=True),
    _d("Bhubaneswar", "Odisha", "Temple city of Kalinga stone architecture, Udayagiri caves, and tribal museums.", ["Historical Places", "Spiritual Tourism", "Cultural Experiences"], "Oct – Mar", "2 days", ["Lingaraj Temple", "Udayagiri & Khandagiri Caves", "Nandankanan", "Dhauli Shanti Stupa"], 2700, ["History Buffs", "Families"], 20.2961, 85.8245, "heritage", "Odia Pakhala Bhata, Dalma, Chhena Poda", "Odia"),
    _d("Konark", "Odisha", "UNESCO 13th-century Sun Temple carved as a colossal stone chariot by the sea.", ["Historical Places", "Beaches", "Weekend Trips"], "Oct – Mar", "1–2 days", ["Konark Sun Temple", "Chandrabhaga Beach", "ASI Museum"], 2300, ["History Buffs", "Photographers"], 19.8876, 86.0945, "heritage", "Coastal Odia Thali, Chhena Poda", "Odia", weekend=True),
    _d("Chilika Lake", "Odisha", "Asia's largest brackish lagoon welcoming migratory flamingos and Irrawaddy dolphins.", ["Wildlife", "Nature and Waterfalls", "Weekend Trips"], "Nov – Feb", "1–2 days", ["Satapada Dolphin Point", "Nalabana Bird Sanctuary", "Kalijai Temple"], 2400, ["Wildlife Enthusiasts", "Families"], 19.7216, 85.3186, "wildlife", "Chilika Crab / Fresh Lagoon Meals, Odia Thali", "Odia", hidden_gem=True, weekend=True),
    _d("Simlipal", "Odisha", "Tiger reserve and biosphere of sal forests, Barehipani Falls, and red-silk cottons.", ["Wildlife", "Nature and Waterfalls", "Adventure"], "Nov – May", "2–3 days", ["Barehipani Falls", "Joranda Falls", "Simlipal Safari"], 2800, ["Wildlife Enthusiasts", "Nature Lovers"], 21.7500, 86.3333, "wildlife", "Odia Homestay & Forest Lodge Meals", "Odia", hidden_gem=True, permit="Forest entry permit required at Pithabata/Jashipur gates; closed monsoon."),
]


def get_india_states() -> List[str]:
    return sorted({d["state"] for d in INDIA_DESTINATIONS})


def find_india_destination(name_or_query: str) -> Optional[Dict[str, Any]]:
    q = name_or_query.strip().lower()
    for d in INDIA_DESTINATIONS:
        if d["name"].lower() == q:
            return d
    for d in INDIA_DESTINATIONS:
        if q in d["name"].lower():
            return d
    return None


def filter_india_destinations(
    state: Optional[str] = None,
    category: Optional[str] = None,
    search: Optional[str] = None,
    tag: Optional[str] = None,
) -> List[Dict[str, Any]]:
    results = list(INDIA_DESTINATIONS)
    if state and state.lower() != "all":
        results = [d for d in results if d["state"].lower() == state.lower()]
    if category and category.lower() != "all":
        results = [
            d for d in results if any(c.lower() == category.lower() for c in d["categories"])
        ]
    if tag == "popular":
        results = [d for d in results if d["is_popular"]]
    elif tag == "hidden_gem":
        results = [d for d in results if d["is_hidden_gem"]]
    elif tag == "weekend":
        results = [d for d in results if d["is_weekend_getaway"]]

    if search and search.strip():
        q = search.strip().lower()
        results = [
            d
            for d in results
            if q in d["name"].lower()
            or q in d["state"].lower()
            or q in d["description"].lower()
            or any(q in a.lower() for a in d["popular_attractions"])
        ]
    return results
