"""Build the Nepali pages (ne/) from the English pages, and add language links + hreflang to both.

Run from the repo root:  python tools/build_nepali.py
Every replacement must match, so the script fails loudly if the English page changed.
"""
import re, os, json

BASE = "https://www.dharamrajcartel.com.np"
PAGES = {"index.html": "/", "products.html": "/products", "legal.html": "/legal"}
NE_PATH = {"index.html": "/ne/", "products.html": "/ne/products", "legal.html": "/ne/legal"}


def sub(s, old, new, count=None, f=""):
    n = s.count(old)
    assert n >= 1, f"{f}: not found: {old[:70]!r}"
    if count is not None:
        assert n == count, f"{f}: expected {count}x, found {n}x: {old[:70]!r}"
    return s.replace(old, new)


# ---------- shared (all pages) ----------
COMMON = [
    ('<html lang="en">', '<html lang="ne">'),
    ('<a class="skip" href="#main">Skip to content</a>', '<a class="skip" href="#main">मुख्य भागमा जानुहोस्</a>'),
    ('<span>Dharamraj Cartel</span></a>', '<span>धर्मराज कार्टेल</span></a>'),
    ('<nav aria-label="Main">', '<nav aria-label="मुख्य मेनु">'),
    ('>What we trade</a>', '>के बेच्छौं</a>'),
    ('>Products</a>', '>सामानहरू</a>'),
    ('>About</a>', '>हाम्रोबारे</a>'),
    ('>Contact</a>', '>सम्पर्क</a>'),
    # footer
    ('<h2>Contact</h2>', '<h2>सम्पर्क</h2>'),
    ('<p>Complaints: ', '<p>उजुरी: '),
    ('<h2>Registered firm</h2>', '<h2>दर्ता भएको फर्म</h2>'),
    ('<p>Dharamraj Cartel<br>Firm Reg. No. 001-2880<br>Department of Commerce, Supplies and Consumer Protection</p>',
     '<p>धर्मराज कार्टेल<br>प्रा.फ.र.नं. ००१-२८८०<br>वाणिज्य, आपूर्ति तथा उपभोक्ता संरक्षण विभाग</p>'),
    ('<p>Kathmandu, Nepal.<br>We come to you, anywhere in Nepal.<br><span lang="ne">नेपालभरि सेवा</span></p>',
     '<p>काठमाडौं, नेपाल।<br>नेपालभर जहाँ भए पनि हामी तपाईंकहाँ आउँछौं।<br><span lang="en">We come to you, anywhere in Nepal.</span></p>'),
    ('<p>We sell directly. We are not a marketplace.</p>', '<p>हामी आफैं सिधै बेच्छौं। हामी अरूको सामान बेच्ने बजार (marketplace) होइनौं।</p>'),
    ('<h2>Policies</h2>', '<h2>नीतिहरू</h2>'),
    ('>Terms</a>', '>सर्तहरू</a>'),
    ('>Privacy</a>', '>गोपनीयता</a>'),
    ('>Returns</a>', '>फिर्ता</a>'),
    ('>Complaints</a>', '>उजुरी</a>'),
    ('© 2026 Dharamraj Cartel', '© २०२६ धर्मराज कार्टेल'),
    ('aria-label="Chat with Dharamraj Cartel on WhatsApp"', 'aria-label="WhatsApp मा धर्मराज कार्टेलसँग कुरा गर्नुहोस्"'),
    ('Namaste%20Dharamraj%20Cartel%2C%20I%20would%20like%20a%20price.',
     '%E0%A4%A8%E0%A4%AE%E0%A4%B8%E0%A5%8D%E0%A4%A4%E0%A5%87%20%E0%A4%A7%E0%A4%B0%E0%A5%8D%E0%A4%AE%E0%A4%B0%E0%A4%BE%E0%A4%9C%20%E0%A4%95%E0%A4%BE%E0%A4%B0%E0%A5%8D%E0%A4%9F%E0%A5%87%E0%A4%B2%2C%20%E0%A4%AE%E0%A4%B2%E0%A4%BE%E0%A4%88%20%E0%A4%AE%E0%A5%82%E0%A4%B2%E0%A5%8D%E0%A4%AF%20%E0%A4%9A%E0%A4%BE%E0%A4%B9%E0%A4%BF%E0%A4%AF%E0%A5%8B%E0%A5%A4'),
    ('<meta property="og:site_name" content="Dharamraj Cartel">', '<meta property="og:site_name" content="धर्मराज कार्टेल">'),
    ('content="Dharamraj Cartel golden Kalash emblem with the company name and trade lines"',
     'content="धर्मराज कार्टेलको सुनौलो कलश चिन्ह, कम्पनीको नाम र व्यापारका क्षेत्रसहित"'),
]

