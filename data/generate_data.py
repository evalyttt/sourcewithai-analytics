"""
Generate synthetic B2B product catalog and search queries.
Products include synonym-rich descriptions so semantic search has a genuine
advantage over keyword matching.
"""

import json
import random
import os

random.seed(42)

# ---------------------------------------------------------------------------
# Product templates with ALTERNATE phrasings (synonyms that differ from query
# keywords, so keyword search struggles but semantic search succeeds).
# ---------------------------------------------------------------------------

CATEGORIES = {
    "Packaging Materials": {
        "products": [
            {"type": "Corrugated Box", "alts": ["Fluted Carton", "Shipping Container", "Mailing Carton"]},
            {"type": "Poly Mailer", "alts": ["Plastic Shipping Envelope", "Courier Pouch"]},
            {"type": "Bubble Wrap Roll", "alts": ["Air Cushion Film", "Protective Cellular Sheet"]},
            {"type": "Kraft Paper Bag", "alts": ["Natural Fiber Sack", "Brown Paper Pouch"]},
            {"type": "Shrink Wrap Film", "alts": ["Heat-Seal Contour Film", "Thermoset Packaging Layer"]},
            {"type": "Packing Tape", "alts": ["Adhesive Sealing Strip", "Box Closure Tape"]},
            {"type": "Foam Insert", "alts": ["Cushioned Liner", "Shock-Absorbing Pad", "Protective Foam Tray"]},
            {"type": "Ziplock Bag", "alts": ["Resealable Pouch", "Press-Seal Bag"]},
            {"type": "Vacuum Seal Bag", "alts": ["Air-Removal Storage Pouch", "Compression Pack"]},
            {"type": "Padded Envelope", "alts": ["Cushioned Mailer", "Bubble-Lined Pouch"]},
        ],
        "materials": ["Kraft", "Recycled Cardboard", "LDPE", "HDPE", "Corrugated", "Biodegradable", "PVC-Free"],
        "attrs": ["custom printed", "heavy-duty", "moisture-resistant", "eco-friendly",
                  "food-grade", "anti-static", "tamper-evident", "resealable"],
    },
    "Electronics Components": {
        "products": [
            {"type": "LED Module", "alts": ["Light-Emitting Diode Array", "Solid-State Illumination Unit"]},
            {"type": "PCB Board", "alts": ["Printed Circuit Substrate", "Electronic Routing Board"]},
            {"type": "Capacitor Set", "alts": ["Energy Storage Component Kit", "Charge-Holding Device Pack"]},
            {"type": "Resistor Kit", "alts": ["Current-Limiting Component Set", "Impedance Element Pack"]},
            {"type": "Power Supply Unit", "alts": ["DC Converter Module", "Voltage Regulation Board"]},
            {"type": "USB Cable", "alts": ["Universal Serial Data Link", "Digital Interface Cord"]},
            {"type": "Battery Pack", "alts": ["Portable Energy Cell", "Rechargeable Power Module"]},
            {"type": "Cooling Fan", "alts": ["Thermal Management Blower", "Heat Dissipation Unit"]},
            {"type": "Heat Sink", "alts": ["Thermal Radiator", "Passive Cooling Block"]},
            {"type": "Relay Module", "alts": ["Electromagnetic Switching Unit", "Circuit Control Actuator"]},
        ],
        "materials": ["Aluminum", "Copper", "FR4", "ABS Plastic", "Silicon", "Ceramic"],
        "attrs": ["RoHS compliant", "industrial grade", "high efficiency", "waterproof",
                  "low noise", "compact", "programmable", "modular"],
    },
    "Textile & Fabric": {
        "products": [
            {"type": "Cotton Fabric Roll", "alts": ["Natural Fiber Textile Bolt", "Woven Cellulose Material"]},
            {"type": "Polyester Blend", "alts": ["Synthetic Fiber Mix", "PET-Based Textile"]},
            {"type": "Nylon Mesh", "alts": ["Polyamide Net Fabric", "Synthetic Open-Weave Textile"]},
            {"type": "Denim Fabric", "alts": ["Twill-Weave Cotton Textile", "Indigo-Dyed Woven Material"]},
            {"type": "Linen Roll", "alts": ["Flax Fiber Textile Bolt", "Natural Plant-Fiber Fabric"]},
            {"type": "Canvas Material", "alts": ["Heavy-Duty Plain Weave", "Industrial Grade Fabric"]},
            {"type": "Fleece Fabric", "alts": ["Brushed Knit Textile", "Soft Insulation Layer"]},
            {"type": "Spandex Blend", "alts": ["Elastane-Infused Textile", "Stretch Performance Fabric"]},
        ],
        "materials": ["100% Cotton", "Cotton-Poly Blend", "Nylon 66", "Organic Cotton",
                      "Recycled PET", "Bamboo Fiber"],
        "attrs": ["pre-shrunk", "wrinkle-free", "fire-retardant", "UV-resistant",
                  "breathable", "quick-dry", "anti-bacterial", "dye-ready"],
    },
    "Industrial Tools": {
        "products": [
            {"type": "Drill Bit Set", "alts": ["Rotary Cutting Tool Kit", "Boring Tool Assortment"]},
            {"type": "Wrench Kit", "alts": ["Fastener Turning Tool Set", "Torque Application Kit"]},
            {"type": "Cutting Blade", "alts": ["Precision Severing Disc", "Industrial Shearing Edge"]},
            {"type": "Grinding Disc", "alts": ["Abrasive Finishing Wheel", "Surface Refinement Disc"]},
            {"type": "Safety Helmet", "alts": ["Head Protection Gear", "Industrial Cranial Shield"]},
            {"type": "Work Gloves", "alts": ["Hand Protection Wear", "Industrial Grip Mitts"]},
            {"type": "Socket Set", "alts": ["Drive Fitting Assortment", "Mechanical Fastener Kit"]},
            {"type": "Welding Rod", "alts": ["Fusion Electrode", "Metal Joining Filler"]},
            {"type": "Air Compressor", "alts": ["Pneumatic Pressure Unit", "Compressed Air Generator"]},
            {"type": "Hydraulic Jack", "alts": ["Fluid-Powered Lifter", "Mechanical Elevation Device"]},
        ],
        "materials": ["Carbon Steel", "Stainless Steel", "Tungsten Carbide",
                      "Chrome Vanadium", "HSS", "Titanium Coated"],
        "attrs": ["ergonomic grip", "anti-slip", "precision-machined", "heavy-duty",
                  "corrosion-resistant", "impact-rated", "metric", "SAE standard"],
    },
    "Office Supplies": {
        "products": [
            {"type": "A4 Copy Paper", "alts": ["Standard Print Stock", "Letter-Size Document Sheets"]},
            {"type": "Notebook", "alts": ["Bound Writing Pad", "Spiral Journal"]},
            {"type": "Ballpoint Pen Set", "alts": ["Ink Writing Instrument Collection", "Roller Tip Pen Kit"]},
            {"type": "Desk Organizer", "alts": ["Desktop Storage Caddy", "Workspace Arrangement Tray"]},
            {"type": "File Folder", "alts": ["Document Sleeve", "Paper Organization Jacket"]},
            {"type": "Whiteboard", "alts": ["Dry-Erase Display Panel", "Erasable Presentation Surface"]},
            {"type": "Label Printer", "alts": ["Tag Marking Device", "Adhesive Label Maker"]},
            {"type": "Desk Lamp", "alts": ["Task Illumination Fixture", "Workspace Lighting Unit"]},
        ],
        "materials": ["Recycled Paper", "Plastic", "Metal", "Bamboo", "Acrylic"],
        "attrs": ["bulk pack", "refillable", "archival quality", "magnetic",
                  "stackable", "portable", "wireless", "adjustable"],
    },
    "Beauty & Personal Care": {
        "products": [
            {"type": "Face Cream Jar", "alts": ["Skincare Container", "Cosmetic Paste Vessel"]},
            {"type": "Shampoo Bottle", "alts": ["Hair Cleanser Dispenser", "Liquid Haircare Container"]},
            {"type": "Spray Bottle", "alts": ["Mist Dispenser", "Atomizer Container"]},
            {"type": "Essential Oil Bottle", "alts": ["Aromatherapy Vial", "Concentrated Extract Vessel"]},
            {"type": "Lotion Pump Bottle", "alts": ["Moisturizer Dispenser", "Press-Top Skincare Container"]},
            {"type": "Makeup Brush Set", "alts": ["Cosmetic Applicator Kit", "Beauty Tool Collection"]},
            {"type": "Cosmetic Bag", "alts": ["Beauty Organizer Pouch", "Makeup Carrying Case"]},
        ],
        "materials": ["Glass", "PET Plastic", "Aluminum", "Bamboo", "Silicone"],
        "attrs": ["BPA-free", "travel-size", "refillable", "UV-coated",
                  "leak-proof", "frosted finish", "matte black", "amber tinted"],
    },
    "Home & Kitchen": {
        "products": [
            {"type": "Stainless Steel Pot", "alts": ["Metallic Cooking Vessel", "Corrosion-Proof Stockpot"]},
            {"type": "Ceramic Bowl Set", "alts": ["Fired Clay Dinnerware Collection", "Glazed Tableware Set"]},
            {"type": "Glass Storage Container", "alts": ["Transparent Preservation Jar", "See-Through Food Keeper"]},
            {"type": "Bamboo Cutting Board", "alts": ["Natural Chopping Surface", "Eco-Wood Preparation Board"]},
            {"type": "Cast Iron Skillet", "alts": ["Heavy Searing Pan", "Traditional Frying Surface"]},
            {"type": "Water Bottle", "alts": ["Hydration Flask", "Portable Beverage Container"]},
            {"type": "Lunch Box", "alts": ["Meal Carrier", "Insulated Food Transport Case"]},
            {"type": "Silicone Spatula", "alts": ["Flexible Kitchen Scraper", "Heat-Resistant Mixing Tool"]},
        ],
        "materials": ["Stainless Steel", "Ceramic", "Borosilicate Glass", "Bamboo",
                      "Cast Iron", "Silicone"],
        "attrs": ["dishwasher-safe", "non-stick", "heat-resistant", "stackable",
                  "BPA-free", "microwave-safe", "hand-finished", "airtight"],
    },
    "Automotive Parts": {
        "products": [
            {"type": "Oil Filter", "alts": ["Engine Lubricant Strainer", "Fluid Purification Element"]},
            {"type": "Brake Pad Set", "alts": ["Friction Stopping Component", "Deceleration Lining Kit"]},
            {"type": "Spark Plug", "alts": ["Ignition Electrode", "Combustion Initiator"]},
            {"type": "Wiper Blade", "alts": ["Windshield Clearing Strip", "Rain Deflection Arm"]},
            {"type": "LED Headlight", "alts": ["Solid-State Forward Lamp", "High-Intensity Driving Light"]},
            {"type": "Floor Mat Set", "alts": ["Interior Carpet Protection Kit", "Vehicle Base Liner"]},
            {"type": "Seat Cover Set", "alts": ["Upholstery Protection Layer", "Interior Fabric Shield"]},
            {"type": "Dash Camera", "alts": ["Dashboard Recording Unit", "In-Vehicle Video Monitor"]},
        ],
        "materials": ["OEM Grade", "Ceramic", "Carbon Fiber", "Rubber", "Leather", "ABS"],
        "attrs": ["universal fit", "OE replacement", "high-performance", "waterproof",
                  "noise-free", "long-life", "easy install", "low-dust"],
    },
}

