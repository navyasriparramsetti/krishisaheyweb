"""Factual Indian agricultural references: Schemes, ICAR Soil/Fertilizer rules, and Mandi/MSP data."""

from __future__ import annotations

from typing import Any

import requests

GOV_SCHEMES: list[dict[str, str]] = [
    {
        "name": "PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)",
        "category": "Income Support",
        "benefit": "Rs 6,000 per year in three equal installments of Rs 2,000 via DBT",
        "eligibility": "Landholding farmer families subject to exclusion criteria",
        "how_to_apply": "Visit nearest CSC center or register at pmkisan.gov.in with Aadhaar and land records.",
        "portal": "https://pmkisan.gov.in",
    },
    {
        "name": "PMFBY (Pradhan Mantri Fasal Bima Yojana)",
        "category": "Crop Insurance",
        "benefit": "Comprehensive insurance cover against crop loss from natural calamities, pests, and diseases",
        "eligibility": "Farmers growing notified crops in notified areas (2% Kharif, 1.5% Rabi, 5% commercial/horticultural)",
        "how_to_apply": "Apply through pmfby.gov.in, nearest bank branch, PACS, or CSC before cut-off dates.",
        "portal": "https://pmfby.gov.in",
    },
    {
        "name": "Kisan Credit Card (KCC)",
        "category": "Credit & Finance",
        "benefit": "Short-term crop and allied credit at subsidized interest rates with prompt-repayment incentive",
        "eligibility": "Cultivators, tenant farmers, oral lessees, and SHGs/JLGs",
        "how_to_apply": "Submit application with land/crop details and KYC at participating public/cooperative/RRB bank.",
        "portal": "https://www.myscheme.gov.in",
    },
    {
        "name": "Soil Health Card Scheme",
        "category": "Soil & Inputs",
        "benefit": "Plot-level soil testing of 12 parameters (pH, EC, OC, N, P, K, S, Zn, Fe, Cu, Mn, B) with dosage advice",
        "eligibility": "All farmers across India via State Agriculture Departments and KVK labs",
        "how_to_apply": "Request sample collection through local Krishi Vigyan Kendra (KVK) or soilhealth.dac.gov.in.",
        "portal": "https://soilhealth.dac.gov.in",
    },
    {
        "name": "PMKSY (Per Drop More Crop)",
        "category": "Irrigation",
        "benefit": "Financial assistance for drip and sprinkler micro-irrigation systems",
        "eligibility": "Individual farmers and groups as per state agriculture/horticulture department guidelines",
        "how_to_apply": "Apply on state DBT agriculture portal or District Horticulture/Agriculture office.",
        "portal": "https://pmksy.gov.in",
    },
    {
        "name": "e-NAM (National Agriculture Market)",
        "category": "Market Access",
        "benefit": "Transparent electronic bidding across integrated APMC mandis for better price discovery",
        "eligibility": "Farmers registered with e-NAM integrated mandis",
        "how_to_apply": "Register online at enam.gov.in or at the APMC mandi gate with bank and Aadhaar details.",
        "portal": "https://enam.gov.in",
    },
    {
        "name": "PKVY (Paramparagat Krishi Vikas Yojana)",
        "category": "Organic Farming",
        "benefit": "Cluster-based support for organic inputs, certification (PGS-India), and marketing",
        "eligibility": "Farmer clusters of 20+ hectares or 50+ farmers per cluster guidelines",
        "how_to_apply": "Form or join a cluster through the District Agriculture Officer or pgsindia-ncof.gov.in.",
        "portal": "https://pgsindia-ncof.gov.in",
    },
]

