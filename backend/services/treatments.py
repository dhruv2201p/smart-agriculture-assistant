"""
Treatment & Prevention Knowledge Base
=====================================
Stores curated organic, chemical, and preventive farming advice
for diseases across the supported crops, with simple fallbacks.
"""

from typing import Dict

TREATMENT_ADVISORY: Dict[str, Dict[str, Dict[str, str]]] = {
    "apple": {
        "Alternaria leaf spot": {
            "organic": "Spray copper-based fungicides or neem oil (0.5%) at early bud stage; prune lower foliage to improve air circulation.",
            "chemical": "Apply Mancozeb (2.5 g/L) or Iprodione spray upon first sign of lesions.",
            "prevention": "Rake and destroy fallen leaves in autumn; prune canopies to maximize sunlight penetration.",
        },
        "Brown spot": {
            "organic": "Apply bio-fungicide Bacillus subtilis or bio-sulfur spray during humid periods.",
            "chemical": "Spray Chlorothalonil or Captan 50 WP according to local extension dosage.",
            "prevention": "Avoid overhead sprinkler irrigation; maintain adequate tree spacing and balanced potassium nutrition.",
        },
        "Gray spot": {
            "organic": "Apply potassium bicarbonate spray (3 g/L) combined with light horticultural oil.",
            "chemical": "Apply systemic strobilurin fungicides (e.g. Pyraclostrobin or Kresoxim-methyl).",
            "prevention": "Prune out diseased twigs during dormancy; disinfect pruning shears with 70% alcohol.",
        },
        "Rust": {
            "organic": "Dust with wettable sulfur early in the season before cedar gall spore release.",
            "chemical": "Apply Myclobutanil or Tebuconazole fungicide at tight cluster through petal fall.",
            "prevention": "Remove nearby wild juniper or cedar trees (alternate hosts) within a 500-meter radius.",
        },
        "Healthy leaf": {
            "organic": "Maintain regular foliar compost tea and balanced organic mulch.",
            "chemical": "No chemical treatment required. Routine preventative monitoring is advised.",
            "prevention": "Continue regular pest scouting, balanced irrigation, and balanced NPK soil nutrition.",
        },
    },
    "black_gram_leaf": {
        "Cercospora leaf spot": {
            "organic": "Spray neem seed kernel extract (NSKE 5%) or copper oxychloride (2.5 g/L).",
            "chemical": "Foliar spray Carbendazim (1 g/L) or Propiconazole (1 ml/L) at 15-day intervals.",
            "prevention": "Practice crop rotation with non-legumes; practice deep summer plowing to bury crop debris.",
        },
        "Healthy": {
            "organic": "Maintain soil organic carbon and beneficial rhizobial nodulation.",
            "chemical": "No treatment required. Crop shows healthy vegetative vigor.",
            "prevention": "Ensure adequate field drainage to prevent waterlogging during flowering.",
        },
        "Insect": {
            "organic": "Install yellow sticky traps (15/ha) and spray neem oil 10,000 ppm (2 ml/L) for whiteflies/aphids.",
            "chemical": "Apply Dimethoate 30 EC (1.7 ml/L) or Imidacloprid 17.8 SL (0.3 ml/L).",
            "prevention": "Intercrop with maize or sorghum as border crops to minimize pest vector migration.",
        },
        "Leaf Crinkle": {
            "organic": "Rogue out infected stunted plants early to prevent whitefly transmission.",
            "chemical": "Control whitefly vectors using Acetamiprid 20 SP (0.2 g/L).",
            "prevention": "Use certified virus-free seeds and adopt early sowing to evade peak vector populations.",
        },
        "Yellow Mosaic": {
            "organic": "Spray NSKE 5% and install yellow sticky traps to reduce Bemisia tabaci (whitefly) vectors.",
            "chemical": "Seed treatment with Imidacloprid 600 FS followed by foliar Thiamethoxam 25 WG.",
            "prevention": "Grow yellow mosaic virus (YMV) resistant varieties; rogue out virus-infected plants immediately.",
        },
    },
    "coconut": {
        "Bud Root Dropping": {
            "organic": "Apply 50 kg farmyard manure per palm along with 5 kg neem cake annually.",
            "chemical": "Soil application of balanced NPK + Borax (50 g/palm) and Zinc Sulfate (50 g/palm).",
            "prevention": "Ensure proper irrigation in dry seasons and improve root zone soil aeration.",
        },
        "Bud Rot": {
            "organic": "Clean infected bud tissues thoroughly and apply Bordeaux paste (10%) to the crown.",
            "chemical": "Apply Copper Oxychloride (3 g/L) or Metalaxyl-Mancozeb sachet (2 g in palm crown).",
            "prevention": "Provide prophylactic copper fungicidal sprays before monsoon rains commence.",
        },
        "Gray Leaf Spot": {
            "organic": "Spray 1% Bordeaux mixture on the lower canopy leaves during initial spotting.",
            "chemical": "Apply Hexaconazole 5 EC (2 ml/L) or Mancozeb (2 g/L) to affected fronds.",
            "prevention": "Cut and burn heavily dried lower fronds; ensure adequate potassium fertilization.",
        },
        "Leaf Rot": {
            "organic": "Pour neem oil + garlic emulsion onto the spindle leaves; prune severely affected rotten leaflets.",
            "chemical": "Apply Hexaconazole 5 EC (2 ml) or Mancozeb (3 g) in 300 ml water to the spindle.",
            "prevention": "Treat palms concurrently for rhinoceros beetle damage which creates infection wounds.",
        },
        "Stem Bleeding": {
            "organic": "Chisel out infected bleeding bark tissues and coat with coal tar or Bordeaux paste.",
            "chemical": "Apply Calixin (Tridemorph 5 ml in 100 ml water) root feeding or trunk application.",
            "prevention": "Avoid trunk injuries from farm implements; ensure proper drainage around the basin.",
        },
    },
    "coffee": {
        "Cerscospora": {
            "organic": "Provide adequate canopy shade; spray 1% Bordeaux mixture during berry development.",
            "chemical": "Spray Copper Oxychloride 50 WP (2.5 g/L) or Chlorothalonil 75 WP (2 g/L).",
            "prevention": "Avoid nutrient starvation in nursery plants; maintain 50-60% filtered shade.",
        },
        "Healthy": {
            "organic": "Maintain balanced mulching with coffee cherry pulp and organic manure.",
            "chemical": "No chemicals required. Plant displays normal green foliage.",
            "prevention": "Regular canopy pruning after harvest to maximize interior light balance.",
        },
        "Leaf rust": {
            "organic": "Spray 0.5% Bordeaux mixture prior to the monsoon and post-monsoon periods.",
            "chemical": "Apply systemic Triadimefon 25 WP (0.5 g/L) or Hexaconazole 5 EC (1 ml/L).",
            "prevention": "Plant resistant cultivars (e.g. S.795, Cauvery); avoid overly dense bush canopy.",
        },
        "Miner": {
            "organic": "Conserve parasitic wasps (Chrysocharis spp.); install pheromone traps.",
            "chemical": "Spray Chlorpyrifos 20 EC or Cartap Hydrochloride 50 SP during peak moth flight.",
            "prevention": "Prune infested suckers; maintain healthy shade to disfavor miner oviposition.",
        },
        "Phoma": {
            "organic": "Prune back dieback branches 5 cm below infected tissue and spray copper hydroxide.",
            "chemical": "Spray Pyraclostrobin or Tebuconazole during cold, wet, windy weather.",
            "prevention": "Plant windbreaks along hill ridges to reduce cold wind leaf abrasions.",
        },
    },
    "grapes": {
        "Bacterial Leaf Spot": {
            "organic": "Spray copper hydroxide (2 g/L) combined with agricultural streptomycin (100 ppm).",
            "chemical": "Apply Streptocycline (0.5 g/L) combined with Copper Oxychloride (2.5 g/L).",
            "prevention": "Sterilize secateurs during vineyard pruning; remove and burn infected vine canes.",
        },
        "Downy Mildew": {
            "organic": "Apply preventative 1% Bordeaux mixture before rain spells; spray potassium phosphonate.",
            "chemical": "Apply Metalaxyl + Mancozeb (2.5 g/L) or Dimethomorph (1 g/L) to leaf undersides.",
            "prevention": "Shoot thinning to improve airflow; avoid micro-sprinklers that wet grape foliage.",
        },
        "Healthy Leaves": {
            "organic": "Maintain regular foliar seaweed extract and canopy aeration.",
            "chemical": "No chemical application needed. Vines are healthy.",
            "prevention": "Regular canopy management, balanced nitrogen/calcium ratio, and drip irrigation.",
        },
        "Powdery Mildew": {
            "organic": "Apply wettable sulfur (2 g/L) or potassium bicarbonate (4 g/L) on leaf surfaces.",
            "chemical": "Foliar spray of Difenoconazole 25 EC (0.5 ml/L) or Penconazole 10 EC (0.5 ml/L).",
            "prevention": "Ensure good sun penetration through the vine trellis; avoid excessive nitrogen.",
        },
    },
    "jute": {
        "Cescospora Leaf Spot": {
            "organic": "Spray neem oil 1% or copper oxychloride (2 g/L) at first symptom appearance.",
            "chemical": "Apply Carbendazim 50 WP (1 g/L) or Mancozeb 75 WP (2.5 g/L).",
            "prevention": "Treat seeds with Trichoderma viride (10 g/kg) before sowing; practice crop rotation.",
        },
        "Golden Mosaic": {
            "organic": "Spray neem seed kernel extract (NSKE 5%) to repel whitefly insect vectors.",
            "chemical": "Foliar spray Acetamiprid 20 SP (0.25 g/L) or Thiamethoxam 25 WG (0.3 g/L).",
            "prevention": "Use clean disease-free certified seeds; rogue out virus-infected jute plants early.",
        },
        "Healthy Leaf": {
            "organic": "Maintain optimal organic compost dressing and soil moisture.",
            "chemical": "No chemicals needed. Jute fiber plants are vigorous and healthy.",
            "prevention": "Keep field free of weed hosts and ensure adequate soil nitrogen levels.",
        },
    },
    "maize": {
        "Blight": {
            "organic": "Foliar spray of Trichoderma harzianum bio-agent; prune heavily blighted lower leaves.",
            "chemical": "Apply Mancozeb 75 WP (2.5 g/L) or Azoxystrobin (1 ml/L) at knee-high stage.",
            "prevention": "Rotate maize with soybean or cowpea; destroy leftover maize stalk stubble.",
        },
        "Common_Rust": {
            "organic": "Apply sulfur dust (25 kg/ha) or Bacillus amyloliquefaciens bio-fungicide.",
            "chemical": "Apply Pyraclostrobin or Propiconazole 25 EC (1 ml/L) upon pustule formation.",
            "prevention": "Plant rust-tolerant hybrid seeds; sow early in the season to evade late-season spore peaks.",
        },
        "Gray_Leaf_Spot": {
            "organic": "Incorporate crop residues deeply; apply copper-based organic protectorants.",
            "chemical": "Spray Azoxystrobin + Difenoconazole combination fungicide (1 ml/L).",
            "prevention": "Practice 2-year crop rotation; avoid continuous no-till monoculture corn fields.",
        },
        "Healthy": {
            "organic": "Maintain optimal compost application and regular root-zone soil moisture.",
            "chemical": "No chemical intervention needed. Corn crop is flourishing.",
            "prevention": "Monitor for armyworm pests and maintain balanced nitrogen/zinc nutrition.",
        },
    },
    "mango": {
        "Alternaria": {
            "organic": "Spray copper oxychloride (2.5 g/L) or neem-based bio-formulation.",
            "chemical": "Foliar spray Mancozeb (2.5 g/L) or Iprodione (2 g/L) during flush emergence.",
            "prevention": "Prune criss-cross branches to reduce orchard humidity and improve sunlight.",
        },
        "Anthracnose": {
            "organic": "Apply 1% Bordeaux mixture before panicle flowering; post-harvest hot water fruit dip (52°C for 5 min).",
            "chemical": "Spray Carbendazim 50 WP (1 g/L) or Azoxystrobin 23 SC (1 ml/L) during blossom.",
            "prevention": "Prune out dead terminal twigs; spray copper fungicides after post-harvest pruning.",
        },
        "Black Mould Rot": {
            "organic": "Control scale insects and mealybugs whose honeydew secretions foster sooty mold.",
            "chemical": "Spray starch solution (20 g/L) which flakes off mould upon drying; spray systemic insecticide.",
            "prevention": "Wash trees with mild detergent solution; control sucking insects promptly.",
        },
        "Healthy": {
            "organic": "Maintain balanced compost, paclobutrazol (if applied by agronomist), and micronutrients.",
            "chemical": "No chemical treatment needed. Tree canopy exhibits healthy vigor.",
            "prevention": "Regular orchard hygiene, balanced drip irrigation, and post-harvest sanitation.",
        },
        "Stem and Rot": {
            "organic": "Paste cut stem ends with cow dung + copper oxychloride mixture after harvesting.",
            "chemical": "Apply Carbendazim (1 g/L) or Thiophanate Methyl (1.5 g/L) trunk drench.",
            "prevention": "Harvest mangoes with 1-2 cm pedicel attached; avoid dropping fruit onto hard soil.",
        },
        "Stem end Rot": {
            "organic": "Dip harvested fruits in hot water (52°C) for 5 minutes; avoid mechanical stem bruising.",
            "chemical": "Pre-harvest spray of Prochloraz (1 ml/L) or Azoxystrobin 15 days before harvest.",
            "prevention": "Keep harvesting crates sanitized; avoid packing fruit under rainy conditions.",
        },
    },
    "orange": {
        "blackspot": {
            "organic": "Apply copper hydroxide (2 g/L) at 2/3 petal fall and repeat 4-6 weeks later.",
            "chemical": "Foliar spray Pyraclostrobin or Kresoxim-methyl according to citrus spray schedule.",
            "prevention": "Mulch fallen orchard leaves with organic matter to speed up decomposition of spores.",
        },
        "canker": {
            "organic": "Prune cankered shoots during winter and spray 1% Bordeaux mixture or copper bactericide.",
            "chemical": "Spray Streptocycline (100 ppm) combined with Copper Oxychloride (2.5 g/L).",
            "prevention": "Install windbreaks around citrus orchard; control citrus leafminer to stop wound sites.",
        },
        "fresh": {
            "organic": "Maintain balanced zinc, iron, and manganese micronutrient foliar sprays.",
            "chemical": "No chemicals required. Citrus foliage is fresh and healthy.",
            "prevention": "Continue regular pest scouting for aphids, psyllids, and spider mites.",
        },
        "grenning": {
            "organic": "Inject or spray micronutrient cocktails (Zn, Fe, Mn) to support tree vigor; install yellow traps.",
            "chemical": "Control Asian Citrus Psyllid (Diaphorina citri) vectors using Imidacloprid or Dimethoate.",
            "prevention": "Plant only certified disease-free grafted saplings; rogue out severely infected trees.",
        },
    },
    "pigonpea": {
        "Healthy": {
            "organic": "Maintain balanced soil fertility and conserve native predatory wasps.",
            "chemical": "No chemicals required. Pigeon pea crop is vigorous and healthy.",
            "prevention": "Ensure ridge planting for rapid drainage during heavy monsoon showers.",
        },
        "Leaf_Spot": {
            "organic": "Spray neem seed kernel extract (NSKE 5%) or copper oxychloride (2.5 g/L).",
            "chemical": "Apply Mancozeb 75 WP (2 g/L) or Carbendazim (1 g/L) at initial spot detection.",
            "prevention": "Destroy previous crop residues; rotate pigeon pea with sorghum, pearl millet, or maize.",
        },
        "Leaf_webber": {
            "organic": "Handpick and destroy webbed leaf clusters; spray Bacillus thuringiensis (Bt) @ 1.5 g/L.",
            "chemical": "Foliar spray Chlorantraniliprole 18.5 SC (0.3 ml/L) or Indoxacarb 14.5 SC (0.5 ml/L).",
            "prevention": "Conserve predatory spider populations; install light traps to capture adult moths.",
        },
        "Sterilic_mosaic": {
            "organic": "Rogue out infected chlorotic bushes early; spray wettable sulfur (3 g/L) to suppress mites.",
            "chemical": "Spray Propargite 57 EC (2 ml/L) or Fenpyroximate 5 EC (1 ml/L) to control Aceria eriophyid mites.",
            "prevention": "Sow sterility mosaic resistant cultivars (e.g. BSMR 736, Asha); avoid ratooning.",
        },
    },
    "rice": {
        "BrownSpot": {
            "organic": "Seed treatment with Pseudomonas fluorescens (10 g/kg seed); apply balanced silicon and potassium.",
            "chemical": "Spray Propiconazole 25 EC (1 ml/L) or Mancozeb 75 WP (2 g/L) at boot-leaf stage.",
            "prevention": "Correct soil potassium and silicon deficiencies; avoid prolonged drought stress.",
        },
        "Healthy": {
            "organic": "Maintain optimal Azolla biofertilizer and alternate wetting and drying (AWD) water management.",
            "chemical": "No chemicals required. Rice foliage is healthy and emerald green.",
            "prevention": "Scout weekly for stem borers, leaf folders, and plant hoppers.",
        },
        "Hispa": {
            "organic": "Sweep nets to trap adult hispa beetles; clip and burn leaf tips before transplanting.",
            "chemical": "Spray Chlorpyrifos 20 EC (2 ml/L) or Quinalphos 25 EC (2 ml/L) when leaf damage exceeds 10%.",
            "prevention": "Avoid excessive nitrogen application which promotes succulent hispa-attracting foliage.",
        },
        "LeafBlast": {
            "organic": "Seed treatment and foliar spray with Pseudomonas fluorescens (5 g/L).",
            "chemical": "Apply Tricyclazole 75 WP (0.6 g/L) or Isoprothiolane 40 EC (1.5 ml/L).",
            "prevention": "Avoid split heavy urea applications; maintain water layer in paddy during blast-prone weather.",
        },
    },
    "watermelon": {
        "Anthracnose": {
            "organic": "Apply preventative bio-fungicide Bacillus subtilis or copper hydroxide (2 g/L).",
            "chemical": "Apply Chlorothalonil 75 WP (2 g/L) or Azoxystrobin (1 ml/L) at 7-10 day intervals.",
            "prevention": "Use certified anthracnose-free seed; avoid overhead irrigation that keeps vines wet.",
        },
        "Downy_Mildew": {
            "organic": "Spray potassium phosphonate (2 ml/L) or dilute neem oil emulsion on leaf undersides.",
            "chemical": "Apply Cymoxanil + Mancozeb (2 g/L) or Dimethomorph (1 g/L) during humid cloudy spells.",
            "prevention": "Provide wide plant spacing and drip irrigation; plant downy mildew-tolerant hybrids.",
        },
        "Healthy": {
            "organic": "Maintain organic straw mulch and balanced drip fertigation.",
            "chemical": "No chemicals needed. Watermelon foliage and vines are healthy.",
            "prevention": "Regular inspection under leaves for red spider mites and aphids.",
        },
        "Mosaic_Virus": {
            "organic": "Rogue out infected mosaic-patterned vines immediately; use reflective silver mulches to repel vectors.",
            "chemical": "Spray Acetamiprid 20 SP (0.2 g/L) or Imidacloprid (0.3 ml/L) to control aphid vectors.",
            "prevention": "Eradicate cucurbit weeds around field borders; disinfect pruning tools between plants.",
        },
    },
}