SUPPLIERS = [f"Supplier_{i:03d}" for i in range(1, 81)]
MOQ_OPTIONS = [50, 100, 200, 500, 1000, 2000, 5000]

products = []
pid = 1
for category, specs in CATEGORIES.items():
    for prod_template in specs["products"]:
        n_variants = random.randint(5, 8)
        for v in range(n_variants):
            material = random.choice(specs["materials"])
            attrs = random.sample(specs["attrs"], k=random.randint(1, 3))

            # Half use canonical name, half use synonym alt name
            if v < n_variants // 2:
                base_name = prod_template["type"]
            else:
                base_name = random.choice(prod_template["alts"])

            title = f"{material} {base_name}"
            if random.random() > 0.5:
                title = f"{attrs[0].title()} {title}"

            desc_parts = []
            if random.random() > 0.4:
                desc_parts.append(f"High-quality {prod_template['type'].lower()} made from {material.lower()}.")
            else:
                alt = random.choice(prod_template["alts"])
                desc_parts.append(f"Premium {alt.lower()} crafted from {material.lower()}.")
            desc_parts.append(f"Features: {', '.join(attrs)}.")
            desc_parts.append(f"Ideal for {category.lower()} applications.")

            products.append({
                "id": f"P{pid:04d}",
                "title": title,
                "category": category,
                "product_type": prod_template["type"],
                "description": " ".join(desc_parts),
                "material": material,
                "attributes": attrs,
                "supplier": random.choice(SUPPLIERS),
                "moq": random.choice(MOQ_OPTIONS),
                "price_range": f"${round(random.uniform(0.5, 150), 2)} - ${round(random.uniform(150, 500), 2)}"
            })
            pid += 1