# ICAR standard crop nutrient targets (kg per acre) and stage guidance
CROP_FERTILIZER_STANDARDS: dict[str, dict[str, Any]] = {
    "Wheat": {
        "n_kg_acre": 50,
        "p_kg_acre": 24,
        "k_kg_acre": 16,
        "stages": [
            ("Basal (at sowing)", "Apply 50% Nitrogen, 100% Phosphorus (DAP), and 100% Potash (MOP)."),
            ("Crown Root Initiation (21-25 DAS)", "Apply 25% Nitrogen (Urea) right after first light irrigation."),
            ("Flowering / Booting (55-65 DAS)", "Apply remaining Urea (~45 kg/acre total split per local soil test) if crop shows pale leaf vigor."),
        ],
    },
    "Rice (Paddy)": {
        "n_kg_acre": 48,
        "p_kg_acre": 20,
        "k_kg_acre": 16,
        "stages": [
            ("Basal (before transplanting)", "Apply 33% Nitrogen, 100% Phosphorus, and 100% Potash into puddled soil."),
            ("Active Tillering (21-25 DAT)", "Top-dress 33% Nitrogen after draining standing water briefly."),
            ("Panicle Initiation (42-48 DAT)", "Top-dress final 34% Nitrogen for grain filling."),
        ],
    },
    "Mustard": {
        "n_kg_acre": 32,
        "p_kg_acre": 16,
        "k_kg_acre": 8,
        "stages": [
            ("Basal (at sowing)", "Apply 50% Nitrogen, 100% Phosphorus, 100% Potash, plus Sulphur 8 kg/acre for oil content."),
            ("First Irrigation (30-35 DAS)", "Top-dress remaining 50% Nitrogen."),
            ("Pod Formation", "Monitor for aphids; apply neem oil 5 ml/L or officer-recommended spray only if threshold crossed."),
        ],
    },
    "Potato": {
        "n_kg_acre": 60,
        "p_kg_acre": 32,
        "k_kg_acre": 40,
        "stages": [
            ("Basal (at planting)", "Apply 50% Nitrogen, 100% Phosphorus, and 100% Potash in furrows."),
            ("Earthing-up (25-30 DAP)", "Top-dress remaining 50% Nitrogen along ridges prior to earthing-up."),
            ("Tuber Bulking (45+ DAP)", "Maintain even moisture; watch humid nights for late blight (Mancozeb 2 g/L at 7-day intervals)."),
        ],
    },
    "Brinjal": {
        "n_kg_acre": 40,
        "p_kg_acre": 20,
        "k_kg_acre": 20,
        "stages": [
            ("Basal (at transplanting)", "Incorporate FYM/compost with 33% Nitrogen, 100% Phosphorus, and 100% Potash."),
            ("Vegetative (25-30 DAT)", "Top-dress 33% Nitrogen and install pheromone traps for shoot/fruit borer."),
            ("Flowering & Fruiting", "Top-dress remaining Nitrogen in two light splits; harvest borer-affected shoots early."),
        ],
    },
    "Cotton": {
        "n_kg_acre": 40,
        "p_kg_acre": 20,
        "k_kg_acre": 20,
        "stages": [
            ("Basal (at sowing)", "Apply 25% Nitrogen, 100% Phosphorus, and 50% Potash."),
            ("Square Formation (35-45 DAS)", "Apply 50% Nitrogen and remaining 50% Potash."),
            ("Boll Development (65-75 DAS)", "Apply final 25% Nitrogen if soil moisture permits."),
        ],
    },
}

# Government of India MSP Reference Table (Rs per Quintal, Marketing Season 2024-25 / 2025-26)
MSP_REFERENCE: list[dict[str, Any]] = [
    {"commodity": "Wheat", "season": "Rabi 2025-26", "msp_rs_qtl": 2425, "source": "CACP / GoI Gazette"},
    {"commodity": "Mustard / Rapeseed", "season": "Rabi 2025-26", "msp_rs_qtl": 5950, "source": "CACP / GoI Gazette"},
    {"commodity": "Gram (Chana)", "season": "Rabi 2025-26", "msp_rs_qtl": 5650, "source": "CACP / GoI Gazette"},
    {"commodity": "Lentil (Masur)", "season": "Rabi 2025-26", "msp_rs_qtl": 6700, "source": "CACP / GoI Gazette"},
    {"commodity": "Barley", "season": "Rabi 2025-26", "msp_rs_qtl": 1980, "source": "CACP / GoI Gazette"},
    {"commodity": "Paddy (Common)", "season": "Kharif 2024-25", "msp_rs_qtl": 2300, "source": "CACP / GoI Gazette"},
    {"commodity": "Maize", "season": "Kharif 2024-25", "msp_rs_qtl": 2225, "source": "CACP / GoI Gazette"},
    {"commodity": "Tur / Arhar", "season": "Kharif 2024-25", "msp_rs_qtl": 7550, "source": "CACP / GoI Gazette"},
    {"commodity": "Soybean (Yellow)", "season": "Kharif 2024-25", "msp_rs_qtl": 4892, "source": "CACP / GoI Gazette"},
    {"commodity": "Cotton (Medium Staple)", "season": "Kharif 2024-25", "msp_rs_qtl": 7121, "source": "CACP / GoI Gazette"},
]


