#!/usr/bin/env python3
"""Build the product pages (cement, TMT rod, gitti and sand, GI sheet, MS pipes) in English and Nepali.

Run from the repo root, after tools/build_nepali.py:  python3 tools/build_product_pages.py
The header, footer and <head> are taken from legal.html and ne/legal.html, so a change there reaches
these pages the next time this runs. Edit the words in PAGES below, never in the generated files.
"""
import html, json, math, re
from urllib.parse import quote

BASE = "https://www.dharamrajcartel.com.np"
PHONE = "9779845656595"
STEEL = 7850  # kg per cubic metre


def rod_rows(per_m, per_rod):
    rows = []
    for d in (8, 10, 12, 16, 20, 25, 32):
        kg = math.pi / 4 * (d / 1000) ** 2 * STEEL
        rows.append([f"{d} mm", f"{kg:.3f} {per_m}", f"{kg * 12:.2f} {per_rod}"])
    return rows


def sheet_rows():
    rows = []
    for t in (0.35, 0.40, 0.45, 0.50, 0.60, 0.80):
        kg = t / 1000 * STEEL
        rows.append([f"{t:.2f} mm", f"{kg:.2f} kg", f"{kg * 0.3048 ** 2 * 100:.1f} kg"])
    return rows


SQ = 2 * 2 * (40 + 40 - 4) * STEEL / 1e6
RD = math.pi * 3.2 * (48.3 - 3.2) * STEEL / 1e6
AN = 5 * (50 + 50 - 5) * STEEL / 1e6
FL = 50 * 6 * STEEL / 1e6