random.shuffle(products)
print(f"Generated {len(products)} products across {len(CATEGORIES)} categories")

# ---------------------------------------------------------------------------
# Search queries with TYPE-BASED relevance labels
# ---------------------------------------------------------------------------

QUERY_DEFS = [
    # --- Packaging Materials ---
    {"q": "custom printed shipping boxes", "type": "specific", "cat": "Packaging Materials",
     "rel_types": ["Corrugated Box"], "rel_attrs": ["custom printed"]},
    {"q": "eco friendly packaging materials", "type": "broad", "cat": "Packaging Materials",
     "rel_types": ["Corrugated Box", "Kraft Paper Bag", "Poly Mailer", "Padded Envelope"],
     "rel_attrs": ["eco-friendly"], "rel_mats": ["Biodegradable", "Recycled Cardboard"]},
    {"q": "bubble wrap wholesale", "type": "transactional", "cat": "Packaging Materials",
     "rel_types": ["Bubble Wrap Roll", "Foam Insert", "Padded Envelope"]},
    {"q": "biodegradable mailer bags", "type": "specific", "cat": "Packaging Materials",
     "rel_types": ["Poly Mailer", "Padded Envelope"], "rel_mats": ["Biodegradable"]},
    {"q": "kraft paper bags bulk", "type": "transactional", "cat": "Packaging Materials",
     "rel_types": ["Kraft Paper Bag"], "rel_mats": ["Kraft"]},
    {"q": "food safe packaging material", "type": "specific", "cat": "Packaging Materials",
     "rel_types": ["Ziplock Bag", "Vacuum Seal Bag", "Shrink Wrap Film"], "rel_attrs": ["food-grade"]},
    {"q": "shrink wrap for pallets", "type": "specific", "cat": "Packaging Materials",
     "rel_types": ["Shrink Wrap Film"]},
    {"q": "cheap shipping boxes", "type": "broad", "cat": "Packaging Materials",
     "rel_types": ["Corrugated Box", "Poly Mailer", "Padded Envelope"]},
    {"q": "recycled cardboard packaging", "type": "specific", "cat": "Packaging Materials",
     "rel_types": ["Corrugated Box", "Kraft Paper Bag"], "rel_mats": ["Recycled Cardboard", "Kraft"]},
    {"q": "tamper proof seal bags", "type": "specific", "cat": "Packaging Materials",
     "rel_types": ["Ziplock Bag", "Vacuum Seal Bag"], "rel_attrs": ["tamper-evident"]},
    {"q": "waterproof packing material", "type": "broad", "cat": "Packaging Materials",
     "rel_types": ["Bubble Wrap Roll", "Shrink Wrap Film", "Vacuum Seal Bag"], "rel_attrs": ["moisture-resistant"]},
    {"q": "heavy duty corrugated box", "type": "specific", "cat": "Packaging Materials",
     "rel_types": ["Corrugated Box"], "rel_attrs": ["heavy-duty"]},
    {"q": "protective packaging for electronics", "type": "specific", "cat": "Packaging Materials",
     "rel_types": ["Bubble Wrap Roll", "Foam Insert", "Padded Envelope"], "rel_attrs": ["anti-static"]},
    {"q": "vacuum seal bags food storage", "type": "specific", "cat": "Packaging Materials",
     "rel_types": ["Vacuum Seal Bag"], "rel_attrs": ["food-grade"]},
    {"q": "adhesive tape for boxes", "type": "specific", "cat": "Packaging Materials",
     "rel_types": ["Packing Tape"]},
    {"q": "I need something to ship fragile items", "type": "vague", "cat": "Packaging Materials",
     "rel_types": ["Bubble Wrap Roll", "Foam Insert", "Padded Envelope"]},
    {"q": "packaging that protects from drops", "type": "vague", "cat": "Packaging Materials",
     "rel_types": ["Bubble Wrap Roll", "Foam Insert", "Padded Envelope"]},
    {"q": "corrugted boxes", "type": "typo", "cat": "Packaging Materials", "rel_types": ["Corrugated Box"]},
    {"q": "mailer poly bags", "type": "typo", "cat": "Packaging Materials", "rel_types": ["Poly Mailer"]},
    {"q": "padded envalopes", "type": "typo", "cat": "Packaging Materials", "rel_types": ["Padded Envelope"]},

    # --- Electronics ---
    {"q": "LED strip lights wholesale", "type": "transactional", "cat": "Electronics Components",
     "rel_types": ["LED Module"]},
    {"q": "PCB prototype board", "type": "specific", "cat": "Electronics Components",
     "rel_types": ["PCB Board"]},
    {"q": "12V power supply unit", "type": "specific", "cat": "Electronics Components",
     "rel_types": ["Power Supply Unit"]},
    {"q": "waterproof connector for outdoor", "type": "specific", "cat": "Electronics Components",
     "rel_types": ["Relay Module", "Power Supply Unit"], "rel_attrs": ["waterproof"]},
    {"q": "USB-C cable bulk order", "type": "transactional", "cat": "Electronics Components",
     "rel_types": ["USB Cable"]},
    {"q": "capacitor 100uF", "type": "specific", "cat": "Electronics Components",
     "rel_types": ["Capacitor Set"]},
    {"q": "RoHS compliant components", "type": "broad", "cat": "Electronics Components",
     "rel_attrs": ["RoHS compliant"]},
    {"q": "industrial relay module", "type": "specific", "cat": "Electronics Components",
     "rel_types": ["Relay Module"], "rel_attrs": ["industrial grade"]},
    {"q": "cooling fan 120mm", "type": "specific", "cat": "Electronics Components",
     "rel_types": ["Cooling Fan"]},
    {"q": "heat sink for raspberry pi", "type": "specific", "cat": "Electronics Components",
     "rel_types": ["Heat Sink", "Cooling Fan"]},
    {"q": "battery pack 18650", "type": "specific", "cat": "Electronics Components",
     "rel_types": ["Battery Pack"]},
    {"q": "low noise power supply", "type": "specific", "cat": "Electronics Components",
     "rel_types": ["Power Supply Unit"], "rel_attrs": ["low noise"]},
    {"q": "electronic parts supplier", "type": "broad", "cat": "Electronics Components",
     "rel_types": ["LED Module", "PCB Board", "Capacitor Set", "Resistor Kit", "Power Supply Unit"]},
    {"q": "small motor for project", "type": "vague", "cat": "Electronics Components",
     "rel_types": ["Battery Pack", "Power Supply Unit", "Relay Module"]},
    {"q": "that chip thing for Arduino", "type": "vague", "cat": "Electronics Components",
     "rel_types": ["PCB Board", "Relay Module", "Resistor Kit"]},
    {"q": "resitor 10k ohm", "type": "typo", "cat": "Electronics Components", "rel_types": ["Resistor Kit"]},
    {"q": "capicator set", "type": "typo", "cat": "Electronics Components", "rel_types": ["Capacitor Set"]},
    {"q": "batery pack rechargeable", "type": "typo", "cat": "Electronics Components", "rel_types": ["Battery Pack"]},

    # --- Textile ---
    {"q": "organic cotton fabric wholesale", "type": "transactional", "cat": "Textile & Fabric",
     "rel_types": ["Cotton Fabric Roll"], "rel_mats": ["Organic Cotton"]},
    {"q": "waterproof nylon fabric", "type": "specific", "cat": "Textile & Fabric",
     "rel_types": ["Nylon Mesh"], "rel_attrs": ["UV-resistant"]},
    {"q": "stretchy fabric for sportswear", "type": "broad", "cat": "Textile & Fabric",
     "rel_types": ["Spandex Blend", "Polyester Blend", "Nylon Mesh"], "rel_attrs": ["breathable", "quick-dry"]},
    {"q": "fire retardant curtain fabric", "type": "specific", "cat": "Textile & Fabric",
     "rel_types": ["Polyester Blend", "Canvas Material"], "rel_attrs": ["fire-retardant"]},
    {"q": "denim fabric by the yard", "type": "transactional", "cat": "Textile & Fabric",
     "rel_types": ["Denim Fabric"]},
    {"q": "recycled polyester material", "type": "specific", "cat": "Textile & Fabric",
     "rel_types": ["Polyester Blend"], "rel_mats": ["Recycled PET"]},
    {"q": "breathable fabric summer clothing", "type": "broad", "cat": "Textile & Fabric",
     "rel_types": ["Cotton Fabric Roll", "Linen Roll"], "rel_attrs": ["breathable"]},
    {"q": "heavy duty canvas for bags", "type": "specific", "cat": "Textile & Fabric",
     "rel_types": ["Canvas Material"]},
    {"q": "quick dry athletic material", "type": "specific", "cat": "Textile & Fabric",
     "rel_types": ["Polyester Blend", "Nylon Mesh", "Spandex Blend"], "rel_attrs": ["quick-dry"]},
    {"q": "fabric for making baby clothes", "type": "vague", "cat": "Textile & Fabric",
     "rel_types": ["Cotton Fabric Roll", "Fleece Fabric"], "rel_mats": ["Organic Cotton", "Bamboo Fiber"]},
    {"q": "soft warm material for blankets", "type": "vague", "cat": "Textile & Fabric",
     "rel_types": ["Fleece Fabric", "Cotton Fabric Roll"]},
    {"q": "cottton fabric roll", "type": "typo", "cat": "Textile & Fabric", "rel_types": ["Cotton Fabric Roll"]},
    {"q": "poliester blend", "type": "typo", "cat": "Textile & Fabric", "rel_types": ["Polyester Blend"]},
    {"q": "linnen fabric natural", "type": "typo", "cat": "Textile & Fabric", "rel_types": ["Linen Roll"]},

    # --- Industrial Tools ---
    {"q": "tungsten carbide drill bits", "type": "specific", "cat": "Industrial Tools",
     "rel_types": ["Drill Bit Set"], "rel_mats": ["Tungsten Carbide"]},
    {"q": "safety equipment wholesale", "type": "transactional", "cat": "Industrial Tools",
     "rel_types": ["Safety Helmet", "Work Gloves"]},
    {"q": "precision torque wrench", "type": "specific", "cat": "Industrial Tools",
     "rel_types": ["Wrench Kit", "Socket Set"], "rel_attrs": ["precision-machined"]},
    {"q": "welding supplies rod electrode", "type": "specific", "cat": "Industrial Tools",
     "rel_types": ["Welding Rod"]},
    {"q": "hydraulic jack 10 ton", "type": "specific", "cat": "Industrial Tools",
     "rel_types": ["Hydraulic Jack"]},
    {"q": "cut resistant work gloves", "type": "specific", "cat": "Industrial Tools",
     "rel_types": ["Work Gloves"]},
    {"q": "grinding disc 4.5 inch", "type": "specific", "cat": "Industrial Tools",
     "rel_types": ["Grinding Disc", "Cutting Blade"]},
    {"q": "industrial air compressor", "type": "specific", "cat": "Industrial Tools",
     "rel_types": ["Air Compressor"], "rel_attrs": ["industrial grade"]},
    {"q": "ergonomic hand tools for workshop", "type": "broad", "cat": "Industrial Tools",
     "rel_types": ["Wrench Kit", "Socket Set", "Drill Bit Set"], "rel_attrs": ["ergonomic grip"]},
    {"q": "something to cut metal sheets", "type": "vague", "cat": "Industrial Tools",
     "rel_types": ["Cutting Blade", "Grinding Disc"]},
    {"q": "tools for construction site safety", "type": "vague", "cat": "Industrial Tools",
     "rel_types": ["Safety Helmet", "Work Gloves"]},
    {"q": "measurring tape", "type": "typo", "cat": "Industrial Tools", "rel_types": ["Wrench Kit", "Socket Set"]},
    {"q": "weldding rod stainless", "type": "typo", "cat": "Industrial Tools",
     "rel_types": ["Welding Rod"], "rel_mats": ["Stainless Steel"]},

    # --- Office Supplies ---
    {"q": "A4 paper bulk order", "type": "transactional", "cat": "Office Supplies",
     "rel_types": ["A4 Copy Paper"]},
    {"q": "magnetic whiteboard wall mount", "type": "specific", "cat": "Office Supplies",
     "rel_types": ["Whiteboard"], "rel_attrs": ["magnetic"]},
    {"q": "bamboo desk organizer", "type": "specific", "cat": "Office Supplies",
     "rel_types": ["Desk Organizer"], "rel_mats": ["Bamboo"]},
    {"q": "refillable ballpoint pen premium", "type": "specific", "cat": "Office Supplies",
     "rel_types": ["Ballpoint Pen Set"], "rel_attrs": ["refillable"]},
    {"q": "file folders hanging type", "type": "specific", "cat": "Office Supplies",
     "rel_types": ["File Folder"]},
    {"q": "wireless LED desk lamp", "type": "specific", "cat": "Office Supplies",
     "rel_types": ["Desk Lamp"], "rel_attrs": ["wireless"]},
    {"q": "label maker printer", "type": "specific", "cat": "Office Supplies",
     "rel_types": ["Label Printer"]},
    {"q": "office supplies wholesale bulk", "type": "broad", "cat": "Office Supplies",
     "rel_types": ["A4 Copy Paper", "Ballpoint Pen Set", "Notebook", "File Folder"]},
    {"q": "something to organize my desk", "type": "vague", "cat": "Office Supplies",
     "rel_types": ["Desk Organizer", "File Folder"]},
    {"q": "I need writing supplies for the team", "type": "vague", "cat": "Office Supplies",
     "rel_types": ["Ballpoint Pen Set", "Notebook", "A4 Copy Paper"]},
    {"q": "whtieboard dry erase", "type": "typo", "cat": "Office Supplies", "rel_types": ["Whiteboard"]},
    {"q": "notbook spiral bound", "type": "typo", "cat": "Office Supplies", "rel_types": ["Notebook"]},

    # --- Beauty ---
    {"q": "glass dropper bottles amber", "type": "specific", "cat": "Beauty & Personal Care",
     "rel_types": ["Essential Oil Bottle"], "rel_attrs": ["amber tinted"]},
    {"q": "cosmetic packaging wholesale", "type": "transactional", "cat": "Beauty & Personal Care",
     "rel_types": ["Face Cream Jar", "Shampoo Bottle", "Spray Bottle", "Lotion Pump Bottle"]},
    {"q": "travel size containers BPA free", "type": "specific", "cat": "Beauty & Personal Care",
     "rel_types": ["Spray Bottle", "Shampoo Bottle", "Lotion Pump Bottle"],
     "rel_attrs": ["travel-size", "BPA-free"]},
    {"q": "frosted glass cream jar", "type": "specific", "cat": "Beauty & Personal Care",
     "rel_types": ["Face Cream Jar"], "rel_attrs": ["frosted finish"]},
    {"q": "pump bottle 500ml lotion", "type": "specific", "cat": "Beauty & Personal Care",
     "rel_types": ["Lotion Pump Bottle", "Shampoo Bottle"]},
    {"q": "eco friendly cosmetic packaging", "type": "broad", "cat": "Beauty & Personal Care",
     "rel_types": ["Face Cream Jar", "Spray Bottle", "Essential Oil Bottle"], "rel_mats": ["Bamboo", "Glass"]},
    {"q": "makeup brush set private label", "type": "specific", "cat": "Beauty & Personal Care",
     "rel_types": ["Makeup Brush Set"]},
    {"q": "pretty bottles for my products", "type": "vague", "cat": "Beauty & Personal Care",
     "rel_types": ["Essential Oil Bottle", "Spray Bottle", "Lotion Pump Bottle", "Shampoo Bottle"]},
    {"q": "container for face lotion", "type": "vague", "cat": "Beauty & Personal Care",
     "rel_types": ["Face Cream Jar", "Lotion Pump Bottle"]},
    {"q": "cossmetic bag travel", "type": "typo", "cat": "Beauty & Personal Care", "rel_types": ["Cosmetic Bag"]},
    {"q": "shampoo bottl refillable", "type": "typo", "cat": "Beauty & Personal Care",
     "rel_types": ["Shampoo Bottle"], "rel_attrs": ["refillable"]},

    # --- Home & Kitchen ---
    {"q": "stainless steel water bottle insulated", "type": "specific", "cat": "Home & Kitchen",
     "rel_types": ["Water Bottle"], "rel_mats": ["Stainless Steel"]},
    {"q": "ceramic dinnerware set", "type": "specific", "cat": "Home & Kitchen",
     "rel_types": ["Ceramic Bowl Set"], "rel_mats": ["Ceramic"]},
    {"q": "glass food container airtight", "type": "specific", "cat": "Home & Kitchen",
     "rel_types": ["Glass Storage Container"], "rel_attrs": ["airtight"]},
    {"q": "bamboo kitchen utensils eco", "type": "specific", "cat": "Home & Kitchen",
     "rel_types": ["Bamboo Cutting Board", "Silicone Spatula"], "rel_mats": ["Bamboo"]},
    {"q": "cast iron skillet pre-seasoned", "type": "specific", "cat": "Home & Kitchen",
     "rel_types": ["Cast Iron Skillet"], "rel_mats": ["Cast Iron"]},
    {"q": "insulated lunch box kids", "type": "specific", "cat": "Home & Kitchen",
     "rel_types": ["Lunch Box"]},
    {"q": "dishwasher safe cookware", "type": "broad", "cat": "Home & Kitchen",
     "rel_types": ["Stainless Steel Pot", "Ceramic Bowl Set", "Silicone Spatula"],
     "rel_attrs": ["dishwasher-safe"]},
    {"q": "non stick cooking pan set", "type": "broad", "cat": "Home & Kitchen",
     "rel_types": ["Cast Iron Skillet", "Stainless Steel Pot"], "rel_attrs": ["non-stick"]},
    {"q": "something to store leftover food", "type": "vague", "cat": "Home & Kitchen",
     "rel_types": ["Glass Storage Container", "Lunch Box"]},
    {"q": "pot for cooking soup", "type": "vague", "cat": "Home & Kitchen",
     "rel_types": ["Stainless Steel Pot", "Cast Iron Skillet"]},
    {"q": "cutting bord bamboo", "type": "typo", "cat": "Home & Kitchen", "rel_types": ["Bamboo Cutting Board"]},
    {"q": "waterbottle stainless", "type": "typo", "cat": "Home & Kitchen", "rel_types": ["Water Bottle"]},

    # --- Automotive ---
    {"q": "ceramic brake pads low dust", "type": "specific", "cat": "Automotive Parts",
     "rel_types": ["Brake Pad Set"], "rel_attrs": ["low-dust"]},
    {"q": "universal car floor mats rubber", "type": "specific", "cat": "Automotive Parts",
     "rel_types": ["Floor Mat Set"], "rel_attrs": ["universal fit"]},
    {"q": "LED headlight bulb H11", "type": "specific", "cat": "Automotive Parts",
     "rel_types": ["LED Headlight"]},
    {"q": "dash cam 4K front and rear", "type": "specific", "cat": "Automotive Parts",
     "rel_types": ["Dash Camera"]},
    {"q": "leather car seat covers universal", "type": "specific", "cat": "Automotive Parts",
     "rel_types": ["Seat Cover Set"], "rel_mats": ["Leather"]},
    {"q": "oil filter for Toyota Camry", "type": "specific", "cat": "Automotive Parts",
     "rel_types": ["Oil Filter"]},
    {"q": "iridium spark plugs long life", "type": "specific", "cat": "Automotive Parts",
     "rel_types": ["Spark Plug"], "rel_attrs": ["long-life"]},
    {"q": "wiper blade 24 inch", "type": "specific", "cat": "Automotive Parts",
     "rel_types": ["Wiper Blade"]},
    {"q": "automotive parts wholesale", "type": "transactional", "cat": "Automotive Parts",
     "rel_types": ["Oil Filter", "Brake Pad Set", "Spark Plug", "Wiper Blade", "LED Headlight"]},
    {"q": "something for my car brakes squeaking", "type": "vague", "cat": "Automotive Parts",
     "rel_types": ["Brake Pad Set"]},
    {"q": "car accessories interior", "type": "vague", "cat": "Automotive Parts",
     "rel_types": ["Floor Mat Set", "Seat Cover Set", "Dash Camera"]},
    {"q": "break pads ceramic", "type": "typo", "cat": "Automotive Parts", "rel_types": ["Brake Pad Set"]},
    {"q": "stearing wheel cover leather", "type": "typo", "cat": "Automotive Parts", "rel_types": ["Seat Cover Set"]},
    {"q": "headlite LED bright", "type": "typo", "cat": "Automotive Parts", "rel_types": ["LED Headlight"]},
]