def evaluate_soil_metrics(
    ph: float, oc: float, n: float, p: float, k: float, ec: float
) -> list[dict[str, str]]:
    """Classify soil parameters against ICAR Soil Health Card thresholds."""
    results = []

    if ph < 6.0:
        ph_status, ph_note = "Acidic", "Consider agricultural lime per soil lab recommendation"
    elif ph <= 7.5:
        ph_status, ph_note = "Optimal", "Neutral range ideal for nutrient availability"
    elif ph <= 8.5:
        ph_status, ph_note = "Moderately Alkaline", "Incorporate organic matter or gypsum if sodic"
    else:
        ph_status, ph_note = "Strongly Alkaline", "Reclamation with gypsum and leaching advised"
    results.append({"parameter": "Soil pH", "value": f"{ph:.1f}", "status": ph_status, "guidance": ph_note})

    oc_status = "Low" if oc < 0.5 else ("Medium" if oc <= 0.75 else "High")
    results.append({
        "parameter": "Organic Carbon (%)",
        "value": f"{oc:.2f}%",
        "status": oc_status,
        "guidance": "Add FYM, vermicompost, or green manure" if oc_status == "Low" else "Maintain crop residue recycling",
    })

    n_status = "Low" if n < 280 else ("Medium" if n <= 560 else "High")
    results.append({
        "parameter": "Available Nitrogen (kg/ha)",
        "value": f"{n:.0f}",
        "status": n_status,
        "guidance": "Split nitrogen application across growth stages" if n_status != "High" else "Avoid excess urea to prevent lodging",
    })

    p_status = "Low" if p < 10 else ("Medium" if p <= 25 else "High")
    results.append({
        "parameter": "Available Phosphorus (kg/ha)",
        "value": f"{p:.1f}",
        "status": p_status,
        "guidance": "Apply basal DAP/SSP near root zone" if p_status == "Low" else "Standard maintenance basal dose",
    })

    k_status = "Low" if k < 108 else ("Medium" if k <= 280 else "High")
    results.append({
        "parameter": "Available Potassium (kg/ha)",
        "value": f"{k:.0f}",
        "status": k_status,
        "guidance": "Include MOP at sowing for stress resilience" if k_status == "Low" else "Adequate potassium reserve",
    })

    ec_status = "Normal" if ec <= 1.0 else ("Saline Caution" if ec <= 2.0 else "High Salinity")
    results.append({
        "parameter": "Electrical Conductivity (dS/m)",
        "value": f"{ec:.2f}",
        "status": ec_status,
        "guidance": "Safe for most field crops" if ec_status == "Normal" else "Prefer salt-tolerant varieties and improved drainage",
    })

    return results


def calculate_fertilizer_bags(crop: str, area_acres: float, n_status: str = "Medium", p_status: str = "Medium", k_status: str = "Medium") -> dict[str, Any]:
    """Calculate approximate Urea, DAP, and MOP quantities adjusted by soil status."""
    std = CROP_FERTILIZER_STANDARDS.get(crop, CROP_FERTILIZER_STANDARDS["Wheat"])
    mult = {"Low": 1.25, "Medium": 1.0, "High": 0.75}

    target_n = std["n_kg_acre"] * area_acres * mult.get(n_status, 1.0)
    target_p = std["p_kg_acre"] * area_acres * mult.get(p_status, 1.0)
    target_k = std["k_kg_acre"] * area_acres * mult.get(k_status, 1.0)

    # DAP (18% N, 46% P2O5) supplies P first, then remaining N comes from Urea (46% N)
    dap_kg = target_p / 0.46
    n_from_dap = dap_kg * 0.18
    remaining_n = max(0.0, target_n - n_from_dap)
    urea_kg = remaining_n / 0.46
    mop_kg = target_k / 0.60

    return {
        "urea_kg": round(urea_kg, 1),
        "dap_kg": round(dap_kg, 1),
        "mop_kg": round(mop_kg, 1),
        "urea_bags_45kg": round(urea_kg / 45.0, 2),
        "dap_bags_50kg": round(dap_kg / 50.0, 2),
        "mop_bags_50kg": round(mop_kg / 50.0, 2),
        "stages": std["stages"],
    }


def fetch_agmarknet_prices(api_key: str, state: str = "", commodity: str = "", limit: int = 20) -> tuple[list[dict[str, Any]], str]:
    """Fetch live daily mandi prices from data.gov.in Agmarknet API when user provides an API key."""
    if not api_key.strip():
        return [], "No data.gov.in API key provided."

    url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
    params: dict[str, Any] = {
        "api-key": api_key.strip(),
        "format": "json",
        "limit": limit,
    }
    if state.strip():
        params["filters[state]"] = state.strip()
    if commodity.strip():
        params["filters[commodity]"] = commodity.strip()

    try:
        resp = requests.get(url, params=params, timeout=12)
        resp.raise_for_status()
        payload = resp.json()
        records = payload.get("records", [])
        return records, ""
    except Exception as exc:
        return [], f"Agmarknet request failed: {exc}"