PAGES = {
    "cement": {
        "en": {
            "name": "Cement",
            "title": "Cement supplier in Nepal: OPC, PPC and PSC | Dharamraj Cartel",
            "desc": "OPC, PPC and PSC cement supplied wholesale across Nepal. See which cement suits slabs, plaster and foundations, what to check on the bag, and ask for a price.",
            "h1": "Cement: OPC, PPC and PSC",
            "lead": "Wholesale cement for builders, contractors and shops, anywhere in Nepal. Tell us the type, the number of bags and your site, and we will quote.",
            "wa": "Namaste Dharamraj Cartel, I need cement.\nType (OPC / PPC / PSC): \nBags: \nSite location: ",
            "table_h": "Which cement for which work?",
            "table_p": "If your engineer has named a type or grade, follow that. Otherwise, this is how the three types are generally used.",
            "head": ["Type", "Nepal Standard", "Commonly used for", "Good to know"],
            "rows": [
                ["OPC (Ordinary Portland Cement)", "NS 49", "Slabs, beams, columns and other RCC work", "Gains strength fastest, so formwork can usually come off sooner"],
                ["PPC (Portland Pozzolana Cement)", "NS 385", "Plaster, brickwork, flooring and general concrete", "Gains strength more slowly, so it needs longer curing"],
                ["PSC (Portland Slag Cement)", "NS 384", "Foundations and work in damp ground", "Slower to gain strength early on, and also needs good curing"],
            ],
            "tips_h": "What to check before you use it",
            "tips": [
                "Look for the NS mark, the type and the packing date on every bag.",
                "Bags should weigh 50 kg and feel loose. Hard lumps mean the cement has taken in water.",
                "Store bags on planks, away from walls and under cover, and use the oldest first.",
                "Try to use cement within about three months of packing. It loses strength in storage.",
            ],
            "faq": [
                ["Is OPC or PPC better for a house?", "Many houses use both: OPC for the slab, beams and columns, and PPC for brickwork and plaster. Your engineer's drawing decides."],
                ["Can you supply a particular brand?", "Tell us the brand you want. We will check whether we can supply it and confirm the price in writing."],
                ["Do you deliver to the site?", "Yes, anywhere in Nepal. The delivery charge and date are in your quote before you pay."],
            ],
        },
        "ne": {
            "name": "सिमेन्ट",
            "title": "नेपालमा सिमेन्ट सप्लायर: OPC, PPC र PSC | धर्मराज कार्टेल",
            "desc": "OPC, PPC र PSC सिमेन्ट नेपालभर थोकमा। ढलान, प्लास्टर र जगका लागि कुन सिमेन्ट ठीक हुन्छ, बोरामा के हेर्ने, जान्नुहोस् र मूल्य सोध्नुहोस्।",
            "h1": "सिमेन्ट: OPC, PPC र PSC",
            "lead": "घर बनाउने, ठेकेदार र पसलका लागि नेपालभर थोकमा सिमेन्ट। कुन किसिम, कति बोरा र साइट कहाँ हो भन्नुहोस्, हामी मूल्य दिन्छौं।",
            "wa": "नमस्ते धर्मराज कार्टेल, मलाई सिमेन्ट चाहियो।\nकिसिम (OPC / PPC / PSC): \nबोरा: \nसाइट कहाँ हो: ",
            "table_h": "कुन कामका लागि कुन सिमेन्ट?",
            "table_p": "इन्जिनियरले किसिम वा ग्रेड तोकेको छ भने त्यही प्रयोग गर्नुहोस्। नत्र सामान्यतया यी तीन किसिम यसरी प्रयोग हुन्छन्।",
            "head": ["किसिम", "नेपाल गुणस्तर", "प्रायः प्रयोग हुने काम", "जान्नुपर्ने कुरा"],
            "rows": [
                ["OPC (अर्डिनरी पोर्टल्यान्ड सिमेन्ट)", "NS 49", "ढलान, बिम, पिलर र अन्य RCC काम", "सबैभन्दा छिटो बलियो हुन्छ, त्यसैले फर्मा प्रायः चाँडै खोल्न मिल्छ"],
                ["PPC (पोर्टल्यान्ड पोजोलाना सिमेन्ट)", "NS 385", "प्लास्टर, इँटाको गारो, भुइँ र सामान्य कंक्रिट", "बिस्तारै बलियो हुन्छ, त्यसैले लामो समय पानी हाल्नुपर्छ"],
                ["PSC (पोर्टल्यान्ड स्ल्याग सिमेन्ट)", "NS 384", "जग र ओसिलो ठाउँको काम", "सुरुमा बिस्तारै बलियो हुन्छ, यसमा पनि राम्ररी पानी हाल्नुपर्छ"],
            ],
            "tips_h": "प्रयोग गर्नुअघि के हेर्ने",
            "tips": [
                "हरेक बोरामा NS चिन्ह, किसिम र प्याक गरेको मिति हेर्नुहोस्।",
                "बोरा 50 के.जी. को र भित्र खुकुलो हुनुपर्छ। कडा डल्ला परेको छ भने सिमेन्टले पानी सोसेको हुन्छ।",
                "बोरालाई फल्याकमाथि, भित्ताभन्दा टाढा र छानोमुनि राख्नुहोस्, र पुरानो बोरा पहिले प्रयोग गर्नुहोस्।",
                "प्याक गरेको करिब तीन महिनाभित्र प्रयोग गर्नुहोस्। राख्दै जाँदा सिमेन्टको बल घट्छ।",
            ],
            "faq": [
                ["घरका लागि OPC राम्रो कि PPC?", "धेरै घरमा दुवै प्रयोग हुन्छ: ढलान, बिम र पिलरमा OPC, गारो र प्लास्टरमा PPC। अन्तिम निर्णय इन्जिनियरको नक्साअनुसार गर्नुहोस्।"],
                ["कुनै निश्चित ब्रान्ड पाइन्छ?", "चाहिएको ब्रान्ड भन्नुहोस्। हामी दिन सक्छौं कि सक्दैनौं हेरेर मूल्य लिखित रूपमा पक्का गर्छौं।"],
                ["साइटसम्म पुर्‍याइदिनुहुन्छ?", "हुन्छ, नेपालभर। ढुवानी खर्च र मिति भुक्तानीअघि नै मूल्यसँगै बताउँछौं।"],
            ],
        },
    },
    "tmt-rod": {
        "en": {
            "name": "TMT rod",
            "title": "TMT rod in Nepal: sizes and weight chart | Dharamraj Cartel",
            "desc": "TMT rod supplied wholesale across Nepal. Weight per metre and per 12 m rod for 8 mm to 32 mm, Fe 500 and Fe 500D explained, and how to ask for a price.",
            "h1": "TMT rod: sizes and weights",
            "lead": "TMT reinforcement rod for houses, buildings and projects, anywhere in Nepal. Send your rod list by size, and we will quote for the full order.",
            "wa": "Namaste Dharamraj Cartel, I need TMT rod.\nSizes (mm): \nQuantity (kg or rods): \nGrade: \nSite location: ",
            "table_h": "TMT rod weight chart",
            "table_p": "Calculated weights for a standard 12 m (about 40 ft) rod. Real rods vary slightly, so go by the weighbridge for the final bill.",
            "head": ["Size", "Weight per metre", "Weight per 12 m rod"],
            "rows": rod_rows("kg", "kg"),
            "tips_h": "Choosing and checking rod",
            "tips": [
                "Fe 500 and Fe 500D have the same strength class. The \"D\" means more ductile: it bends further before breaking, which matters in earthquakes.",
                "Use the grade and sizes on your engineer's drawing. Do not swap sizes on site without asking.",
                "The Nepal Standard for this rod is NS 191. Look for the NS mark, brand, size and grade rolled onto the rod.",
                "Rods are sold by weight. Count the rods as well as weighing them, and compare with the chart above.",
                "Light surface rust is normal. Reject rod with flaking rust or cracks at a bend.",
            ],
            "faq": [
                ["How do I work out the weight of a rod?", "Multiply the size in mm by itself, then divide by 162. That gives kg per metre. For 12 mm: 12 × 12 ÷ 162 = about 0.89 kg."],
                ["How much rod does my house need?", "It depends on the structural drawing, so ask your engineer for a bar schedule. Send us a photo of it and we will quote from that."],
                ["Can you supply a particular brand?", "Tell us the brand you want. We will check whether we can supply it and confirm the price in writing."],
            ],
        },
        "ne": {
            "name": "TMT डन्डी",
            "title": "नेपालमा TMT डन्डी: साइज र तौल तालिका | धर्मराज कार्टेल",
            "desc": "TMT डन्डी नेपालभर थोकमा। 8 देखि 32 एमएमसम्म प्रति मिटर र 12 मिटरको एक डन्डीको तौल, Fe 500 र Fe 500D को फरक, र मूल्य सोध्ने तरिका।",
            "h1": "TMT डन्डी: साइज र तौल",
            "lead": "घर, भवन र आयोजनाका लागि नेपालभर TMT डन्डी। साइजअनुसारको सूची पठाउनुहोस्, हामी पूरा अर्डरको मूल्य दिन्छौं।",
            "wa": "नमस्ते धर्मराज कार्टेल, मलाई TMT डन्डी चाहियो।\nसाइज (एमएम): \nपरिमाण (के.जी. वा डन्डी): \nग्रेड: \nसाइट कहाँ हो: ",
            "table_h": "TMT डन्डीको तौल तालिका",
            "table_p": "12 मिटर (करिब 40 फिट) को एक डन्डीको हिसाब गरिएको तौल। वास्तविक डन्डीमा अलि फरक पर्न सक्छ, त्यसैले अन्तिम बिल काँटाको तौलअनुसार गर्नुहोस्।",
            "head": ["साइज", "प्रति मिटर तौल", "12 मिटर डन्डीको तौल"],
            "rows": rod_rows("के.जी.", "के.जी."),
            "tips_h": "डन्डी छान्दा र जाँच्दा",
            "tips": [
                "Fe 500 र Fe 500D को बल उही वर्गको हो। \"D\" को अर्थ बढी लचिलो हो: भाँचिनुअघि बढी बाङ्गिन्छ, जुन भूकम्पमा महत्त्वपूर्ण हुन्छ।",
                "इन्जिनियरको नक्सामा भएको ग्रेड र साइज नै प्रयोग गर्नुहोस्। नसोधी साइटमा साइज नफेर्नुहोस्।",
                "यो डन्डीको नेपाल गुणस्तर NS 191 हो। डन्डीमै NS चिन्ह, ब्रान्ड, साइज र ग्रेड खोपिएको हेर्नुहोस्।",
                "डन्डी तौलमा बिक्री हुन्छ। तौलसँगै डन्डी पनि गन्नुहोस् र माथिको तालिकासँग भिडाउनुहोस्।",
                "सतहमा हल्का खिया लाग्नु सामान्य हो। पाप्रा उप्किने खिया वा बाङ्ग्याउँदा चर्किने डन्डी नलिनुहोस्।",
            ],
            "faq": [
                ["डन्डीको तौल कसरी निकाल्ने?", "साइज (एमएम) लाई त्यही साइजले गुणन गरेर 162 ले भाग गर्नुहोस्। प्रति मिटर के.जी. आउँछ। 12 एमएमका लागि: 12 × 12 ÷ 162 = करिब 0.89 के.जी.।"],
                ["मेरो घरलाई कति डन्डी चाहिन्छ?", "यो स्ट्रक्चरल नक्सामा भर पर्छ, त्यसैले इन्जिनियरसँग डन्डीको सूची (बार सेड्युल) माग्नुहोस्। त्यसको फोटो पठाउनुहोस्, हामी त्यसैबाट मूल्य दिन्छौं।"],
                ["कुनै निश्चित ब्रान्ड पाइन्छ?", "चाहिएको ब्रान्ड भन्नुहोस्। हामी दिन सक्छौं कि सक्दैनौं हेरेर मूल्य लिखित रूपमा पक्का गर्छौं।"],
            ],
        },
    },
    "gitti-sand": {
        "en": {
            "name": "Gitti and sand",
            "title": "Gitti and sand supplier in Nepal, by tipper | Dharamraj Cartel",
            "desc": "Gitti (aggregate), sand and stone dust from the crusher, delivered by tipper. See which size suits your work, how to measure a tipper load, and ask for a rate.",
            "h1": "Gitti, sand and stone dust",
            "lead": "Aggregate and sand straight from the crusher, delivered to your site by tipper. Tell us the size, the number of tippers and your site for today's rate.",
            "wa": "Namaste Dharamraj Cartel, I need gitti/sand.\nSize: \nQuantity (tippers): \nSite location: ",
            "table_h": "Which size for which work?",
            "table_p": "If your engineer has given a size, follow that. Otherwise, these are the usual choices.",
            "head": ["Material", "Size", "Commonly used for"],
            "rows": [
                ["Gitti 3/4″", "20 mm", "RCC slabs, beams and columns"],
                ["Gitti 1/2″", "12 mm", "Thin slabs, precast work and closely spaced rod"],
                ["Gitti 3/8″", "10 mm", "Blocks, flooring and fine concrete"],
                ["Stone dust", "Fine", "Block making and base layers"],
                ["Sand (balu)", "Fine to coarse", "Fine sand for plaster, coarser sand for concrete"],
            ],
            "tips_h": "How to check a tipper load",
            "tips": [
                "Tippers differ in size, so agree the quantity in cubic feet (cft), not only in \"trips\".",
                "Measure before unloading: length × width × height of the load in feet gives cft.",
                "To convert, 1 cubic metre is about 35.3 cft, and 100 cft is about 2.83 cubic metres.",
                "Gitti should be hard, clean and angular, without much dust or flat, flaky pieces.",
                "Test sand by shaking some in a glass of water. If a thick layer of mud settles on top, the sand needs washing.",
            ],
            "faq": [
                ["How many cubic feet are in one tipper?", "It depends on the vehicle. We confirm the cft for your load in writing before dispatch, and you can measure it when it arrives."],
                ["Can you supply a whole project?", "Yes, from one tipper to a full project supply. Tell us the total quantity and how much you need each day."],
                ["Is the rate the same everywhere?", "No. The rate depends on the size, the crusher and the distance to your site, so please send your location."],
            ],
        },
        "ne": {
            "name": "गिट्टी र बालुवा",
            "title": "नेपालमा गिट्टी र बालुवा सप्लायर, टिपरमा | धर्मराज कार्टेल",
            "desc": "क्रसरबाट सिधै गिट्टी, बालुवा र डस्ट, टिपरमा साइटसम्म। कुन कामका लागि कुन साइज, टिपरको लोड कसरी नाप्ने, जान्नुहोस् र रेट सोध्नुहोस्।",
            "h1": "गिट्टी, बालुवा र डस्ट",
            "lead": "क्रसरबाट सिधै गिट्टी र बालुवा, टिपरमा तपाईंको साइटसम्म। आजको रेटका लागि साइज, कति टिपर र साइट कहाँ हो भन्नुहोस्।",
            "wa": "नमस्ते धर्मराज कार्टेल, मलाई गिट्टी/बालुवा चाहियो।\nसाइज: \nपरिमाण (टिपर): \nसाइट कहाँ हो: ",
            "table_h": "कुन कामका लागि कुन साइज?",
            "table_p": "इन्जिनियरले साइज तोकेको छ भने त्यही प्रयोग गर्नुहोस्। नत्र प्रायः यी साइज प्रयोग हुन्छन्।",
            "head": ["सामान", "साइज", "प्रायः प्रयोग हुने काम"],
            "rows": [
                ["गिट्टी 3/4″", "20 एमएम", "RCC ढलान, बिम र पिलर"],
                ["गिट्टी 1/2″", "12 एमएम", "पातलो ढलान, प्रिकास्ट र डन्डी नजिक-नजिक भएको ठाउँ"],
                ["गिट्टी 3/8″", "10 एमएम", "ब्लक, भुइँ र मसिनो कंक्रिट"],
                ["स्टोन डस्ट", "मसिनो", "ब्लक बनाउन र बेस तह"],
                ["बालुवा", "मसिनोदेखि खस्रो", "प्लास्टरमा मसिनो, कंक्रिटमा खस्रो बालुवा"],
            ],
            "tips_h": "टिपरको लोड कसरी जाँच्ने",
            "tips": [
                "टिपरको साइज फरक-फरक हुन्छ, त्यसैले \"ट्रिप\" मा मात्र होइन, घनफिट (cft) मा परिमाण पक्का गर्नुहोस्।",
                "खसाल्नुअघि नाप्नुहोस्: लोडको लम्बाइ × चौडाइ × उचाइ (फिटमा) गुणन गर्दा cft आउँछ।",
                "1 घनमिटर भनेको करिब 35.3 cft हो, र 100 cft भनेको करिब 2.83 घनमिटर हो।",
                "गिट्टी कडा, सफा र कुना परेको हुनुपर्छ। धेरै धूलो वा पातलो चेप्टा ढुङ्गा हुनु हुँदैन।",
                "बालुवा जाँच्न अलिकति गिलासको पानीमा हालेर हल्लाउनुहोस्। माथि बाक्लो हिलोको तह बस्यो भने बालुवा पखाल्नुपर्छ।",
            ],
            "faq": [
                ["एक टिपरमा कति घनफिट हुन्छ?", "यो गाडीअनुसार फरक हुन्छ। पठाउनुअघि तपाईंको लोडको cft लिखित रूपमा पक्का गर्छौं, र आइपुगेपछि तपाईं आफैं नाप्न सक्नुहुन्छ।"],
                ["पूरै आयोजनालाई पुर्‍याउन सक्नुहुन्छ?", "सक्छौं, एक टिपरदेखि पूरै आयोजनासम्म। जम्मा परिमाण र दिनको कति चाहिन्छ भन्नुहोस्।"],
                ["रेट सबै ठाउँमा एउटै हो?", "होइन। रेट साइज, क्रसर र साइटको दूरीमा भर पर्छ, त्यसैले साइट कहाँ हो पठाउनुहोस्।"],
            ],
        },
    },
    "gi-sheet": {
        "en": {
            "name": "GI sheet",
            "title": "GI sheet in Nepal: thickness and weight | Dharamraj Cartel",
            "desc": "GI (galvanised) sheet for roofing and fencing, supplied wholesale across Nepal. Thickness and weight chart, what to check before buying, and how to ask for a price.",
            "h1": "GI sheet for roofing",
            "lead": "Galvanised iron sheet (jasta pata) for roofs, sheds and fencing, anywhere in Nepal. Tell us the thickness, length and number of sheets, and we will quote.",
            "wa": "Namaste Dharamraj Cartel, I need GI sheet.\nThickness (mm): \nLength (feet): \nNumber of sheets: \nSite location: ",
            "table_h": "GI sheet weight by thickness",
            "table_p": "Approximate weight of flat steel at each thickness. The zinc and the corrugation add a little more, so use this to compare sheets, not for the final bill.",
            "head": ["Thickness", "Per square metre", "Per 100 square feet"],
            "rows": sheet_rows(),
            "tips_h": "What to check before you buy",
            "tips": [
                "Compare sheets by thickness in mm, not only by gauge. Gauge names are used differently from seller to seller.",
                "Emergency-shelter guidance for Nepal gives 0.35 mm as the minimum for corrugated roofing. Thicker sheet dents less and stands up better to wind.",
                "Ask for the zinc coating in grams per square metre (GSM). More zinc means slower rusting.",
                "Ask whether the sheet is hot-dip galvanised. Electro-galvanised sheet looks similar but has much thinner zinc.",
                "Measure the covered width, not the full width, because each sheet overlaps the next.",
            ],
            "faq": [
                ["How many sheets do I need?", "Divide the roof width by the covered width of one sheet and round up, for each slope. Send us the roof length and width, and we will work it out with you."],
                ["Do you also supply ridge covers and nails?", "Yes. Our product list includes UPVC ridge covers and nails. Add them to the same message."],
                ["Do you have coloured sheet?", "Send us the colour, thickness and length you need. We will check whether we can supply it and confirm in writing."],
            ],
        },
        "ne": {
            "name": "जस्तापाता (GI सिट)",
            "title": "नेपालमा जस्तापाता (GI सिट): मोटाइ र तौल | धर्मराज कार्टेल",
            "desc": "छाना र बारका लागि जस्तापाता (GI सिट) नेपालभर थोकमा। मोटाइ र तौल तालिका, किन्नुअघि के हेर्ने, र मूल्य सोध्ने तरिका।",
            "h1": "छानाका लागि जस्तापाता (GI सिट)",
            "lead": "घरको छाना, टहरा र बारका लागि नेपालभर जस्तापाता। मोटाइ, लम्बाइ र कति पाता चाहिन्छ भन्नुहोस्, हामी मूल्य दिन्छौं।",
            "wa": "नमस्ते धर्मराज कार्टेल, मलाई जस्तापाता चाहियो।\nमोटाइ (एमएम): \nलम्बाइ (फिट): \nकति पाता: \nसाइट कहाँ हो: ",
            "table_h": "मोटाइअनुसार जस्तापाताको तौल",
            "table_p": "हरेक मोटाइको समतल स्टिलको अनुमानित तौल। जस्ता र कोरुगेसनले तौल अलि बढाउँछ, त्यसैले यो तालिका पाता तुलना गर्न मात्र प्रयोग गर्नुहोस्, अन्तिम बिलका लागि होइन।",
            "head": ["मोटाइ", "प्रति वर्गमिटर", "प्रति 100 वर्गफिट"],
            "rows": sheet_rows(),
            "tips_h": "किन्नुअघि के हेर्ने",
            "tips": [
                "गेज मात्र होइन, एमएममा मोटाइ तुलना गर्नुहोस्। गेजको नाम बिक्रेतापिच्छे फरक हुन सक्छ।",
                "नेपालको आपत्कालीन आवाससम्बन्धी निर्देशिकाले छानाको कोरुगेटेड पाताका लागि कम्तीमा 0.35 एमएम मोटाइ भनेको छ। बाक्लो पाता कम कुच्चिन्छ र हावा राम्ररी थेग्छ।",
                "जस्ताको तह प्रति वर्गमिटर कति ग्राम (GSM) छ सोध्नुहोस्। जस्ता बढी भए खिया ढिलो लाग्छ।",
                "पाता हट-डिप ग्याल्भनाइज्ड हो कि होइन सोध्नुहोस्। इलेक्ट्रो-ग्याल्भनाइज्ड पाता उस्तै देखिन्छ तर जस्ता धेरै पातलो हुन्छ।",
                "पाताको पूरा चौडाइ होइन, ढाक्ने चौडाइ नाप्नुहोस्, किनभने एउटा पाता अर्कोमाथि खप्टिन्छ।",
            ],
            "faq": [
                ["कति पाता चाहिन्छ?", "छानाको चौडाइलाई एउटा पाताले ढाक्ने चौडाइले भाग गरेर माथिल्लो पूर्ण संख्या लिनुहोस्, हरेक पाटोका लागि छुट्टै। छानाको लम्बाइ र चौडाइ पठाउनुहोस्, हामी सँगै हिसाब गर्छौं।"],
                ["धुरी (रिज कभर) र किला पनि पाइन्छ?", "पाइन्छ। हाम्रो सूचीमा UPVC रिज कभर र किला छन्। एउटै सन्देशमा लेख्नुहोस्।"],
                ["रङ्गीन पाता पाइन्छ?", "चाहिएको रङ, मोटाइ र लम्बाइ पठाउनुहोस्। हामी दिन सक्छौं कि सक्दैनौं हेरेर लिखित रूपमा बताउँछौं।"],
            ],
        },
    },
    "ms-pipe-section": {
        "en": {
            "name": "MS pipe and sections",
            "title": "MS pipe, angle, channel and beam in Nepal | Dharamraj Cartel",
            "desc": "MS square, rectangular and round pipe, angle, channel, beam and flat, supplied wholesale across Nepal. Weight formulas, buying checks and how to ask for a price.",
            "h1": "MS pipe, angle, channel and beam",
            "lead": "Mild steel pipes and sections for trusses, gates, grills, sheds and frames, anywhere in Nepal. Send your cutting list or sizes, and we will quote.",
            "wa": "Namaste Dharamraj Cartel, I need MS pipe / sections.\nItem and size: \nThickness (mm): \nQuantity: \nSite location: ",
            "table_h": "How to work out the weight",
            "table_p": "All sizes in mm. The answer is in kg per metre. These are calculated weights, so real sections with rounded corners weigh slightly less.",
            "head": ["Section", "Formula (kg per metre)", "Example"],
            "rows": [
                ["Square or rectangular pipe", "0.0157 × thickness × (width + height − 2 × thickness)", f"40 × 40 × 2 mm = {SQ:.2f} kg"],
                ["Round (black) pipe", "0.02466 × thickness × (outside diameter − thickness)", f"48.3 × 3.2 mm = {RD:.2f} kg"],
                ["Angle", "0.00785 × thickness × (side A + side B − thickness)", f"50 × 50 × 5 mm = {AN:.2f} kg"],
                ["Flat", "0.00785 × width × thickness", f"50 × 6 mm = {FL:.2f} kg"],
                ["Channel and beam", "Use the maker's table", "Send us the size and we will confirm the weight"],
            ],
            "tips_h": "What to check before you buy",
            "tips": [
                "Always agree the wall thickness in mm. Two pipes can look the same outside and differ a lot in weight and strength.",
                "Measure thickness at a cut end with a vernier calliper, away from the weld seam.",
                "Compare the price per kg as well as per piece. A cheaper piece is often a thinner one.",
                "Check that lengths are straight, and that the weld seam is even with no gaps.",
                "Mild steel rusts. Prime and paint it soon after cutting and welding.",
            ],
            "faq": [
                ["What is the difference between MS and GI pipe?", "MS is plain mild steel, which you paint. GI is steel with a zinc coating, which resists rust better and suits water lines and outdoor use."],
                ["Which size do I need for a truss or shed?", "That depends on the span, the roof load and the wind, so ask an engineer or an experienced fabricator. We can quote as soon as you have the sizes."],
                ["Can you supply mixed sizes in one order?", "Yes. Send the whole list in one message, as text or a photo, and we will quote everything together."],
            ],
        },
        "ne": {
            "name": "MS पाइप र सेक्सन",
            "title": "नेपालमा MS पाइप, एङ्गल, च्यानल र बिम | धर्मराज कार्टेल",
            "desc": "MS स्क्वायर, रेक्ट्याङ्गुलर र राउन्ड पाइप, एङ्गल, च्यानल, बिम र पाता (फ्ल्याट) नेपालभर थोकमा। तौल निकाल्ने सूत्र, किन्नुअघि के हेर्ने, र मूल्य सोध्ने तरिका।",
            "h1": "MS पाइप, एङ्गल, च्यानल र बिम",
            "lead": "ट्रस, गेट, ग्रिल, टहरा र फ्रेमका लागि नेपालभर माइल्ड स्टिलका पाइप र सेक्सन। साइज वा कटिङ सूची पठाउनुहोस्, हामी मूल्य दिन्छौं।",
            "wa": "नमस्ते धर्मराज कार्टेल, मलाई MS पाइप / सेक्सन चाहियो।\nसामान र साइज: \nमोटाइ (एमएम): \nपरिमाण: \nसाइट कहाँ हो: ",
            "table_h": "तौल कसरी निकाल्ने",
            "table_p": "सबै नाप एमएममा राख्नुहोस्। जवाफ प्रति मिटर के.जी. मा आउँछ। यो हिसाब गरिएको तौल हो, कुना गोलो हुने भएकाले वास्तविक तौल अलि कम हुन्छ।",
            "head": ["सेक्सन", "सूत्र (प्रति मिटर के.जी.)", "उदाहरण"],
            "rows": [
                ["स्क्वायर वा रेक्ट्याङ्गुलर पाइप", "0.0157 × मोटाइ × (चौडाइ + उचाइ − 2 × मोटाइ)", f"40 × 40 × 2 एमएम = {SQ:.2f} के.जी."],
                ["राउन्ड (ब्ल्याक) पाइप", "0.02466 × मोटाइ × (बाहिरी व्यास − मोटाइ)", f"48.3 × 3.2 एमएम = {RD:.2f} के.जी."],
                ["एङ्गल", "0.00785 × मोटाइ × (पहिलो भुजा + दोस्रो भुजा − मोटाइ)", f"50 × 50 × 5 एमएम = {AN:.2f} के.जी."],
                ["फ्ल्याट", "0.00785 × चौडाइ × मोटाइ", f"50 × 6 एमएम = {FL:.2f} के.जी."],
                ["च्यानल र बिम", "उत्पादकको तालिका हेर्नुहोस्", "साइज पठाउनुहोस्, हामी तौल पक्का गरिदिन्छौं"],
            ],
            "tips_h": "किन्नुअघि के हेर्ने",
            "tips": [
                "पाइपको मोटाइ सधैं एमएममा पक्का गर्नुहोस्। बाहिरबाट उस्तै देखिने दुई पाइपको तौल र बल धेरै फरक हुन सक्छ।",
                "काटिएको टुप्पोमा, वेल्डको जोर्नीभन्दा टाढा, भर्नियर क्यालिपरले मोटाइ नाप्नुहोस्।",
                "प्रति पिस मात्र होइन, प्रति के.जी. मूल्य पनि तुलना गर्नुहोस्। सस्तो पिस प्रायः पातलो हुन्छ।",
                "लम्बाइ सिधा छ र वेल्डको जोर्नी खाली नछोडी बराबर छ कि छैन हेर्नुहोस्।",
                "माइल्ड स्टिलमा खिया लाग्छ। काटेर वेल्ड गरेपछि चाँडै प्राइमर र रङ लगाउनुहोस्।",
            ],
            "faq": [
                ["MS र GI पाइपमा के फरक छ?", "MS साधा माइल्ड स्टिल हो, जसमा रङ लगाउनुपर्छ। GI मा जस्ताको तह हुन्छ, जसले खियाबाट बढी जोगाउँछ र पानीको लाइन तथा बाहिरी कामका लागि ठीक हुन्छ।"],
                ["ट्रस वा टहराका लागि कुन साइज चाहिन्छ?", "यो फैलावट, छानाको भार र हावामा भर पर्छ, त्यसैले इन्जिनियर वा अनुभवी फ्याब्रिकेटरलाई सोध्नुहोस्। साइज थाहा भएपछि हामी तुरुन्तै मूल्य निकाल्न सुरु गर्छौं।"],
                ["एउटै अर्डरमा फरक-फरक साइज मिल्छ?", "मिल्छ। पूरा सूची एउटै सन्देशमा, लेखेर वा फोटो खिचेर पठाउनुहोस्, हामी सबैको मूल्य एकैपटक दिन्छौं।"],
            ],
        },
    },
}