queries = []
for qid_i, qdef in enumerate(QUERY_DEFS, 1):
    cat = qdef["cat"]
    rel_types = set(qdef.get("rel_types", []))
    rel_attrs = set(qdef.get("rel_attrs", []))
    rel_mats = set(qdef.get("rel_mats", []))

    relevant_ids = []
    for p in products:
        if p["category"] != cat:
            continue
        type_match = p["product_type"] in rel_types
        attr_match = bool(rel_attrs & set(p["attributes"]))
        mat_match = p["material"] in rel_mats if rel_mats else False
        if type_match or attr_match or mat_match:
            relevant_ids.append(p["id"])

    if len(relevant_ids) > 20:
        relevant_ids = random.sample(relevant_ids, 20)

    queries.append({
        "id": f"Q{qid_i:03d}",
        "query": qdef["q"],
        "category": cat,
        "type": qdef["type"],
        "relevant_product_ids": relevant_ids,
    })

random.shuffle(queries)

type_counts = {}
for q in queries:
    type_counts[q["type"]] = type_counts.get(q["type"], 0) + 1

print(f"Generated {len(queries)} queries across {len(CATEGORIES)} categories")
print(f"Query types: {type_counts}")
print(f"Avg relevant products per query: {sum(len(q['relevant_product_ids']) for q in queries)/len(queries):.1f}")

data_dir = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(data_dir, "product_catalog.json"), "w") as f:
    json.dump(products, f, indent=2, ensure_ascii=False)
with open(os.path.join(data_dir, "search_queries.json"), "w") as f:
    json.dump(queries, f, indent=2, ensure_ascii=False)
print("Saved product_catalog.json and search_queries.json")