PER_PAGE = {
    "index.html": [
        ('<title>Dharamraj Cartel | Import, export and wholesale</title>', '<title>धर्मराज कार्टेल | आयात, निर्यात र थोक बिक्री</title>'),
        ('content="Dharamraj Cartel | Import, export and wholesale"', 'content="धर्मराज कार्टेल | आयात, निर्यात र थोक बिक्री"'),
        ('content="Dharamraj Cartel, Kathmandu, Nepal. Import, export and wholesale of stainless steel, vehicle spare parts, electrical goods and electronics, hardware, construction materials and machinery parts."',
         'content="धर्मराज कार्टेल, काठमाडौं, नेपाल। स्टेनलेस स्टिल, सवारी साधनका स्पेयर पार्ट्स, बिजुली तथा इलेक्ट्रोनिक सामान, हार्डवेयर, निर्माण सामग्री र मेसिनरी पार्ट्सको आयात, निर्यात र थोक बिक्री।"'),
        ('<p class="deva" lang="ne">धर्मराज कार्टेल</p>', '<p class="deva" lang="en">Dharamraj Cartel</p>'),
        ('<h1>Building Nepal, supplying progress.</h1>', '<h1>नेपाल बनाउँदै, प्रगति पुर्‍याउँदै।</h1>'),
        ('<p class="lead">We import, export and wholesale for builders, factories, shops and workshops, sourcing from India and overseas.</p>',
         '<p class="lead">हामी भारत र विदेशबाट सामान ल्याएर निर्माण व्यवसायी, उद्योग, पसल र वर्कसपहरूलाई आयात, निर्यात र थोक बिक्री गर्छौं।</p>'),
        ('WhatsApp us</a>', 'WhatsApp गर्नुहोस्</a>'),
        ('Call 9845656595</a>', 'फोन गर्नुहोस् 9845656595</a>'),
        ('<a href="#enquiry">Or send us your full parts list &rarr;</a>', '<a href="#enquiry">वा आफ्नो पूरा पार्ट्स सूची पठाउनुहोस् &rarr;</a>'),
        ('<ul class="trust" aria-label="Why buy from us">', '<ul class="trust" aria-label="हामीबाट किन किन्ने">'),
        ('<li>Registered firm</li>', '<li>दर्ता भएको फर्म</li>'),
        ('<li>Import from India and overseas</li>', '<li>भारत र विदेशबाट आयात</li>'),
        ('<li>Wholesale for builders, factories, shops and workshops</li>', '<li>निर्माण व्यवसायी, उद्योग, पसल र वर्कसपका लागि थोक</li>'),
        ('<li>We come to you, anywhere in Nepal</li>', '<li>नेपालभर जहाँ भए पनि हामी आउँछौं</li>'),
        ('<li>Pay by QR or bank transfer</li>', '<li>QR वा बैंक ट्रान्सफरबाट भुक्तानी</li>'),
        ('<img class="hero-logo" src="./favicon.svg" alt="Dharamraj Cartel logo"', '<img class="hero-logo" src="../favicon.svg" alt="धर्मराज कार्टेलको लोगो"'),
        ('<h2>What we trade</h2>', '<h2>हामी के के बेच्छौं</h2>'),
        ('<p class="guides"><span>Sizes, weights and buying tips:</span> <a href="./cement.html">Cement</a> <a href="./tmt-rod.html">TMT rod</a> <a href="./gitti-sand.html">Gitti and sand</a> <a href="./gi-sheet.html">GI sheet</a> <a href="./ms-pipe-section.html">MS pipe and sections</a></p>',
         '<p class="guides"><span>साइज, तौल र किन्ने तरिका:</span> <a href="./cement.html">सिमेन्ट</a> <a href="./tmt-rod.html">TMT डन्डी</a> <a href="./gitti-sand.html">गिट्टी र बालुवा</a> <a href="./gi-sheet.html">जस्तापाता</a> <a href="./ms-pipe-section.html">MS पाइप र सेक्सन</a></p>'),
        ('alt="Stainless steel pipes, coils, sheets and fittings"', 'alt="स्टेनलेस स्टिलका पाइप, क्वाइल, सिट र फिटिङ"'),
        ('alt="Engine, brake, suspension and EV parts"', 'alt="इन्जिन, ब्रेक, सस्पेन्सन र EV पार्ट्स"'),
        ('alt="Cement bags, bricks, blocks, sand, gitti and TMT rod"', 'alt="सिमेन्ट, इँटा, ब्लक, बालुवा, गिट्टी र TMT डन्डी"'),
        ('alt="Bearings, gears, valves, pulleys and a belt"', 'alt="बेयरिङ, गियर, भल्भ, पुली र बेल्ट"'),
        ('alt="Bolts, nuts, washers, hinges and hand tools"', 'alt="बोल्ट, नट, वासर, कब्जा र हाते औजार"'),
        ('alt="Wires, MCBs, switches, relays and sensors"', 'alt="तार, MCB, स्विच, रिले र सेन्सर"'),
        ('<p class="section-lead">One supplier for six trade lines. Tap a line to see what we stock.</p>',
         '<p class="section-lead">एउटै सप्लायर, छ किसिमका सामान। हेर्न चाहेको समूह छान्नुहोस्।</p>'),
        ('<h3>Stainless steel</h3><p>HR and CR coils, sheets, plates and precision strips in 200, 300 and 400 series and duplex grades, for factories.</p>',
         '<h3>स्टेनलेस स्टिल</h3><p>उद्योगका लागि २००, ३०० र ४०० सिरिज तथा डुप्लेक्स ग्रेडका HR र CR कोइल, सिट, प्लेट र प्रिसिजन स्ट्रिप।</p>'),
        ('<h3>Auto &amp; EV parts</h3><p>Spare parts for Bajaj and other motorcycles, parts for KYC and King Long vehicles, and EV parts and components.</p>',
         '<h3>अटो र EV पार्ट्स</h3><p>बजाज र अन्य मोटरसाइकलका स्पेयर पार्ट्स, KYC र King Long गाडीका लागि पार्ट्स, तथा EV पार्ट्स र कम्पोनेन्ट।</p>'),
        ('<h3>Electrical and electronics</h3><p>Wires and cables, switches, MCBs, LED lights, batteries, CCTV cameras and electronic goods.</p>',
         '<h3>बिजुली तथा इलेक्ट्रोनिक्स</h3><p>तार र केबल, स्विच, MCB, LED बत्ती, ब्याट्री, CCTV क्यामेरा र इलेक्ट्रोनिक सामान।</p>'),
        ('<h3>Machinery parts</h3><p>Bearings, V-belts, pump and motor spares and other machine parts.</p>',
         '<h3>मेसिनरी पार्ट्स</h3><p>बेयरिङ, V-बेल्ट, पम्प र मोटरका स्पेयर तथा अन्य मेसिनका पार्ट्स।</p>'),
        ('<h3>Hardware</h3><p>Fixings, wire, welding rods, plumbing fittings, tools and general hardware.</p>',
         '<h3>हार्डवेयर</h3><p>किला-काँटी, तार, वेल्डिङ रड, प्लम्बिङ फिटिङ, औजार र अन्य हार्डवेयर।</p>'),
        ('<h3>Construction materials</h3><p>Cement, bricks, blocks, aggregate (gitti), sand (balu), bitumen, TMT and M.S. sections, pipes, G.I. and HR sheets, shutter sections and gabion boxes.</p>',
         '<h3>निर्माण सामग्री</h3><p>सिमेन्ट, इँटा, ब्लक, गिट्टी, बालुवा, बिटुमिन, TMT र M.S. सेक्सन, पाइप, G.I. र HR सिट, सटर सेक्सन र ग्याबियन बक्स।</p>'),
        ('<span class="tile-more">See products &rarr;</span>', '<span class="tile-more">सामान हेर्नुहोस् &rarr;</span>'),
        ('<h2>Gitti and sand, direct from the crusher</h2>', '<h2>गिट्टी र बालुवा, सिधै क्रसरबाट</h2>'),
        ('<p class="section-lead">Aggregate and sand for your site, supplied straight from the crusher and delivered by tipper. Fair, clear rates for every size.</p>',
         '<p class="section-lead">तपाईंको साइटका लागि गिट्टी र बालुवा, सिधै क्रसरबाट टिपरमा पुर्‍याइन्छ। हरेक साइजको उचित र स्पष्ट दर।</p>'),
        ('<li>From one tipper to a full project supply</li>', '<li>एक टिपरदेखि पूरा प्रोजेक्टसम्मको आपूर्ति</li>'),
        ('<li>Delivered to your site on the day agreed</li>', '<li>सहमति भएकै दिन तपाईंको साइटमा डेलिभरी</li>'),
        ('<li>Rate and quantity confirmed in writing before dispatch</li>', '<li>पठाउनुअघि दर र परिमाण लिखित रूपमा पक्का</li>'),
        (">Get today's rate on WhatsApp</a>", '>आजको दर WhatsApp मा सोध्नुहोस्</a>'),
        ('<dd>RCC slabs, beams and columns</dd>', '<dd>RCC स्ल्याब, बिम र पिलर</dd>'),
        ('<dd>Thin slabs and precast work</dd>', '<dd>पातलो स्ल्याब र प्रिकास्ट काम</dd>'),
        ('<dd>Blocks, flooring and fine concrete</dd>', '<dd>ब्लक, फ्लोरिङ र मसिनो ढलान</dd>'),
        ('<dt>Stone dust</dt><dd>Block making and base layers</dd>', '<dt>ढुङ्गाको धुलो</dt><dd>ब्लक बनाउन र आधार तह</dd>'),
        ('<dt>Sand (balu)</dt><dd>Plaster, masonry and concrete</dd>', '<dt>बालुवा</dt><dd>प्लास्टर, गारो र ढलान</dd>'),
        ('Gitti 3/4&Prime;', 'गिट्टी 3/4&Prime;'),
        ('Gitti 1/2&Prime;', 'गिट्टी 1/2&Prime;'),
        ('Gitti 3/8&Prime;', 'गिट्टी 3/8&Prime;'),
        ('<a href="#calc">Work out how much you need &rarr;</a>',
         '<a href="#calc">कति चाहिन्छ, हिसाब गर्नुहोस् &rarr;</a>'),
        ('<h2>How much gitti, sand and cement?</h2>',
         '<h2>कति गिट्टी, बालुवा र सिमेन्ट चाहिन्छ?</h2>'),
        ('<p class="section-lead">Enter the size of your slab, floor or filling to get a rough quantity, then send it to us for today\'s rate. Check final quantities with your engineer or mason.</p>',
         '<p class="section-lead">स्ल्याब, फ्लोर वा भर्ने ठाउँको नाप हालेर अनुमानित परिमाण निकाल्नुहोस्, अनि आजको दरका लागि हामीलाई पठाउनुहोस्। अन्तिम परिमाण आफ्नो इन्जिनियर वा मिस्त्रीसँग जाँच गर्नुहोस्।</p>'),
        ('<label class="full">Work<select',
         '<label class="full">कामको किसिम<select'),
        ('<option value="rcc">RCC slab, beam or column (1:1.5:3)</option>',
         '<option value="rcc">RCC स्ल्याब, बिम वा पिलर (1:1.5:3)</option>'),
        ('<option value="pcc">PCC or floor base (1:2:4)</option>',
         '<option value="pcc">PCC वा फ्लोरको आधार (1:2:4)</option>'),
        ('<option value="fill">Filling with one material</option>',
         '<option value="fill">एउटै सामानले भर्ने काम</option>'),
        ('hidden>Material<select',
         'hidden>सामान<select'),
        ('<option value="dust">Stone dust</option>',
         '<option value="dust">ढुङ्गाको धुलो</option>'),
        ('<option value="sand">Sand (balu)</option>',
         '<option value="sand">बालुवा</option>'),
        ('<label>Length (feet)<input',
         '<label>लम्बाइ (फिट)<input'),
        ('<label>Width (feet)<input',
         '<label>चौडाइ (फिट)<input'),
        ('<label>Thickness (inches)<input',
         '<label>मोटाइ (इन्च)<input'),
        ('<label>One tipper, cft (optional)<input',
         '<label>एक टिपरमा कति cft (ऐच्छिक)<input'),
        ('<label class="full">Site location (optional)<input',
         '<label class="full">साइटको ठाउँ (ऐच्छिक)<input'),
        ('>Send this list on WhatsApp</a>',
         '>यो सूची WhatsApp मा पठाउनुहोस्</a>'),
        ('<h2>Common questions</h2>',
         '<h2>धेरैले सोध्ने प्रश्न</h2>'),
        ('<details><summary>Do you deliver outside Kathmandu?</summary><p>Yes. We supply anywhere in Nepal. The delivery charge and date are confirmed in your quote before you pay.</p></details>',
         '<details><summary>काठमाडौं बाहिर पनि डेलिभरी गर्नुहुन्छ?</summary><p>गर्छौं। हामी नेपालभर जहाँ पनि सामान पुर्\u200dयाउँछौं। डेलिभरी शुल्क र मिति भुक्तानीअघि नै तपाईंको कोटेसनमा पक्का गरिन्छ।</p></details>'),
        ('<details><summary>How do I get a price?</summary><p>Send us the product, size or part number and the quantity on WhatsApp, use the form below, or call 9845656595. A photo of the part or of your list also works.</p></details>',
         '<details><summary>मूल्य कसरी थाहा पाउने?</summary><p>सामान, साइज वा पार्ट नम्बर र परिमाण WhatsApp मा पठाउनुहोस्, तलको फारम भर्नुहोस्, वा 9845656595 मा फोन गर्नुहोस्। पार्ट वा सूचीको फोटो पठाए पनि हुन्छ।</p></details>'),
        ('<details><summary>When and how do I pay?</summary><p>Only after we have confirmed your order and the amount in writing. Pay by QR code or bank transfer into an account in the name of Dharamraj Cartel, then send us the receipt. Never pay into a personal account.</p></details>',
         '<details><summary>कहिले र कसरी भुक्तानी गर्ने?</summary><p>हामीले तपाईंको अर्डर र रकम लिखित रूपमा पक्का गरेपछि मात्र। धर्मराज कार्टेलको नाममा रहेको खातामा QR कोड वा बैंक ट्रान्सफरबाट भुक्तानी गरी रसिद पठाउनुहोस्। व्यक्तिगत खातामा कहिल्यै भुक्तानी नगर्नुहोस्।</p></details>'),
        ('<details><summary>How long does delivery take?</summary><p>We deliver gitti and sand on the date agreed with you. For goods we import from India or overseas, the lead time is given in your quote.</p></details>',
         '<details><summary>डेलिभरी हुन कति समय लाग्छ?</summary><p>गिट्टी र बालुवा तपाईंसँग तय भएको मितिमा पुर्‍याउँछौं। भारत वा विदेशबाट आयात गर्ने सामानमा लाग्ने समय कोटेसनमै बताइन्छ।</p></details>'),
        ('<details><summary>Can you find an item that is not on your list?</summary><p>Often, yes. Send us the name, brand, part number or a photo, and we will check with our suppliers in India and overseas.</p></details>',
         '<details><summary>सूचीमा नभएको सामान पनि खोजिदिनुहुन्छ?</summary><p>प्रायः सकिन्छ। सामानको नाम, ब्रान्ड, पार्ट नम्बर वा फोटो पठाउनुहोस्, हामी भारत र विदेशका सप्लायरसँग बुझेर जानकारी दिन्छौं।</p></details>'),
        ('<details><summary>Do you sell CCTV cameras?</summary><p>Yes. We import CCTV cameras, DVR and NVR recorders and accessories. Tell us how many cameras and what type you need, and we will quote the full set.</p></details>',
         '<details><summary>CCTV क्यामेरा पाइन्छ?</summary><p>पाइन्छ। हामी CCTV क्यामेरा, DVR र NVR रेकर्डर तथा सहायक सामान आयात गर्छौं। कति वटा र कस्तो क्यामेरा चाहिन्छ भन्नुहोस्, हामी पूरा सेटको मूल्य दिन्छौं।</p></details>'),
        ('<details><summary>Is Dharamraj Cartel a registered firm?</summary><p>Yes. It is registered with the Department of Commerce, Supplies and Consumer Protection, Firm Reg. No. 001-2880.</p></details>',
         '<details><summary>धर्मराज कार्टेल दर्ता भएको फर्म हो?</summary><p>हो। वाणिज्य, आपूर्ति तथा उपभोक्ता संरक्षण विभागमा दर्ता, प्रा.फ.र.नं. ००१-२८८०।</p></details>'),
        ('<details><summary>Can I return goods?</summary><p>Not for a change of mind. If goods are defective, damaged or not as agreed, contact us. See our <a href="./legal.html#returns">returns policy</a>.</p></details>',
         '<details><summary>किनेको सामान फिर्ता गर्न मिल्छ?</summary><p>मन परिवर्तन भएको कारणले मिल्दैन। सामान बिग्रेको, क्षति भएको वा सहमतिअनुसार नभएमा हामीलाई सम्पर्क गर्नुहोस्। हाम्रो <a href="./legal.html#returns">फिर्ता नीति</a> हेर्नुहोस्।</p></details>'),
        ('<h2>How an order works</h2>', '<h2>अर्डर कसरी हुन्छ</h2>'),
        ('<li><h3>Tell us what you need</h3><p>Product, specification, quantity and where it should go.</p></li>',
         '<li><h3>तपाईंलाई के चाहिन्छ भन्नुहोस्</h3><p>सामान, स्पेसिफिकेसन, परिमाण र कहाँ पुर्‍याउनुपर्ने हो।</p></li>'),
        ('<li><h3>We check and quote</h3><p>Availability, price, duties, lead time and delivery terms.</p></li>',
         '<li><h3>हामी जाँचेर मूल्य दिन्छौं</h3><p>उपलब्धता, मूल्य, भन्सार, लाग्ने समय र डेलिभरीका सर्तहरू।</p></li>'),
        ('<li><h3>We agree in writing</h3><p>Nothing is ordered or paid for until both sides have agreed.</p></li>',
         '<li><h3>लिखित रूपमा सहमति</h3><p>दुवै पक्ष सहमत नभएसम्म केही पनि अर्डर वा भुक्तानी हुँदैन।</p></li>'),
        ('<li><h3>You pay, we deliver</h3><p>Pay by QR or bank transfer to Dharamraj Cartel, send us the receipt, and we dispatch.</p></li>',
         '<li><h3>तपाईं भुक्तानी गर्नुहोस्, हामी पठाउँछौं</h3><p>धर्मराज कार्टेलको खातामा QR वा बैंक ट्रान्सफरबाट भुक्तानी गरी रसिद पठाउनुहोस्, अनि हामी सामान पठाउँछौं।</p></li>'),
        ('<h2>How to pay</h2>', '<h2>भुक्तानी कसरी गर्ने</h2>'),
        ('<p class="section-lead">Pay only after we have confirmed your order and the amount in writing on WhatsApp. Then send us a screenshot of the payment so we can match it to your order.</p>',
         '<p class="section-lead">हामीले WhatsApp मा तपाईंको अर्डर र रकम लिखित रूपमा पक्का गरेपछि मात्र भुक्तानी गर्नुहोस्। त्यसपछि भुक्तानीको स्क्रिनसट पठाउनुहोस्, ताकि हामी त्यसलाई तपाईंको अर्डरसँग मिलाउन सकौं।</p>'),
        ('<h3>Scan to pay</h3>', '<h3>स्क्यान गरेर भुक्तानी</h3>'),
        ('<p class="qr-slot">QR code coming soon</p>', '<p class="qr-slot">QR कोड छिट्टै राखिनेछ</p>'),
        ('<p class="small">Fonepay, eSewa, Khalti or any bank app.</p>', '<p class="small">Fonepay, eSewa, Khalti वा कुनै पनि बैंक एप।</p>'),
        ('<h3>Bank transfer</h3>', '<h3>बैंक ट्रान्सफर</h3>'),
        ('<dt>Account name</dt>', '<dt>खाताको नाम</dt>'),
        ('<dt>Bank</dt>', '<dt>बैंक</dt>'),
        ('<dt>Account number</dt>', '<dt>खाता नम्बर</dt>'),
        ('<dt>Branch</dt>', '<dt>शाखा</dt>'),
        ('<h3>Stay safe</h3>', '<h3>सुरक्षित रहनुहोस्</h3>'),
        ('<p>We only take payment into accounts in the name of Dharamraj Cartel, shown on this page. If anyone asks you to pay a personal account or a different number, do not pay. Call us on ',
         '<p>हामी यही पृष्ठमा देखाइएको धर्मराज कार्टेलको नाममा रहेको खातामा मात्र भुक्तानी लिन्छौं। कसैले व्यक्तिगत खाता वा अर्को नम्बरमा पैसा पठाउन भने भुक्तानी नगर्नुहोस्। पहिले हामीलाई '),
        ('>9845656595</a> first.</p>', '>9845656595</a> मा फोन गर्नुहोस्।</p>'),
        ('Namaste%20Dharamraj%20Cartel%2C%20I%20have%20paid.%20Here%20is%20my%20receipt%3A',
         '%E0%A4%A8%E0%A4%AE%E0%A4%B8%E0%A5%8D%E0%A4%A4%E0%A5%87%20%E0%A4%A7%E0%A4%B0%E0%A5%8D%E0%A4%AE%E0%A4%B0%E0%A4%BE%E0%A4%9C%20%E0%A4%95%E0%A4%BE%E0%A4%B0%E0%A5%8D%E0%A4%9F%E0%A5%87%E0%A4%B2%2C%20%E0%A4%AE%E0%A5%88%E0%A4%B2%E0%A5%87%20%E0%A4%AD%E0%A5%81%E0%A4%95%E0%A5%8D%E0%A4%A4%E0%A4%BE%E0%A4%A8%E0%A5%80%20%E0%A4%97%E0%A4%B0%E0%A5%87%E0%A4%82%E0%A5%A4%20%E0%A4%B0%E0%A4%B8%E0%A4%BF%E0%A4%A6%3A'),
        ('>Send payment receipt</a>', '>भुक्तानीको रसिद पठाउनुहोस्</a>'),
        ('<h2>About Dharamraj Cartel</h2>', '<h2>धर्मराज कार्टेलको बारेमा</h2>'),
        ('<p class="section-lead">A Nepali trading firm that imports, exports and supplies wholesale, and comes to its customers.</p>',
         '<p class="section-lead">आयात, निर्यात र थोक बिक्री गर्ने नेपाली व्यापारिक फर्म, जुन ग्राहकसम्म आफैं पुग्छ।</p>'),
        ('<div><h3>Registered in Nepal</h3><p>Registered with the Department of Commerce, Supplies and Consumer Protection, Firm Reg. No. 001-2880.</p></div>',
         '<div><h3>नेपालमा दर्ता</h3><p>वाणिज्य, आपूर्ति तथा उपभोक्ता संरक्षण विभागमा दर्ता, प्रा.फ.र.नं. ००१-२८८०।</p></div>'),
        ('<div><h3>Sourced from India and overseas</h3><p>We import directly and supply in bulk to shops, workshops, garages and builders.</p></div>',
         '<div><h3>भारत र विदेशबाट आयात</h3><p>हामी सिधै आयात गरेर पसल, वर्कसप, ग्यारेज र निर्माण व्यवसायीलाई थोकमा उपलब्ध गराउँछौं।</p></div>'),
        ('<div><h3>Based in Kathmandu, we come to you</h3><p>We travel across Nepal to meet customers, so you deal with us in person, wherever you are.</p></div>',
         '<div><h3>काठमाडौंमा आधारित, हामी तपाईंकहाँ आउँछौं</h3><p>हामी नेपालभर ग्राहकलाई भेट्न जान्छौं, त्यसैले तपाईं जहाँ भए पनि हामीसँग आमनेसामने कुरा गर्न सक्नुहुन्छ।</p></div>'),
        ('<div><h3>Clear quotes, agreed in writing</h3><p>Send your list and we confirm price, stock and delivery. Nothing is ordered or paid for until both sides agree.</p></div>',
         '<div><h3>स्पष्ट मूल्य, लिखित सहमति</h3><p>सूची पठाउनुहोस्, हामी मूल्य, स्टक र डेलिभरी पक्का गर्छौं। दुवै पक्ष सहमत नभएसम्म केही पनि अर्डर वा भुक्तानी हुँदैन।</p></div>'),
        ('<h2>Ask for a price</h2>', '<h2>मूल्य सोध्नुहोस्</h2>'),
        ('<p>This form writes a WhatsApp message for you. It is sent only when you tap Send in WhatsApp. No payment is taken on this form: you pay only after we confirm your order.</p>',
         '<p>यो फारमले तपाईंका लागि WhatsApp सन्देश तयार गर्छ। WhatsApp मा Send थिचेपछि मात्र सन्देश जान्छ। यो फारमबाट कुनै भुक्तानी लिइँदैन: हामीले अर्डर पक्का गरेपछि मात्र भुक्तानी गर्नुहोस्।</p>'),
        ('<option>Stainless steel</option>', '<option>स्टेनलेस स्टिल</option>'),
        ('<label>Your name<input', '<label>तपाईंको नाम<input'),
        ('<label>Shop or business (optional)<input', '<label>पसल वा व्यवसाय (ऐच्छिक)<input'),
        ('<label>Product line\n', '<label>सामानको किसिम\n'),
        ('<option value="">Choose one</option>', '<option value="">छान्नुहोस्</option>'),
        ('<option>Electrical and electronics</option>', '<option>बिजुली तथा इलेक्ट्रोनिक्स</option>'),
        ('<option>Hardware</option>', '<option>हार्डवेयर</option>'),
        ('<option>Construction materials</option>', '<option>निर्माण सामग्री</option>'),
        ('<option>Auto &amp; EV parts</option>', '<option>अटो र EV पार्ट्स</option>'),
        ('<option>Machinery parts</option>', '<option>मेसिनरी पार्ट्स</option>'),
        ('<label>Quantity<input', '<label>परिमाण<input'),
        ('<label>How did you hear about us? (optional)\n', '<label>हामीबारे कहाँबाट थाहा पाउनुभयो? (ऐच्छिक)\n'),
        ('<option>Google search</option>', '<option>Google मा खोजेर</option>'),
        ('<option>Facebook</option>', '<option>Facebook</option>'),
        ('<option>TikTok</option>', '<option>TikTok</option>'),
        ('<option>WhatsApp or a friend</option>', '<option>WhatsApp वा साथीबाट</option>'),
        ('<option>Met us or saw our vehicle</option>', '<option>हामीलाई भेटेर वा हाम्रो गाडी देखेर</option>'),
        ('<option>Other</option>', '<option>अन्य</option>'),
        ('<label class="full">What do you need?<textarea', '<label class="full">तपाईंलाई के चाहिन्छ?<textarea'),
        ('<button class="btn full" type="submit">Write WhatsApp message</button>', '<button class="btn full" type="submit">WhatsApp सन्देश तयार गर्नुहोस्</button>'),
        ('<p class="full small">See our <a href="./legal.html">terms, privacy and returns</a>.</p>',
         '<p class="full small">हाम्रा <a href="./legal.html">सर्त, गोपनीयता र फिर्ता नीति</a> हेर्नुहोस्।</p>'),
    ],
    "products.html": [
        ('<title>Products | Dharamraj Cartel</title>', '<title>सामानहरू | धर्मराज कार्टेल</title>'),
        ('content="Products | Dharamraj Cartel"', 'content="सामानहरू | धर्मराज कार्टेल"'),
        ('content="Dharamraj Cartel, Kathmandu, Nepal. Import, export and wholesale of stainless steel, vehicle spare parts, electrical goods and electronics, hardware, construction materials and machinery parts."',
         'content="धर्मराज कार्टेलका सामानहरू: स्टेनलेस स्टिल, सवारी साधनका स्पेयर पार्ट्स, बिजुली तथा इलेक्ट्रोनिक सामान, मेसिनरी पार्ट्स, हार्डवेयर र निर्माण सामग्री।"'),
        ('<h1>Products</h1>', '<h1>सामानहरू</h1>'),
        ('<p>Construction materials, stainless steel, hardware, auto and EV parts, electrical goods and machinery parts. Ask us about price, specification, stock and delivery before ordering.</p>',
         '<p>निर्माण सामग्री, स्टेनलेस स्टिल, हार्डवेयर, अटो र EV पार्ट्स, बिजुलीका सामान र मेसिनरी पार्ट्स। अर्डर गर्नुअघि मूल्य, स्पेसिफिकेसन, स्टक र डेलिभरीबारे सोध्नुहोस्।</p>'),
        ('aria-label="Trade line"', 'aria-label="सामानको किसिम"'),
        ('aria-pressed="true">All</button>', 'aria-pressed="true">सबै</button>'),
        ('aria-pressed="false">Stainless steel</button>', 'aria-pressed="false">स्टेनलेस स्टिल</button>'),
        ('aria-pressed="false">Auto &amp; EV parts</button>', 'aria-pressed="false">अटो र EV पार्ट्स</button>'),
        ('aria-pressed="false">Electrical and electronics</button>', 'aria-pressed="false">बिजुली तथा इलेक्ट्रोनिक्स</button>'),
        ('aria-pressed="false">Machinery parts</button>', 'aria-pressed="false">मेसिनरी पार्ट्स</button>'),
        ('aria-pressed="false">Hardware</button>', 'aria-pressed="false">हार्डवेयर</button>'),
        ('aria-pressed="false">Construction materials</button>', 'aria-pressed="false">निर्माण सामग्री</button>'),
        ('<label>Search<input', '<label>खोज्नुहोस्<input'),
        ('<label>Group<select id="group"><option value="">All groups</option>', '<label>समूह<select id="group"><option value="">सबै समूह</option>'),
        ('<p class="guides"><span>Sizes, weights and buying tips:</span> <a href="./cement.html">Cement</a> <a href="./tmt-rod.html">TMT rod</a> <a href="./gitti-sand.html">Gitti and sand</a> <a href="./gi-sheet.html">GI sheet</a> <a href="./ms-pipe-section.html">MS pipe and sections</a></p>',
         '<p class="guides"><span>साइज, तौल र किन्ने तरिका:</span> <a href="./cement.html">सिमेन्ट</a> <a href="./tmt-rod.html">TMT डन्डी</a> <a href="./gitti-sand.html">गिट्टी र बालुवा</a> <a href="./gi-sheet.html">जस्तापाता</a> <a href="./ms-pipe-section.html">MS पाइप र सेक्सन</a></p>'),
        ('<div><h2>Have a long parts list?</h2><p>Send the whole list on WhatsApp, as a photo or typed. We quote everything in one go.</p></div>',
         '<div><h2>लामो पार्ट्स सूची छ?</h2><p>पूरा सूची WhatsApp मा पठाउनुहोस्, फोटो खिचेर वा टाइप गरेर। हामी सबैको मूल्य एकैपटक दिन्छौं।</p></div>'),
        ('Namaste%20Dharamraj%20Cartel%2C%20here%20is%20my%20parts%20list%3A',
         '%E0%A4%A8%E0%A4%AE%E0%A4%B8%E0%A5%8D%E0%A4%A4%E0%A5%87%20%E0%A4%A7%E0%A4%B0%E0%A5%8D%E0%A4%AE%E0%A4%B0%E0%A4%BE%E0%A4%9C%20%E0%A4%95%E0%A4%BE%E0%A4%B0%E0%A5%8D%E0%A4%9F%E0%A5%87%E0%A4%B2%2C%20%E0%A4%AF%E0%A5%8B%20%E0%A4%AE%E0%A5%87%E0%A4%B0%E0%A5%8B%20%E0%A4%AA%E0%A4%BE%E0%A4%B0%E0%A5%8D%E0%A4%9F%E0%A5%8D%E0%A4%B8%20%E0%A4%B8%E0%A5%82%E0%A4%9A%E0%A5%80%20%E0%A4%B9%E0%A5%8B%3A'),
        ('>Send my list on WhatsApp</a>', '>मेरो सूची WhatsApp मा पठाउनुहोस्</a>'),
    ],
    "legal.html": [
        ('<title>Terms, privacy and returns | Dharamraj Cartel</title>', '<title>सर्त, गोपनीयता र फिर्ता | धर्मराज कार्टेल</title>'),
        ('content="Terms, privacy and returns | Dharamraj Cartel"', 'content="सर्त, गोपनीयता र फिर्ता | धर्मराज कार्टेल"'),
        ('<h1>Terms, privacy and returns</h1></div></section>',
         '<h1>सर्त, गोपनीयता र फिर्ता</h1><p>यो अंग्रेजी पृष्ठको अनुवाद हो। फरक परेमा <a href="../legal.html">अंग्रेजी संस्करण</a> मान्य हुनेछ।</p></div></section>'),
        ('<h2>Who we are</h2>', '<h2>हामी को हौं</h2>'),
        ('<p>Dharamraj Cartel is a private firm registered in Nepal, Firm Reg. No. 001-2880, Department of Commerce, Supplies and Consumer Protection. We serve customers across Nepal. We sell directly and do not run a marketplace for other sellers.</p>',
         '<p>धर्मराज कार्टेल वाणिज्य, आपूर्ति तथा उपभोक्ता संरक्षण विभागमा दर्ता भएको नेपाली प्राइभेट फर्म हो, प्रा.फ.र.नं. ००१-२८८०। हामी नेपालभरका ग्राहकलाई सेवा दिन्छौं। हामी आफैं सिधै बेच्छौं र अरू बिक्रेताका लागि बजार (marketplace) चलाउँदैनौं।</p>'),
        ('<h2>Orders and payment</h2>', '<h2>अर्डर र भुक्तानी</h2>'),
        ('<p>Orders are placed with us on WhatsApp, by phone or in person, not through a checkout on this website. Price, specification, delivery and payment terms are agreed with you in writing before an order is confirmed. Pay only after that confirmation, by QR code or bank transfer to an account in the name of Dharamraj Cartel, with details we confirm when your order is agreed, and send us the payment receipt. We never ask for payment into a personal account. Card details are never taken on this website.</p>',
         '<p>अर्डर WhatsApp, फोन वा आमनेसामने भेटेर गरिन्छ, यो वेबसाइटको चेकआउटबाट होइन। अर्डर पक्का हुनुअघि मूल्य, स्पेसिफिकेसन, डेलिभरी र भुक्तानीका सर्त तपाईंसँग लिखित रूपमा सहमति गरिन्छ। त्यसपछि मात्र अर्डर पक्का हुँदा हामीले दिने धर्मराज कार्टेलको नाममा रहेको खातामा QR कोड वा बैंक ट्रान्सफरबाट भुक्तानी गर्नुहोस्, र भुक्तानीको रसिद हामीलाई पठाउनुहोस्। हामी व्यक्तिगत खातामा कहिल्यै भुक्तानी माग्दैनौं। यो वेबसाइटमा कार्डको विवरण कहिल्यै लिइँदैन।</p>'),
        ('<h2 id="returns">Returns</h2>', '<h2 id="returns">फिर्ता</h2>'),
        ('<p>We do not offer returns or exchanges for a change of mind. This does not limit any rights you have under Nepali law, including where goods are defective, damaged or not as agreed. In those cases, please contact us.</p>',
         '<p>मन परिवर्तन भएको कारणले हामी सामान फिर्ता वा साटफेर गर्दैनौं। यसले नेपाली कानुनअन्तर्गत तपाईंका अधिकारहरू सीमित गर्दैन, जस्तै सामान बिग्रेको, क्षति भएको वा सहमतिअनुसार नभएको अवस्थामा। त्यस्तो अवस्थामा कृपया हामीलाई सम्पर्क गर्नुहोस्।</p>'),
        ('<h2 id="privacy">Privacy</h2>', '<h2 id="privacy">गोपनीयता</h2>'),
        ('<p>The enquiry form prepares a WhatsApp message in your browser. We receive your details only if you send that message, and we use them to answer your enquiry and handle any order. Payment receipts you send us are used only to match payments to orders and to keep our accounts. Messages you send are also handled by WhatsApp. This site is hosted on Cloudflare Pages and loads fonts from Google Fonts, which may receive technical data such as your IP address. To ask about your information, please contact us.</p>',
         '<p>सोधपुछ फारमले तपाईंको ब्राउजरमै WhatsApp सन्देश तयार गर्छ। तपाईंले त्यो सन्देश पठाएपछि मात्र तपाईंको विवरण हामीसम्म आउँछ, र हामी त्यसलाई तपाईंको सोधपुछको जवाफ दिन र अर्डर मिलाउन प्रयोग गर्छौं। तपाईंले पठाएको भुक्तानीको रसिद अर्डरसँग भुक्तानी मिलाउन र हिसाब राख्न मात्र प्रयोग गरिन्छ। तपाईंले पठाएका सन्देश WhatsApp ले पनि ह्यान्डल गर्छ। यो साइट Cloudflare Pages मा राखिएको छ र Google Fonts बाट फन्ट लोड गर्छ, जसले तपाईंको IP ठेगाना जस्ता प्राविधिक विवरण पाउन सक्छ। आफ्नो जानकारीबारे सोध्न कृपया हामीलाई सम्पर्क गर्नुहोस्।</p>'),
        ('<h2 id="complaints">Complaints and contact</h2>', '<h2 id="complaints">उजुरी र सम्पर्क</h2>'),
        ('<p>Phone and WhatsApp: ', '<p>फोन र WhatsApp: '),
        ('<br>Email: <a href="mailto:', '<br>इमेल: <a href="mailto:'),
    ],
}