GENERIC_ADVISORY: Dict[str, Dict[str, str]] = {
    "fungal": {
        "organic": "Prune visibly affected leaves; apply copper-based fungicide or neem oil (0.5%) in morning hours.",
        "chemical": "Apply broad-spectrum systemic fungicide (e.g., Mancozeb or Azoxystrobin) following label guidelines.",
        "prevention": "Water only at the root base; space plants for airflow and sanitize cutting tools.",
    },
    "viral": {
        "organic": "Remove and dispose of severely mottled leaves; install insect traps to reduce vector populations.",
        "chemical": "Viruses cannot be cured chemically. Control insect vectors (aphids/whiteflies) using targeted insecticides.",
        "prevention": "Use certified clean seed stock; remove wild weed reservoirs near cultivation beds.",
    },
    "bacterial": {
        "organic": "Prune infected stems 10 cm below lesion; spray copper hydroxide or potassium bicarbonate.",
        "chemical": "Apply agricultural bactericide (e.g. Copper Oxychloride + Streptocycline) under agronomist guidance.",
        "prevention": "Never work in wet fields; sterilize shears in 70% alcohol between cuts.",
    },
    "healthy": {
        "organic": "Continue balanced organic soil amendment and compost tea application.",
        "chemical": "No treatment required. Plant tissues display normal physiological vigor.",
        "prevention": "Maintain regular watering schedule and scout weekly for early pathogen symptoms.",
    },
    "uncertain": {
        "organic": "Take a new close-up photo in bright, indirect natural sunlight. Capture the entire leaf with sharp focus.",
        "chemical": "Do not apply chemical sprays until the disease is conclusively diagnosed.",
        "prevention": "Inspect both top and underside of the leaf; isolate suspect plants if symptoms rapidly progress.",
    },
}


def get_treatment_advisory(
    crop_key: str,
    disease_name: str,
    is_healthy: bool,
    is_uncertain: bool,
) -> Dict[str, str]:
    """Return organic, chemical, and prevention recommendations for a predicted disease."""
    if is_uncertain:
        return GENERIC_ADVISORY["uncertain"]

    crop_dict = TREATMENT_ADVISORY.get(crop_key.lower().strip())
    if crop_dict:
        if disease_name in crop_dict:
            return crop_dict[disease_name]
        d_lower = disease_name.lower()
        for key, advice in crop_dict.items():
            if key.lower() == d_lower or key.lower() in d_lower or d_lower in key.lower():
                return advice

    d_lower = disease_name.lower()
    if is_healthy or "healthy" in d_lower or "fresh" in d_lower:
        return GENERIC_ADVISORY["healthy"]
    if any(word in d_lower for word in ["mosaic", "virus", "crinkle"]):
        return GENERIC_ADVISORY["viral"]
    if any(word in d_lower for word in ["bacterial", "canker"]):
        return GENERIC_ADVISORY["bacterial"]
    return GENERIC_ADVISORY["fungal"]