UI = {
    "en": {"home": "Home", "products": "Products", "crumb": "Breadcrumb", "btn": "Ask for a price on WhatsApp", "call": "Call 9845656595",
           "faq": "Common questions", "more": "More product guides", "all": "See all products",
           "cta": "Ready to order?", "cta_p": "Send the size, quantity and your site. We confirm the price, stock and delivery in writing before you pay."},
    "ne": {"home": "गृहपृष्ठ", "products": "सामानहरू", "crumb": "तपाईं यहाँ हुनुहुन्छ", "btn": "WhatsApp मा मूल्य सोध्नुहोस्", "call": "फोन गर्नुहोस् 9845656595",
           "faq": "धेरै सोधिने प्रश्न", "more": "अन्य सामानको जानकारी", "all": "सबै सामान हेर्नुहोस्",
           "cta": "अर्डर गर्न तयार हुनुहुन्छ?", "cta_p": "साइज, परिमाण र साइट कहाँ हो पठाउनुहोस्। भुक्तानीअघि हामी मूल्य, स्टक र डेलिभरी लिखित रूपमा पक्का गर्छौं।"},
}

e = html.escape


def url(slug, lang):
    return f"{BASE}/{'ne/' if lang == 'ne' else ''}{slug}"


def main_html(slug, lang):
    p, u = PAGES[slug][lang], UI[lang]
    wa = f"https://wa.me/{PHONE}?text={quote(p['wa'])}"
    btn = f'<a class="btn" href="{wa}" target="_blank" rel="noopener noreferrer">{e(u["btn"])}</a>'
    head = "".join(f'<th scope="col">{e(h)}</th>' for h in p["head"])
    rows = "\n".join('        <tr><th scope="row">' + e(r[0]) + "</th>" + "".join(f'<td data-label="{e(h)}">{e(c)}</td>' for h, c in zip(p["head"][1:], r[1:])) + "</tr>" for r in p["rows"])
    stack = "" if slug in ("tmt-rod", "gi-sheet") else ' class="stack"'  # wordy tables become cards on phones
    tips = "\n".join(f"      <li>{e(t)}</li>" for t in p["tips"])
    faq = "\n".join(f"      <h3>{e(q)}</h3>\n      <p>{e(a)}</p>" for q, a in p["faq"])
    more = "\n".join(f'      <a href="./{s}.html">{e(PAGES[s][lang]["name"])}</a>' for s in PAGES if s != slug)
    return f"""<main id="main">
  <section class="page-head"><div class="wrap">
    <nav class="crumbs" aria-label="{e(u['crumb'])}"><a href="./index.html">{e(u['home'])}</a> / <a href="./products.html">{e(u['products'])}</a> / <span aria-current="page">{e(p['name'])}</span></nav>
    <h1>{e(p['h1'])}</h1>
    <p>{e(p['lead'])}</p>
    <div class="actions">
      {btn}
      <a class="btn ghost" href="tel:+{PHONE}">{e(u['call'])}</a>
    </div>
  </div></section>
  <div class="wrap guide">
    <h2>{e(p['table_h'])}</h2>
    <p class="section-lead">{e(p['table_p'])}</p>
    <div class="table-wrap" tabindex="0" role="region" aria-label="{e(p['table_h'])}"><table{stack}>
      <thead><tr>{head}</tr></thead>
      <tbody>
{rows}
      </tbody>
    </table></div>
    <h2>{e(p['tips_h'])}</h2>
    <ul class="tips">
{tips}
    </ul>
    <h2>{e(u['faq'])}</h2>
    <div class="qa">
{faq}
    </div>
    <div class="guide-cta">
      <div><h2>{e(u['cta'])}</h2><p>{e(u['cta_p'])}</p></div>
      {btn}
    </div>
    <h2>{e(u['more'])}</h2>
    <p class="guides">
{more}
      <a href="./products.html">{e(u['all'])}</a>
    </p>
  </div>
</main>"""


