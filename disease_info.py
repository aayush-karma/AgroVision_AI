"""
Agronomic guidance and disease metadata for Tomato crop health management.
Focuses on Solanum lycopersicum foliar health:
  1. Bacterial Spot
  2. Early Blight
  3. Late Blight
  4. Septoria Leaf Spot
  5. Yellow Leaf Curl Virus
  6. Healthy Leaf

Provides general cultural, environmental, and organic care guidance
without specific chemical medicine or pesticide prescriptions.
"""

DISEASE_DATA = {
    "Bacterial Spot": {
        "scientific_name": "Xanthomonas campestris pv. vesicatoria",
        "common_name": "Tomato Bacterial Spot (जीवाणु धब्बा रोग)",
        "status_type": "disease",
        "severity": "High Threat",
        "symptoms": [
            "Small, dark brown to black circular lesions (1–3 mm) with water-soaked greasy margins.",
            "Lesions may coalesce into irregular dead patches, causing leaves to look ragged or shot-holed.",
            "Severely affected foliage turns yellow, withers, and drops prematurely, exposing fruit to sunscald.",
            "Can affect leaves, stems, and green fruits (producing raised scabby spots on fruit)."
        ],
        "cause_and_conditions": (
            "Caused by the bacterium Xanthomonas campestris pv. vesicatoria. "
            "Favored by warm temperatures (24°C to 30°C) with frequent rain, high relative humidity (>85%), "
            "and splashing water from overhead sprinklers or driving rains."
        ),
        "management_guidance": [
            "Always source certified disease-free, hot-water-treated tomato seeds and healthy nursery transplants.",
            "Strictly avoid overhead irrigation; utilize drip watering or furrow watering directly at root level to keep foliage dry.",
            "Do not work in tomato fields or prune plants when the foliage is wet to avoid mechanically spreading bacteria.",
            "Rotate crops with non-solanaceous species (such as corn, beans, or sorghum) for at least 2 to 3 years.",
            "Remove and destroy infected crop residues and volunteer tomato plants immediately after harvest.",
            "Sanitize garden tools, stakes, and cages with a 10% bleach or disinfectant solution between handling plants."
        ],
        "prevention_summary": "Keep leaf canopies dry, avoid overhead watering, work in fields only when dry, and plant certified seeds."
    },

    "Early Blight": {
        "scientific_name": "Alternaria solani",
        "common_name": "Tomato Early Blight (अगेती झुलसा)",
        "status_type": "disease",
        "severity": "Moderate to High",
        "symptoms": [
            "Distinctive concentric target-board or bullseye rings on older lower leaves.",
            "Dark brown to black necrotic spots bordered by prominent yellow chlorotic halos.",
            "Leaves turn brown, dry out, and drop prematurely, progressing upwards along the vine.",
            "Dark, sunken, leathery lesions may develop on the stem near the soil line (collar rot)."
        ],
        "cause_and_conditions": (
            "Caused by the fungal pathogen Alternaria solani. "
            "Favored by warm temperatures (24°C to 29°C) combined with heavy morning dew, high humidity, "
            "and alternating wet and dry weather cycles."
        ),
        "management_guidance": [
            "Bottom-prune the lower 10–12 inches of foliage as plants mature to eliminate leaves touching the soil.",
            "Apply a clean organic mulch layer (straw, dry grass, or wood chips) around the plant base to prevent soil splash.",
            "Maintain generous plant spacing (minimum 50–60 cm between plants) for optimal airflow and rapid drying.",
            "Support and stake vines upright using cages or trellises to elevate foliage off wet ground.",
            "Practice 3-year crop rotation avoiding other solanaceous crops (potatoes, eggplants, peppers).",
            "Avoid excessive or deficient nitrogen; maintain balanced plant nutrition through soil-test recommendations."
        ],
        "prevention_summary": "Prune lower leaves, mulch soil surface, stake vines upright, and practice 3-year crop rotation."
    },

    "Late Blight": {
        "scientific_name": "Phytophthora infestans",
        "common_name": "Tomato Late Blight (पछेती झुलसा)",
        "status_type": "disease",
        "severity": "Critical / Emergency Threat",
        "symptoms": [
            "Large, irregular water-soaked pale-to-dark green lesions that rapidly turn dark brown or purplish-black.",
            "Delicate white, mildew-like fungal down visible on the undersides of leaves during high humidity or damp mornings.",
            "Entire vine canopy collapses, withers, and turns brown within 2 to 4 days under wet conditions.",
            "Foul, distinct rotting odor emanating from severely infected tomato rows.",
            "Firm, greasy, olive-brown sunken patches on green or ripe tomato fruit."
        ],
        "cause_and_conditions": (
            "Caused by the aggressive oomycete pathogen Phytophthora infestans. "
            "Thrives in cool, cloudy, and persistently damp conditions (12°C to 22°C with relative humidity above 90%)."
        ),
        "management_guidance": [
            "Promptly rogue (uproot) and bag severely diseased plants to prevent airborne spores from infecting adjacent crops.",
            "Plant late-blight-resistant tomato varieties (such as Mountain Magic, Defiant, or Iron Lady) when possible.",
            "Ensure excellent field drainage so water does not stand in furrows or low-lying planting beds.",
            "Irrigate exclusively early in the morning so daylight and breeze dry the canopy completely before nightfall.",
            "Widen spacing between rows to maximize cross-ventilation throughout the foliage.",
            "Monitor regional agricultural alerts (KVK / Krishi Vigyan Kendra) during prolonged foggy or overcast spells."
        ],
        "prevention_summary": "Select resistant varieties, maximize drainage, bag and discard infected plants, and avoid evening watering."
    },

    "Septoria Leaf Spot": {
        "scientific_name": "Septoria lycopersici",
        "common_name": "Tomato Septoria Leaf Spot (सेप्टोरिया पत्ती धब्बा)",
        "status_type": "disease",
        "severity": "Moderate to High",
        "symptoms": [
            "Numerous small (2–3 mm), circular spots with dark brown margins and sunken tan or grayish-white centers.",
            "Tiny black specks (pycnidia - fungal fruiting bodies) clearly visible inside the light-colored lesion centers.",
            "Affected leaves develop chlorotic yellow rings around the lesions, wither, and drop from the bottom up.",
            "Severe defoliation exposes developing tomatoes to sunscald and reduces fruit yield drastically."
        ],
        "cause_and_conditions": (
            "Caused by the fungus Septoria lycopersici. "
            "Favored by moderate temperatures (20°C to 25°C) and extended periods of leaf wetness caused by "
            "rain, heavy dew, or overhead sprinkler systems."
        ),
        "management_guidance": [
            "Remove and dispose of diseased lower leaves as soon as first spots appear on bottom foliage.",
            "Install a thick mulch layer around the base of vines to suppress soil-borne fungal spores from splashing upward.",
            "Never use overhead watering; direct irrigation to the roots through soaker hoses or drip lines.",
            "Eradicate wild nightshade weeds (Solanum nigrum) from field perimeters that act as disease reservoirs.",
            "Clean and sterilize stakes, cages, and pruning shears before and after working with plants.",
            "Practice 2- to 3-year crop rotation with non-host crops such as corn, legumes, or brassicas."
        ],
        "prevention_summary": "Prune spotted lower leaves, install ground mulch, avoid wetting foliage, and weed perimeter nightshades."
    },

    "Yellow Leaf Curl Virus": {
        "scientific_name": "Tomato Yellow Leaf Curl Virus (TYLCV)",
        "common_name": "Tomato Yellow Leaf Curl Virus (पत्ती मरोड़ विषाणु)",
        "status_type": "disease",
        "severity": "Severe / High Threat",
        "symptoms": [
            "Marked upward and inward curling/cupping of leaflet margins (giving a cupped or spooned look).",
            "Prominent chlorosis (pale yellowing) of leaf edges and interveinal areas, while veins remain greener.",
            "Severe plant stunting, shortened internodes, and bushy, erect, dwarf plant architecture.",
            "Flowers drop prematurely without setting fruit; substantial or near-total fruit yield loss if infected early."
        ],
        "cause_and_conditions": (
            "Caused by Tomato Yellow Leaf Curl Virus (Begomovirus / Geminiviridae family). "
            "Exclusively transmitted by the silverleaf whitefly vector (Bemisia tabaci). "
            "Prevalent during warm, dry weather conditions that support high whitefly populations."
        ),
        "management_guidance": [
            "Deploy yellow sticky traps (1 trap per 10–15 m²) across the field to monitor and mass-trap whitefly vectors.",
            "Grow seedlings inside 50-mesh fine insect-proof nylon netting during nursery stages before field transplanting.",
            "Use UV-reflective silver plastic mulch on soil beds; the reflected light disorients and repels incoming whiteflies.",
            "Immediately rogue (uproot) and destroy early-infected viral plants to prevent whiteflies from feeding and spreading the virus.",
            "Plant certified TYLCV-resistant or tolerant tomato hybrids (such as Tyking, Security 28, or Alambra).",
            "Maintain a host-free crop break between seasons and eliminate weed hosts like nightshade and wild mallow."
        ],
        "prevention_summary": "Control whitefly vectors using yellow sticky traps, insect nets, reflective mulch, and resistant varieties."
    },

    "Healthy": {
        "scientific_name": "Solanum lycopersicum",
        "common_name": "Healthy Tomato Foliage (स्वस्थ टमाटर का पत्ता)",
        "status_type": "healthy",
        "severity": "None (Optimal Condition)",
        "symptoms": [
            "Vibrant, uniform green foliage with robust compound leaflets and clean serrated margins.",
            "No necrotic spots, water-soaked lesions, leaf curling, chlorosis, or fungal sporulation.",
            "Active photosynthesis, sturdy petioles, and healthy vegetative growth supporting flowering and fruit set."
        ],
        "cause_and_conditions": "Optimal agronomic care, balanced soil moisture, proper staking, and low vector/pathogen pressure.",
        "management_guidance": [
            "Continue routine field scouting every 3 to 4 days to catch any initial signs of pests, whiteflies, or blight.",
            "Maintain even, consistent soil moisture with drip lines; avoid alternating between drought and over-watering (prevents blossom end rot and fruit splitting).",
            "Provide balanced N-P-K nutrition with essential calcium and magnesium based on seasonal soil tests.",
            "Ensure sturdy staking, trellising, or caging to keep vines erect and fruit elevated above ground.",
            "Remove side suckers selectively to balance vegetative leaf canopy with healthy airflow and maximum sunlight penetration."
        ],
        "prevention_summary": "Maintain regular 3-day scouting, even drip irrigation, balanced calcium nutrition, and sturdy trellising."
    }
}

def get_guidance(condition_name):
    """Safely retrieves agronomic guidance dictionary for a condition."""
    return DISEASE_DATA.get(condition_name, {
        "scientific_name": "Solanum lycopersicum",
        "common_name": condition_name,
        "status_type": "unknown",
        "severity": "Unknown",
        "symptoms": ["Consult an agricultural specialist or local KVK for symptom diagnosis."],
        "cause_and_conditions": "Condition data not registered.",
        "management_guidance": [
            "Isolate the affected plant sample.",
            "Take the sample to a local agricultural extension center or Krishi Vigyan Kendra (KVK) for laboratory confirmation."
        ],
        "prevention_summary": "Follow general good agricultural practices (GAP)."
    })