# Paths: ne/ pages live one folder down
ASSET_FIX = [
    ('href="./favicon.svg', 'href="../favicon.svg'),
    ('src="./favicon.svg', 'src="../favicon.svg'),
    ('href="./manifest.webmanifest"', 'href="../manifest.webmanifest"'),
    ('href="./apple-touch-icon.png"', 'href="../apple-touch-icon.png"'),
    ('./img/', '../img/'),
    ('href="./style.css', 'href="../style.css'),
    ('src="./goods.js', 'src="../goods.js'),
    ('src="./script.js', 'src="../script.js'),
]


def lang_link(target_href, label, lang):
    return f'<a class="lang" href="{target_href}" lang="{lang}" hreflang="{lang}">{label}</a>'


def hreflang_block(en_path, ne_path):
    return (f'<link rel="alternate" hreflang="en" href="{BASE}{en_path}">\n'
            f'<link rel="alternate" hreflang="ne" href="{BASE}{ne_path}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{BASE}{en_path}">\n')


os.makedirs("ne", exist_ok=True)
for f, en_path in PAGES.items():
    en = open(f, encoding="utf-8").read()
    ne_path = NE_PATH[f]
    # strip any earlier hreflang / lang link so the script can be re-run
    en = re.sub(r'<link rel="alternate" hreflang="[^"]+" href="[^"]+">\n', '', en)
    en = re.sub(r'\n  <a class="lang" [^\n]*</a>', '', en)

    ne = en
    for old, new in COMMON + PER_PAGE[f]:
        ne = sub(ne, old, new, f=f"ne/{f}")
    for old, new in ASSET_FIX:
        if old in ne:
            ne = ne.replace(old, new)
    # canonical, og:url, og:locale
    ne = sub(ne, f'<link rel="canonical" href="{BASE}{en_path}">', f'<link rel="canonical" href="{BASE}{ne_path}">', 1, f)
    ne = sub(ne, f'<meta property="og:url" content="{BASE}{en_path}">', f'<meta property="og:url" content="{BASE}{ne_path}">\n<meta property="og:locale" content="ne_NP">', 1, f)
    # Nepali pages: no Google verification tag / JSON-LD duplicates
    ne = re.sub(r'<meta name="google-site-verification"[^>]*>\n', '', ne)
    ne = re.sub(r'<script type="application/ld\+json">.*?</script>\n', '', ne, flags=re.S)
    # brand link + 404-safe home link
    # hreflang + language switch
    for doc, is_ne in ((en, False), (ne, True)):
        pass
    en = sub(en, '<link rel="canonical"', hreflang_block(en_path, ne_path) + '<link rel="canonical"', 1, f)
    ne = sub(ne, '<link rel="canonical"', hreflang_block(en_path, ne_path) + '<link rel="canonical"', 1, f)
    ne_href = {"index.html": "./ne/", "products.html": "./ne/products.html", "legal.html": "./ne/legal.html"}[f]
    en_href = {"index.html": "../", "products.html": "../products.html", "legal.html": "../legal.html"}[f]
    en = sub(en, '\n  </nav>', '\n  </nav>\n  ' + lang_link(ne_href, 'नेपाली', 'ne'), 1, f)
    ne = sub(ne, '\n  </nav>', '\n  </nav>\n  ' + lang_link(en_href, 'English', 'en'), 1, f)
    leftovers = [w for w in ("What we trade", "Ask for a price", "Common questions", "How much gitti", "Registered firm", "Policies", "Skip to content") if w in re.sub(r'<head>.*?</head>', '', ne, flags=re.S)]
    assert not leftovers, (f, leftovers)
    open(f, "w", encoding="utf-8", newline="").write(en)
    open(os.path.join("ne", f), "w", encoding="utf-8", newline="").write(ne)
    print("ok", f, "->", "ne/" + f)