def swap(s, pattern, new, count, what):
    s, n = re.subn(pattern, lambda _: new, s, flags=re.S)
    assert n == count, f"{what}: expected {count}, replaced {n}"
    return s


def build(slug, lang):
    shell = ("ne/" if lang == "ne" else "") + "legal.html"
    s = open(shell, encoding="utf-8").read()
    p, u = PAGES[slug][lang], UI[lang]
    s = swap(s, r"<title>.*?</title>", f"<title>{e(p['title'])}</title>", 1, "title")
    s = swap(s, r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(p["title"])}">', 1, "og:title")
    s = swap(s, r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(p["desc"])}">', 1, "description")
    s = swap(s, r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(p["desc"])}">', 1, "og:description")
    n = s.count(f'{BASE}/ne/legal"') + s.count(f'{BASE}/legal"')
    assert n == 5, f"{shell}: expected 5 page addresses in <head>, found {n}"
    s = s.replace(f'{BASE}/ne/legal"', f'{BASE}/ne/{slug}"').replace(f'{BASE}/legal"', f'{BASE}/{slug}"')
    s = swap(s, r'(?<=<a class="lang" href=")[^"]*', (f"../{slug}.html" if lang == "ne" else f"./ne/{slug}.html"), 1, "language link")
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": u["home"], "item": url("", lang)},
        {"@type": "ListItem", "position": 2, "name": u["products"], "item": url("products", lang)},
        {"@type": "ListItem", "position": 3, "name": p["name"], "item": url(slug, lang)}]}
    s = swap(s, r"</head>", '<script type="application/ld+json">\n' + json.dumps(crumbs, ensure_ascii=False, indent=1) + "\n</script>\n</head>", 1, "breadcrumb data")
    s = swap(s, r"<main id=\"main\">.*?</main>", main_html(slug, lang), 1, "main")
    out = ("ne/" if lang == "ne" else "") + slug + ".html"
    open(out, "w", encoding="utf-8", newline="").write(s)
    print("ok", out)


if __name__ == "__main__":
    for slug, langs in PAGES.items():
        assert len(langs["en"]["rows"]) == len(langs["ne"]["rows"]) and len(langs["en"]["tips"]) == len(langs["ne"]["tips"]), slug
        for lang in ("en", "ne"):
            build(slug, lang)
