"""Source of truth for Kabhi Socha episodes. Run: python kabhi-socha/make_episodes.py  -> kabhi-socha/episodes/*.json

Each scene = one spoken beat + one photoreal image + optional overlay:
  badge: short label that pops in (color coral|green|blue|yellow)
  title/sub: big serif reveal (the "name" of the thing)
  chips: 2-3 glass chips (benefits / list)
Formula: shock question in the first frame -> open loop -> answer by ~15-20s -> one surprising extra -> CTA.
"""
import json, os, datetime

CTA = "ऐसी और छुपी वजहों के लिए, फॉलो करो, कभी सोचा!"
STYLE = ""  # style suffix is added by the image generator
START = datetime.date(2026, 11, 21)  # two Shorts a day, 13:00 + 19:00 IST

E = []
def ep(slug, title, q, tags, scenes, desc):
    E.append(dict(slug=slug, title=title, cover=q, tags=tags, scenes=scenes, desc=desc))

ep("pahad_dal", "पहाड़ों पर दाल क्यों नहीं गलती? 🏔️", "पहाड़ पर दाल कच्ची?",
   ["science", "cooking", "mountains"], [
    {"say": "कभी सोचा है? पहाड़ों पर घंटों उबालो, फिर भी दाल कच्ची क्यों रह जाती है?",
     "img": "a steel pot of lentils boiling on a gas stove in a wooden hut high in the Himalayas, snowy peaks through the window"},
    {"say": "पानी उबल तो रहा है, बुलबुले भी आ रहे हैं, पर असली खेल तापमान का है।",
     "img": "extreme close-up of water boiling with big bubbles in a steel pot, steam rising", "badge": "उबल रहा है… पर गरम नहीं?", "color": "blue"},
    {"say": "ऊपर हवा पतली होती है, यानी हवा का दबाव कम। और कम दबाव में पानी सौ डिग्री से पहले ही उबलने लगता है।",
     "img": "dramatic view of thin clouds and snowy mountain ridge at high altitude, deep blue sky", "title": "कम दबाव", "sub": "LOW AIR PRESSURE"},
    {"say": "जैसे लेह जैसी ऊँचाई पर पानी लगभग अट्ठासी डिग्री पर ही उबल जाता है। इतनी गर्मी में दाल ठीक से गलती ही नहीं।",
     "img": "a thermometer dipped into boiling water in a pot on a mountain camp stove", "badge": "100° नहीं, सिर्फ़ ~88°!", "color": "coral"},
    {"say": "इसीलिए पहाड़ों पर हर घर में प्रेशर कुकर होता है। वो अंदर दबाव बढ़ाकर पानी को सौ डिग्री से ज़्यादा गरम कर देता है।",
     "img": "an Indian pressure cooker whistling with steam on a stove in a mountain kitchen", "chips": ["दबाव बढ़ा", "तापमान बढ़ा", "दाल गली"]},
    {"say": CTA, "img": "blurred warm golden bokeh of a cozy mountain kitchen at night, soft and dreamy, empty center"}],
   "पहाड़ों पर पानी 100°C से पहले ही उबल जाता है, क्योंकि वहाँ हवा का दबाव कम होता है। इसीलिए दाल गलाने के लिए प्रेशर कुकर ज़रूरी है।")

ep("qr_fata", "QR कोड आधा फटा, फिर भी पेमेंट कैसे हो जाता है? 📱", "फटा फिर भी चला?",
   ["upi", "qr", "tech"], [
    {"say": "कभी सोचा है? दुकान का QR कोड आधा फटा हो, फिर भी आपका पेमेंट हो जाता है। कैसे?",
     "img": "a torn and crumpled UPI QR code sticker on a tea stall counter in India, phone camera scanning it"},
    {"say": "क्योंकि QR कोड में आपकी जानकारी एक बार नहीं, बैकअप के साथ लिखी होती है।",
     "img": "macro close-up of black and white QR code squares, sharp detail", "badge": "डेटा + बैकअप", "color": "green"},
    {"say": "इसे कहते हैं एरर करेक्शन। कोड का कुछ हिस्सा खराब हो जाए, तो बाकी हिस्से से गायब डेटा वापस बन जाता है।",
     "img": "a QR code partly covered with mud and scratches, still glowing on a phone screen scan", "title": "एरर करेक्शन", "sub": "ERROR CORRECTION"},
    {"say": "सबसे मज़बूत लेवल में, लगभग तीस प्रतिशत कोड खराब होने पर भी वो पढ़ा जा सकता है।",
     "img": "close-up of a QR code with a big chunk missing, glowing scanning laser line over it", "badge": "30% तक खराब, फिर भी चलेगा!", "color": "coral"},
    {"say": "और ये तीन बड़े चौकोर बॉक्स? ये कैमरे को बताते हैं कि कोड कहाँ है और किस दिशा में है।",
     "img": "close-up of the three large square finder patterns in the corners of a QR code", "chips": ["कहाँ है?", "किस दिशा?", "कितना बड़ा?"]},
    {"say": CTA, "img": "blurred colorful bokeh lights of an Indian night market, soft and dreamy, empty center"}],
   "QR कोड में Reed-Solomon एरर करेक्शन होता है, इसलिए कुछ हिस्सा फटने या गंदा होने पर भी वो स्कैन हो जाता है।")

ep("train_pahiye", "ट्रेन के पहिए पटरी से फिसलते क्यों नहीं? 🚆", "पहिए फिसलते क्यों नहीं?",
   ["railways", "engineering", "train"], [
    {"say": "कभी सोचा है? सौ से ज़्यादा की रफ़्तार, तीखे मोड़, फिर भी ट्रेन के पहिए पटरी से फिसलते क्यों नहीं?",
     "img": "an Indian Railways express train leaning into a curve on tracks at speed, motion blur, golden hour"},
    {"say": "ज़्यादातर लोग सोचते हैं कि अंदर की तरफ़ बना किनारा, यानी फ्लेंज, ट्रेन को पकड़ता है। पर असली राज़ कुछ और है।",
     "img": "close-up of a steel train wheel flange touching the rail, sparks, dramatic light", "badge": "राज़ फ्लेंज नहीं है!", "color": "coral"},
    {"say": "ट्रेन के पहिए सीधे नहीं होते। वो हल्के से तिरछे कटे होते हैं, अंदर मोटे और बाहर पतले।",
     "img": "macro side view of a train wheel showing its conical tapered running surface on a rail", "title": "शंकु पहिया", "sub": "CONED WHEEL"},
    {"say": "मोड़ पर ट्रेन बाहर खिसकती है, तो बाहर वाला पहिया अपने मोटे हिस्से पर और अंदर वाला पतले हिस्से पर चलने लगता है।",
     "img": "top view of a curved railway track with a train bogie, clear rails", "chips": ["बाहर: बड़ा घेरा", "अंदर: छोटा घेरा"]},
    {"say": "दोनों पहिए एक ही धुरी पर हैं, तो ये फ़र्क ट्रेन को अपने आप वापस बीच में ले आता है। बिना किसी स्टीयरिंग के!",
     "img": "close-up of a train axle with two wheels on rails, workshop lighting", "badge": "खुद-ब-खुद सीधी!", "color": "green"},
    {"say": CTA, "img": "blurred warm bokeh of railway station lights at night, soft and dreamy, empty center"}],
   "ट्रेन के पहिए conical (तिरछे) होते हैं। मोड़ पर दोनों पहियों का घेरा बदल जाता है और ट्रेन अपने आप पटरी के बीच में रहती है।")

ep("note_500", "₹500 के नोट में छुपे 5 राज़ 💸", "₹500 में छुपे राज़?",
   ["money", "rbi", "india"], [
    {"say": "कभी सोचा है? जिस पाँच सौ के नोट को आप रोज़ छूते हो, उसमें कितने राज़ छुपे हैं?",
     "img": "a crisp Indian 500 rupee banknote held up against a bright window, light passing through"},
    {"say": "पहला, नोट को रोशनी में देखो, तो गांधी जी का वॉटरमार्क दिखता है।",
     "img": "close-up of a banknote watermark portrait glowing when held against light", "badge": "वॉटरमार्क", "color": "yellow"},
    {"say": "दूसरा, बीच का सुरक्षा धागा। नोट को झुकाओ, तो इसका रंग हरे से नीला हो जाता है।",
     "img": "macro of a color-shifting security thread on a banknote, green to blue sheen", "badge": "हरा ➜ नीला", "color": "green"},
    {"say": "तीसरा, नोट को आँख के लेवल पर तिरछा रखो, तो एक छुपा हुआ पाँच सौ दिखता है। और बहुत बारीक अक्षरों में RBI और पाँच सौ लिखा होता है।",
     "img": "extreme macro of tiny micro-lettering printed on a banknote under a magnifying glass", "chips": ["छुपी इमेज", "माइक्रो अक्षर"]},
    {"say": "और ये उभरी हुई लाइनें? ये उन लोगों के लिए हैं जो देख नहीं सकते, ताकि वो छूकर नोट पहचान लें।",
     "img": "a finger touching raised printed lines on the edge of a banknote, macro", "title": "छूकर पहचान", "sub": "FOR THE BLIND"},
    {"say": CTA, "img": "blurred warm golden bokeh lights, soft and dreamy, empty center"}],
   "₹500 के नोट में वॉटरमार्क, रंग बदलने वाला सुरक्षा धागा, छुपी हुई इमेज, माइक्रो अक्षर और दृष्टिहीनों के लिए उभरी लाइनें होती हैं।")

ep("petrol_pump", "पेट्रोल पंप पर गाड़ी बंद करने को क्यों कहते हैं? ⛽", "इंजन बंद क्यों?",
   ["safety", "petrol", "cars"], [
    {"say": "कभी सोचा है? पेट्रोल पंप पर हमेशा क्यों कहा जाता है, गाड़ी बंद करो?",
     "img": "an Indian petrol pump at dusk with a motorbike being refuelled, glowing pump display"},
    {"say": "क्योंकि ख़तरा पेट्रोल से नहीं, उसकी भाप से है।",
     "img": "close-up of a fuel nozzle in a car tank with visible shimmering vapour in the air", "badge": "असली ख़तरा: भाप", "color": "coral"},
    {"say": "पेट्रोल बहुत जल्दी भाप बनता है। टंकी भरते वक़्त ये भाप हवा में फैल जाती है, और एक छोटी सी चिंगारी भी इसे आग पकड़ा सकती है।",
     "img": "dramatic macro of a tiny electric spark in dark air", "title": "एक चिंगारी", "sub": "ONE SPARK"},
    {"say": "चलता इंजन, गरम साइलेंसर और बिजली के सर्किट, ये सब चिंगारी या गर्मी का ज़रिया बन सकते हैं।",
     "img": "close-up of a hot motorcycle exhaust pipe glowing slightly, heat haze", "chips": ["इंजन", "गरम साइलेंसर", "सर्किट"]},
    {"say": "इसीलिए इंजन बंद, और पंप के पास सिगरेट या आग से दूरी। एक सेकंड की लापरवाही, बहुत भारी पड़ सकती है।",
     "img": "a no smoking and switch off engine sign board at a petrol station, clear", "badge": "इंजन बंद = सुरक्षित", "color": "green"},
    {"say": CTA, "img": "blurred warm bokeh of petrol station lights at night, soft and dreamy, empty center"}],
   "पेट्रोल की भाप बहुत जल्दी आग पकड़ती है। चलते इंजन की गर्मी या चिंगारी से ख़तरा न हो, इसलिए पंप पर इंजन बंद रखते हैं।")

ep("matka", "मटका बिना बिजली पानी ठंडा कैसे करता है? 🏺", "बिना बिजली ठंडा?",
   ["science", "desi", "summer"], [
    {"say": "कभी सोचा है? न बिजली, न फ्रिज, फिर भी मटके का पानी इतना ठंडा कैसे हो जाता है?",
     "img": "a traditional red clay matka with a steel glass on a stand in a sunny Indian courtyard"},
    {"say": "मटके की मिट्टी में बहुत बारीक छेद होते हैं। अंदर का थोड़ा पानी इनसे रिसकर बाहर सतह तक आ जाता है।",
     "img": "extreme macro of porous terracotta clay surface with tiny water droplets", "badge": "बारीक छेद", "color": "blue"},
    {"say": "बाहर आकर ये पानी भाप बनकर उड़ता है। और भाप बनने के लिए उसे गर्मी चाहिए, जो वो मटके और अंदर के पानी से ले लेता है।",
     "img": "close-up of a wet clay pot surface with faint vapour in warm sunlight", "title": "वाष्पीकरण", "sub": "EVAPORATIVE COOLING"},
    {"say": "गर्मी निकलती है, तो पानी ठंडा होता जाता है। ठीक वैसे ही, जैसे पसीना सूखने पर हमें ठंडक लगती है।",
     "img": "a man wiping sweat on a hot Indian summer day, sunlight", "chips": ["पानी रिसा", "भाप बना", "गर्मी गई"]},
    {"say": "इसीलिए सूखी गर्मी में मटका सबसे अच्छा काम करता है, और उमस में थोड़ा कम।",
     "img": "a row of clay matkas in a pottery shop under a hot dry sun", "badge": "सूखी गर्मी = ज़्यादा ठंडा", "color": "green"},
    {"say": CTA, "img": "blurred warm bokeh of a village courtyard at dusk, soft and dreamy, empty center"}],
   "मटके के बारीक छेदों से पानी रिसकर भाप बनता है और अपने साथ गर्मी ले जाता है, इसलिए अंदर का पानी ठंडा रहता है।")

ep("car_sheesha", "कार का शीशा दानों में क्यों टूटता है? 🚗", "दानों में क्यों टूटा?",
   ["cars", "safety", "glass"], [
    {"say": "कभी सोचा है? ज़्यादातर कारों की खिड़की का शीशा टूटता है, तो नुकीले टुकड़ों में नहीं, छोटे-छोटे दानों में क्यों बिखरता है?",
     "img": "a shattered car side window with thousands of small glass cubes on a car seat"},
    {"say": "क्योंकि ये आम शीशा नहीं, टफ़न्ड ग्लास होता है।",
     "img": "close-up of tempered glass pebbles in a hand, safe blunt pieces", "title": "टफ़न्ड ग्लास", "sub": "TEMPERED GLASS"},
    {"say": "बनाते वक़्त शीशे को बहुत गरम करके, उसकी सतह को तेज़ हवा से अचानक ठंडा किया जाता है।",
     "img": "a sheet of glass glowing orange in an industrial furnace with cooling air nozzles", "badge": "गरम ➜ अचानक ठंडा", "color": "blue"},
    {"say": "इससे शीशा कई गुना मज़बूत हो जाता है। और जब टूटता है, तो पूरी ताकत एक साथ छूटती है, और वो छोटे गोल दानों में बिखर जाता है जो उतना नहीं काटते।",
     "img": "slow motion photo of a glass pane exploding into small cubes, dramatic light", "chips": ["कई गुना मज़बूत", "कम कटता"]},
    {"say": "पर सामने वाला शीशा अलग होता है। उसमें दो शीशों के बीच प्लास्टिक की परत होती है, ताकि टूटकर भी वो अपनी जगह पर टिका रहे।",
     "img": "a cracked car windshield with spider-web crack still in one piece", "badge": "सामने वाला: परत वाला", "color": "coral"},
    {"say": CTA, "img": "blurred city traffic bokeh lights at night, soft and dreamy, empty center"}],
   "कार की खिड़कियों में tempered glass होता है जो टूटकर छोटे दानों में बिखरता है; सामने का शीशा laminated होता है जो टूटकर भी जुड़ा रहता है।")

ep("atm_pin", "ATM पिन 4 अंक का ही क्यों होता है? 🏧", "4 अंक ही क्यों?",
   ["atm", "banking", "history"], [
    {"say": "कभी सोचा है? ATM पिन चार अंक का ही क्यों होता है? इसके पीछे एक पत्नी की कहानी है।",
     "img": "a hand typing a PIN on an ATM keypad, close-up, cinematic"},
    {"say": "दुनिया का पहला ATM, उन्नीस सौ सड़सठ में लंदन में लगा था। इसे बनाने वाले थे जॉन शेफ़र्ड-बैरन।",
     "img": "a vintage 1960s cash machine on a London street, nostalgic film photo", "title": "1967, लंदन", "sub": "FIRST ATM"},
    {"say": "वो पिन छह अंक का रखना चाहते थे। पर उनकी पत्नी कैरोलिन ने कहा, मुझे तो सिर्फ़ चार अंक ही याद रहते हैं।",
     "img": "a 1960s British couple talking at a kitchen table, warm vintage light", "badge": "6 नहीं, 4!", "color": "coral"},
    {"say": "बस, यहीं से चार अंक वाला पिन आया, और आज तक दुनिया के ज़्यादातर कार्ड इसी पर चलते हैं।",
     "img": "many bank debit cards fanned out on a table, sharp detail", "chips": ["याद रखना आसान", "10,000 combinations"]},
    {"say": "चार अंक में दस हज़ार अलग-अलग पिन बन सकते हैं, और ज़्यादातर बैंकों में तीन बार गलत डालते ही कार्ड ब्लॉक हो जाता है, इसलिए ये काफ़ी सुरक्षित है।",
     "img": "an ATM screen showing card blocked warning, dim light", "badge": "गलती पर ब्लॉक", "color": "green"},
    {"say": CTA, "img": "blurred city bank lights bokeh at night, soft and dreamy, empty center"}],
   "पहले ATM के आविष्कारक John Shepherd-Barron 6 अंक का PIN चाहते थे, पर उनकी पत्नी को 4 अंक ही याद रहते थे।")

ep("lift_network", "लिफ़्ट में मोबाइल नेटवर्क क्यों चला जाता है? 📶", "लिफ़्ट में नेटवर्क गायब?",
   ["mobile", "physics", "network"], [
    {"say": "कभी सोचा है? लिफ़्ट का दरवाज़ा बंद होते ही मोबाइल का नेटवर्क क्यों गायब हो जाता है?",
     "img": "a person in a steel elevator looking at a phone with no signal, cold light"},
    {"say": "क्योंकि लिफ़्ट असल में एक धातु का डिब्बा है, और धातु रेडियो तरंगों को रोक देती है।",
     "img": "close-up of brushed steel elevator walls and closed doors", "badge": "धातु का डिब्बा", "color": "blue"},
    {"say": "मोबाइल का सिग्नल हवा में तरंगों की तरह चलता है। धातु की दीवारें इन तरंगों को अंदर आने ही नहीं देतीं।",
     "img": "visual of radio waves bouncing off a metal box, glowing lines, dark background", "title": "फ़ैराडे केज", "sub": "FARADAY CAGE"},
    {"say": "इसे फ़ैराडे केज कहते हैं। यही वजह है कि माइक्रोवेव की तरंगें बाहर नहीं आतीं।",
     "img": "a microwave oven door with metal mesh, macro", "chips": ["लिफ़्ट", "माइक्रोवेव", "प्लेन"]},
    {"say": "और अगली बार लिफ़्ट में नेटवर्क दिखे, तो समझ जाना कि बिल्डिंग में अलग से सिग्नल बूस्टर लगा है।",
     "img": "a small indoor mobile signal antenna on a building ceiling", "badge": "नेटवर्क दिखा = बूस्टर", "color": "green"},
    {"say": CTA, "img": "blurred building lobby lights bokeh, soft and dreamy, empty center"}],
   "लिफ़्ट धातु का डिब्बा है जो Faraday cage की तरह रेडियो तरंगों को रोकता है, इसलिए नेटवर्क चला जाता है।")

ep("plane_bijli", "प्लेन पर बिजली गिरे तो क्या होता है? ⚡✈️", "प्लेन पर बिजली?",
   ["aviation", "physics", "lightning"], [
    {"say": "कभी सोचा है? उड़ते हुए हवाई जहाज़ पर बिजली गिर जाए, तो अंदर बैठे लोगों का क्या होता है?",
     "img": "a commercial airplane flying through a thunderstorm with a lightning bolt striking it, dramatic night sky"},
    {"say": "जवाब सुनकर हैरान रह जाओगे। ज़्यादातर बार, यात्रियों को पता भी नहीं चलता।",
     "img": "calm passengers inside an airplane cabin at night, soft light", "badge": "पता भी नहीं चलता!", "color": "coral"},
    {"say": "प्लेन का बाहरी ढाँचा धातु और ख़ास परतों का बना होता है। बिजली उसकी बाहरी सतह से होकर बहती है, और दूसरी तरफ़ से निकल जाती है।",
     "img": "close-up of an airplane wing metal skin with glowing electricity streaks along the surface", "title": "बाहर-बाहर से", "sub": "CURRENT FLOWS OUTSIDE"},
    {"say": "अंदर का हिस्सा फ़ैराडे केज की तरह सुरक्षित रहता है। और पंखों पर लगी ये छोटी छड़ें बचा हुआ चार्ज हवा में छोड़ देती हैं।",
     "img": "close-up of static discharge wicks on the trailing edge of an airplane wing", "chips": ["धातु का ढाँचा", "डिस्चार्ज छड़ें"]},
    {"say": "हर कमर्शियल प्लेन पर औसतन साल में करीब एक बार बिजली गिरती है, और प्लेन इसके लिए पूरी तरह टेस्ट होकर बनते हैं।",
     "img": "an airliner parked at a gate under dark storm clouds", "badge": "साल में ~1 बार", "color": "yellow"},
    {"say": CTA, "img": "blurred airport runway lights bokeh at night, soft and dreamy, empty center"}],
   "प्लेन पर बिजली उसकी बाहरी सतह से बहकर निकल जाती है; अंदर का केबिन Faraday cage की तरह सुरक्षित रहता है।")

ep("black_box", "ब्लैक बॉक्स असल में नारंगी क्यों होता है? 🟧", "काला नहीं, नारंगी?",
   ["aviation", "facts", "safety"], [
    {"say": "कभी सोचा है? हवाई जहाज़ का ब्लैक बॉक्स असल में काला होता ही नहीं। वो चमकीला नारंगी होता है!",
     "img": "a bright orange aircraft flight recorder box on a dark table, studio light"},
    {"say": "ये बॉक्स उड़ान की हर बात रिकॉर्ड करता है। पायलटों की आवाज़, स्पीड, ऊँचाई, सब कुछ।",
     "img": "an airplane cockpit at night with glowing instruments", "chips": ["आवाज़", "स्पीड", "ऊँचाई"]},
    {"say": "हादसे के बाद, मलबे या समुद्र में इसे जल्दी ढूँढना सबसे ज़रूरी होता है। और नारंगी रंग दूर से ही दिख जाता है।",
     "img": "an orange flight recorder lying among debris on a sandy seabed, divers light", "badge": "दूर से दिखे", "color": "coral"},
    {"say": "ये इतना मज़बूत होता है कि भयानक टक्कर, आग और गहरे पानी का दबाव भी झेल लेता है। और पानी में ये आवाज़ वाले सिग्नल भी भेजता है।",
     "img": "a flight recorder being tested in fire in a lab", "title": "लगभग अटूट", "sub": "CRASH SURVIVABLE"},
    {"say": "तो इसे ब्लैक बॉक्स क्यों कहते हैं? इसकी एक कहानी पुरानी फ़ोटो फ़िल्म वाली रिकॉर्डिंग से जुड़ी है, पर पक्की वजह आज भी बहस का मुद्दा है।",
     "img": "old photographic film reels on a desk, vintage light", "badge": "नाम का राज़?", "color": "blue"},
    {"say": CTA, "img": "blurred airport night lights bokeh, soft and dreamy, empty center"}],
   "Flight recorder चमकीले नारंगी रंग का होता है ताकि हादसे के बाद आसानी से मिल सके। 'ब्लैक बॉक्स' नाम की असली वजह पर आज भी बहस है।")

ep("shahad", "शहद हज़ारों साल खराब क्यों नहीं होता? 🍯", "3000 साल का शहद?",
   ["food", "science", "history"], [
    {"say": "कभी सोचा है? मिस्र के प्राचीन मकबरों की खुदाई में हज़ारों साल पुराने शहद के बर्तन मिले, और कहा जाता है कि वो शहद आज भी खाने लायक था!",
     "img": "an ancient clay jar of honey inside an Egyptian tomb, torch light, golden glow"},
    {"say": "आख़िर शहद खराब क्यों नहीं होता?",
     "img": "golden honey dripping from a wooden dipper, macro, backlit", "badge": "राज़ क्या है?", "color": "yellow"},
    {"say": "पहली वजह, शहद में पानी बहुत कम और चीनी बहुत ज़्यादा होती है। बैक्टीरिया इसमें घुसे, तो उल्टा उनका ही पानी खिंच जाता है।",
     "img": "extreme macro of thick honey texture with sugar crystals", "chips": ["कम पानी", "ज़्यादा चीनी"]},
    {"say": "दूसरी, शहद हल्का अम्लीय होता है। और तीसरी, मधुमक्खियाँ इसमें एक एंज़ाइम मिलाती हैं, जिससे थोड़ी मात्रा में हाइड्रोजन पेरॉक्साइड बनता है, जो कीटाणुओं को रोकता है।",
     "img": "close-up of honey bees working on honeycomb cells", "title": "कुदरती कवच", "sub": "NATURAL PRESERVATIVE"},
    {"say": "बस शर्त एक है। ढक्कन बंद रखो, ताकि हवा की नमी अंदर न जाए। जमने लगे तो घबराओ मत, वो खराब नहीं हुआ।",
     "img": "a sealed glass jar of crystallized honey on a kitchen shelf", "badge": "जमा = खराब नहीं", "color": "green"},
    {"say": CTA, "img": "blurred warm golden honey-colored bokeh, soft and dreamy, empty center"}],
   "शहद में कम पानी, ज़्यादा चीनी, अम्लीयता और मधुमक्खियों के एंज़ाइम से बना hydrogen peroxide उसे खराब नहीं होने देते।")

ep("plane_khidki", "प्लेन की खिड़की में छोटा सा छेद क्यों होता है? ✈️", "खिड़की में छेद?",
   ["aviation", "design", "facts"], [
    {"say": "कभी सोचा है? हवाई जहाज़ की खिड़की में ये छोटा सा छेद क्यों होता है? कहीं ये ख़तरनाक तो नहीं?",
     "img": "close-up of an airplane window with the tiny breather hole visible, clouds outside, sunlight"},
    {"say": "दरअसल प्लेन की खिड़की में एक नहीं, तीन परतें होती हैं।",
     "img": "an airplane window seen at an angle showing multiple acrylic layers", "chips": ["बाहरी परत", "बीच की परत", "अंदर की परत"]},
    {"say": "ऊँचाई पर बाहर हवा का दबाव बहुत कम होता है, और अंदर ज़्यादा। ये पूरा दबाव सबसे बाहरी परत झेलती है।",
     "img": "an airplane wing above the clouds at high altitude, deep blue sky", "badge": "दबाव: बाहरी परत पर", "color": "blue"},
    {"say": "ये छोटा छेद बीच की परत में होता है। ये दबाव को बराबर रखता है, ताकि बीच वाली परत बैकअप की तरह तैयार रहे।",
     "img": "extreme macro of the small bleed hole in an airplane window pane", "title": "ब्रीदर होल", "sub": "BLEED HOLE"},
    {"say": "और एक बोनस काम, ये परतों के बीच नमी निकाल देता है, ताकि खिड़की पर धुंध न जमे और आप बाहर का नज़ारा देख सको।",
     "img": "clear airplane window view of a sunrise above the clouds", "badge": "धुंध नहीं जमती", "color": "green"},
    {"say": CTA, "img": "blurred sunrise sky bokeh above clouds, soft and dreamy, empty center"}],
   "प्लेन की खिड़की की बीच वाली परत में छोटा सा 'breather hole' दबाव बराबर रखता है और धुंध जमने से रोकता है।")

ep("pani_expiry", "पानी खराब नहीं होता, फिर बोतल पर एक्सपायरी क्यों? 💧", "पानी की एक्सपायरी?",
   ["water", "plastic", "health"], [
    {"say": "कभी सोचा है? पानी तो कभी खराब नहीं होता, फिर पानी की बोतल पर एक्सपायरी डेट क्यों लिखी होती है?",
     "img": "a plastic mineral water bottle on a table with a printed best before date, close-up"},
    {"say": "दरअसल वो तारीख़ पानी की कम, बोतल और पैकिंग की ज़्यादा है।",
     "img": "macro of a plastic bottle surface with condensation", "badge": "पानी नहीं, बोतल!", "color": "coral"},
    {"say": "प्लास्टिक की बोतल लंबे समय तक, ख़ासकर धूप और गर्मी में रखी रहे, तो उसके कुछ तत्व धीरे-धीरे पानी में आ सकते हैं, और स्वाद भी बदल सकता है।",
     "img": "plastic water bottles lying in hot sunlight on a car dashboard", "title": "धूप + प्लास्टिक", "sub": "HEAT & PLASTIC"},
    {"say": "प्लास्टिक पूरी तरह हवा-बंद भी नहीं होता। आस-पास की तेज़ गंध भी समय के साथ पानी में आ सकती है।",
     "img": "water bottles stored next to cleaning chemicals on a shelf", "chips": ["स्वाद बदले", "गंध आए"]},
    {"say": "इसीलिए बोतल वाला पानी ठंडी, छाँव वाली जगह पर रखो, और गाड़ी में धूप में पड़ी बोतल से बचो।",
     "img": "water bottles stored in a cool dark pantry shelf", "badge": "ठंडी, छाँव वाली जगह", "color": "green"},
    {"say": CTA, "img": "blurred cool blue water bokeh, soft and dreamy, empty center"}],
   "बोतल पर लिखी तारीख़ ज़्यादातर पैकिंग की गुणवत्ता के लिए है; धूप और गर्मी में प्लास्टिक से स्वाद और गुणवत्ता बदल सकती है।")

ep("barf_machli", "बर्फ़ न तैरती तो सारी मछलियाँ मर जातीं! 🧊🐟", "बर्फ़ न तैरती तो?",
   ["science", "nature", "water"], [
    {"say": "कभी सोचा है? अगर बर्फ़ पानी पर न तैरती, तो ठंडी जगहों की झीलों की लगभग सारी मछलियाँ मर जातीं!",
     "img": "a frozen mountain lake with a thick ice layer and dark water below, fish visible under the ice"},
    {"say": "लगभग हर चीज़ जमने पर भारी हो जाती है और नीचे बैठ जाती है। पर पानी उल्टा है।",
     "img": "an ice cube floating in a clear glass of water, studio light", "badge": "पानी उल्टा है!", "color": "coral"},
    {"say": "जमते वक़्त पानी के अणु एक जाली जैसी बनावट बना लेते हैं, जिसमें खाली जगह ज़्यादा होती है। इसलिए बर्फ़ पानी से हल्की होती है।",
     "img": "macro of ice crystal hexagonal structure, frosty blue light", "title": "हल्की बर्फ़", "sub": "LESS DENSE THAN WATER"},
    {"say": "सर्दी में झील ऊपर से जमती है, और बर्फ़ की ये परत कंबल की तरह नीचे के पानी को ठंड से बचाती है।",
     "img": "cross-section style view of a lake in winter with ice on top and liquid water below", "chips": ["ऊपर बर्फ़", "नीचे पानी", "मछलियाँ ज़िंदा"]},
    {"say": "अगर बर्फ़ डूबती, तो झीलें नीचे से ऊपर तक पूरी जम जातीं, और उनमें ज़िंदगी बचना बहुत मुश्किल होता।",
     "img": "fish swimming under a clear ice sheet in a lake, sunlight filtering", "badge": "बर्फ़ = कंबल", "color": "blue"},
    {"say": CTA, "img": "blurred icy blue bokeh, soft and dreamy, empty center"}],
   "पानी जमकर हल्का हो जाता है, इसलिए बर्फ़ ऊपर तैरती है और नीचे के पानी को जमने से बचाती है।")

ep("machis", "माचिस एक ही तरफ़ रगड़ने पर क्यों जलती है? 🔥", "दीवार पर क्यों नहीं जलती?",
   ["chemistry", "home", "safety"], [
    {"say": "कभी सोचा है? माचिस की तीली को दीवार पर रगड़ो, नहीं जलती। पर डिब्बी की उस भूरी पट्टी पर रगड़ो, तुरंत जल जाती है। क्यों?",
     "img": "a hand striking a matchstick on a matchbox side with a burst of flame, dark background, macro"},
    {"say": "क्योंकि आग का आधा सामान तीली में है, और आधा उस पट्टी में।",
     "img": "macro of match heads and the brown striking strip of a matchbox", "badge": "आधा-आधा राज़", "color": "coral"},
    {"say": "पट्टी में लाल फ़ॉस्फ़ोरस होता है, और तीली के सिरे पर ऐसा केमिकल जो ऑक्सीजन देता है।",
     "img": "extreme macro of red match heads lined up", "chips": ["पट्टी: लाल फ़ॉस्फ़ोरस", "तीली: ऑक्सीजन देने वाला"]},
    {"say": "रगड़ से गर्मी बनती है, फ़ॉस्फ़ोरस का थोड़ा हिस्सा तीली पर आता है और चिंगारी पैदा करता है, जो तीली के बाकी केमिकल को आग पकड़ा देती है।",
     "img": "high speed photo of a match igniting with sparks", "title": "सेफ़्टी माचिस", "sub": "SAFETY MATCH"},
    {"say": "इसे सेफ़्टी माचिस इसीलिए कहते हैं, क्योंकि जेब में गलती से रगड़ खाकर ये अपने आप नहीं जलती।",
     "img": "a closed matchbox on a wooden table, warm light", "badge": "इसलिए सेफ़्टी", "color": "green"},
    {"say": CTA, "img": "blurred warm candle flame bokeh, soft and dreamy, empty center"}],
   "सेफ़्टी माचिस में लाल फ़ॉस्फ़ोरस डिब्बी की पट्टी पर होता है, इसलिए तीली सिर्फ़ उसी पर रगड़ने से जलती है।")

ep("pyaz_aansu", "प्याज़ काटते वक़्त आँसू क्यों आते हैं? 🧅", "प्याज़ = आँसू क्यों?",
   ["kitchen", "chemistry", "food"], [
    {"say": "कभी सोचा है? प्याज़ काटते ही आँखों से आँसू क्यों बहने लगते हैं? प्याज़ का कोई बदला है क्या?",
     "img": "a person cutting an onion on a wooden board with teary eyes, kitchen light"},
    {"say": "असल में ये प्याज़ की अपनी सुरक्षा है।",
     "img": "a whole red onion split in half, macro, water droplets", "badge": "प्याज़ का हथियार", "color": "coral"},
    {"say": "जब आप प्याज़ काटते हो, तो उसकी कोशिकाएँ टूटती हैं, और उनके अंदर के केमिकल मिलकर एक तेज़ गैस बना देते हैं।",
     "img": "extreme macro of freshly cut onion layers releasing mist", "title": "जलन वाली गैस", "sub": "SYN-PROPANETHIAL-S-OXIDE"},
    {"say": "ये गैस हवा से उड़कर आपकी आँख तक पहुँचती है, आँख की नसें जलन महसूस करती हैं, और उसे धोने के लिए आँसू आने लगते हैं।",
     "img": "close-up of an eye with a tear drop, soft light", "chips": ["कोशिका टूटी", "गैस बनी", "आँसू आए"]},
    {"say": "जुगाड़? प्याज़ को काटने से पहले थोड़ी देर फ्रिज में रखो, और तेज़ धार वाला चाकू लो। कम कोशिकाएँ टूटेंगी, कम आँसू आएँगे।",
     "img": "a sharp chef knife slicing an onion cleanly, sharp detail", "badge": "ठंडा प्याज़ + तेज़ चाकू", "color": "green"},
    {"say": CTA, "img": "blurred warm kitchen bokeh lights, soft and dreamy, empty center"}],
   "प्याज़ काटने पर बनी syn-propanethial-S-oxide गैस आँखों में जलन करती है, इसलिए आँसू आते हैं।")

ep("jeans_jeb", "जींस में ये छोटी जेब क्यों होती है? 👖", "ये छोटी जेब क्यों?",
   ["fashion", "history", "design"], [
    {"say": "कभी सोचा है? जींस की बड़ी जेब के अंदर ये छोटी सी जेब क्यों होती है? इसमें तो कुछ आता भी नहीं!",
     "img": "close-up of the small coin pocket inside the front pocket of blue jeans with copper rivets"},
    {"say": "इसकी कहानी करीब डेढ़ सौ साल पुरानी है, अमेरिका के मज़दूरों और काउबॉय से जुड़ी।",
     "img": "vintage 1870s American workers in denim, sepia photo style", "title": "1870 का दौर", "sub": "THE WATCH POCKET"},
    {"say": "उस ज़माने में लोग कलाई घड़ी नहीं, जेब वाली घड़ी रखते थे। ये छोटी जेब उसी घड़ी के लिए बनी थी, ताकि वो टूटे नहीं।",
     "img": "an antique gold pocket watch on a chain resting on denim", "badge": "घड़ी की जेब!", "color": "coral"},
    {"say": "और जेब के कोनों पर ये तांबे के बटन? ये रिवेट हैं, जो भारी काम में जेब को फटने से बचाते थे।",
     "img": "macro of copper rivets on denim jeans pocket corners", "chips": ["छोटी जेब: घड़ी", "रिवेट: मज़बूती"]},
    {"say": "घड़ियाँ बदल गईं, पर जींस का ये डिज़ाइन आज भी वैसा ही है। अब इसमें सिक्के या चाबी रखो!",
     "img": "a coin and a small key in a jeans coin pocket, sunlight", "badge": "आज: सिक्के-चाबी", "color": "green"},
    {"say": CTA, "img": "blurred denim blue bokeh, soft and dreamy, empty center"}],
   "जींस की छोटी जेब 19वीं सदी में pocket watch के लिए बनी थी, और तांबे के rivets जेब को फटने से बचाते हैं।")

ep("keyboard_fj", "कीबोर्ड पर F और J पर उभार क्यों होता है? ⌨️", "F-J पर उभार क्यों?",
   ["tech", "computer", "design"], [
    {"say": "कभी सोचा है? आपके कीबोर्ड पर F और J बटन पर एक छोटा सा उभार क्यों होता है?",
     "img": "extreme macro of the F key on a keyboard showing the small raised bump, dramatic light"},
    {"say": "ये गलती नहीं, बहुत सोच-समझकर बनाया गया डिज़ाइन है।",
     "img": "a laptop keyboard close-up with soft backlight", "badge": "जानबूझकर!", "color": "coral"},
    {"say": "टाइपिंग सीखते वक़्त, उंगलियाँ बीच वाली लाइन पर रखी जाती हैं। बाएँ हाथ की तर्जनी F पर, और दाएँ हाथ की J पर।",
     "img": "hands resting on the home row of a keyboard, index fingers on F and J", "title": "होम रो", "sub": "HOME ROW"},
    {"say": "ये उभार उंगलियों को बिना देखे बता देते हैं कि आप सही जगह पर हो। इसी से लोग स्क्रीन देखते हुए तेज़ टाइप कर पाते हैं।",
     "img": "a person typing fast while looking at a monitor, keyboard in foreground", "chips": ["बिना देखे", "तेज़ टाइपिंग"]},
    {"say": "और बोनस, फ़ोन के डायल पैड या कई कीपैड में पाँच नंबर पर भी ऐसा ही उभार मिलता है।",
     "img": "macro of a number keypad with a raised dot on the 5 key", "badge": "5 पर भी!", "color": "green"},
    {"say": CTA, "img": "blurred blue tech office bokeh, soft and dreamy, empty center"}],
   "F और J पर उभार touch typing के लिए हैं, ताकि उंगलियाँ बिना देखे home row पर आ जाएँ।")

ep("plane_shade", "टेक-ऑफ़ के वक़्त खिड़की का शटर खुला क्यों रखवाते हैं? 🪟", "शटर खुला क्यों?",
   ["aviation", "safety", "travel"], [
    {"say": "कभी सोचा है? प्लेन के टेक-ऑफ़ और लैंडिंग के वक़्त एयर होस्टेस खिड़की का शटर खुला रखने को क्यों कहती है?",
     "img": "a flight attendant in an airplane aisle asking to open the window shade, cabin light"},
    {"say": "इसके पीछे सुरक्षा की दो बड़ी वजहें हैं।",
     "img": "an airplane window with the shade half open, runway lights outside", "chips": ["आँखें तैयार", "बाहर नज़र"]},
    {"say": "पहली, अगर कोई इमरजेंसी हो, तो आपकी आँखें पहले से बाहर की रोशनी के हिसाब से ढली रहें, ताकि बाहर निकलते वक़्त अंधेरा या चकाचौंध न लगे।",
     "img": "close-up of a human eye adjusting to bright light, cinematic", "badge": "आँखें पहले से तैयार", "color": "blue"},
    {"say": "दूसरी, क्रू और यात्री बाहर देख पाएँ। आग, धुआँ या कोई ख़तरा दिखे, तो तुरंत पता चले कि किस तरफ़ से बाहर निकलना सुरक्षित है।",
     "img": "view from an airplane window of the wing and engine during takeoff", "title": "हर सेकंड कीमती", "sub": "EVERY SECOND COUNTS"},
    {"say": "इसीलिए रात की फ़्लाइट में केबिन की लाइट भी धीमी कर देते हैं।",
     "img": "a dimmed airplane cabin at night with blue mood lighting", "badge": "लाइट भी धीमी", "color": "green"},
    {"say": CTA, "img": "blurred runway lights bokeh at night, soft and dreamy, empty center"}],
   "टेक-ऑफ़ और लैंडिंग पर शटर खुला रखने से इमरजेंसी में आँखें रोशनी के लिए तैयार रहती हैं और बाहर के ख़तरे दिखते हैं।")


# ---- Tight cut (Nov 20): viewers found the first version slow. ~70 words, answer by ~10 s, CTA 2 seconds.
CTA = "फॉलो करो, कभी सोचा!"
TIGHT = {
 "pahad_dal": ["पहाड़ों पर घंटों उबालो, फिर भी दाल कच्ची! क्यों?",
  "पानी उबल तो रहा है, पर उतना गरम नहीं।",
  "ऊपर हवा का दबाव कम होता है, तो पानी सौ से पहले ही उबल जाता है।",
  "लेह में तो करीब अट्ठासी डिग्री पर! इतनी गर्मी में दाल गलती ही नहीं।",
  "इसीलिए प्रेशर कुकर। दबाव बढ़ाओ, तापमान बढ़ाओ, दाल गल जाती है।"],
 "qr_fata": ["QR कोड आधा फटा, फिर भी पेमेंट हो गया! कैसे?",
  "क्योंकि QR में डेटा बैकअप के साथ लिखा होता है।",
  "इसे कहते हैं एरर करेक्शन। खराब हिस्से का डेटा बाकी हिस्से से वापस बन जाता है।",
  "सबसे मज़बूत लेवल पर, तीस प्रतिशत तक खराब कोड भी पढ़ लिया जाता है!",
  "और ये तीन बड़े चौकोर? कैमरे को बताते हैं, कोड कहाँ है और किस दिशा में।"],
 "train_pahiye": ["तेज़ रफ़्तार, तीखे मोड़, फिर भी ट्रेन के पहिए पटरी से फिसलते क्यों नहीं?",
  "राज़ अंदर वाला किनारा नहीं है।",
  "ट्रेन के पहिए तिरछे कटे होते हैं। अंदर मोटे, बाहर पतले।",
  "मोड़ पर बाहर वाला पहिया बड़े घेरे पर, अंदर वाला छोटे घेरे पर चलता है।",
  "और ट्रेन अपने आप वापस बीच में आ जाती है। बिना किसी स्टीयरिंग के!"],
 "note_500": ["जिस पाँच सौ के नोट को रोज़ छूते हो, उसमें छुपे हैं ये राज़!",
  "रोशनी में देखो, गांधी जी का वॉटरमार्क।",
  "झुकाओ, तो सुरक्षा धागा हरे से नीला!",
  "आँख के लेवल पर तिरछा करो, छुपा हुआ पाँच सौ। और बारीक अक्षरों में RBI।",
  "किनारे की उभरी लाइनें? ताकि जो देख नहीं सकते, छूकर पहचान लें।"],
 "petrol_pump": ["पेट्रोल पंप पर हमेशा क्यों कहते हैं, गाड़ी बंद करो?",
  "असली ख़तरा पेट्रोल नहीं, उसकी भाप है।",
  "टंकी भरते वक़्त भाप हवा में फैलती है, और एक चिंगारी काफ़ी है आग के लिए।",
  "चलता इंजन, गरम साइलेंसर, बिजली के सर्किट, सब चिंगारी या गर्मी दे सकते हैं।",
  "इसलिए इंजन बंद, और आग से दूरी। एक सेकंड की लापरवाही भारी पड़ सकती है।"],
 "matka": ["न बिजली, न फ्रिज, फिर मटके का पानी इतना ठंडा कैसे?",
  "मटके में बारीक छेद होते हैं, पानी रिसकर बाहर आता है।",
  "बाहर ये भाप बनकर उड़ता है, और साथ में अंदर की गर्मी ले जाता है।",
  "बिल्कुल वैसे, जैसे पसीना सूखने पर ठंडक लगती है।",
  "इसीलिए सूखी गर्मी में मटका सबसे ज़्यादा ठंडा करता है।"],
 "car_sheesha": ["कार की खिड़की का शीशा टूटे, तो नुकीले टुकड़े नहीं, छोटे दाने क्यों?",
  "क्योंकि ये टफ़न्ड ग्लास है।",
  "इसे बहुत गरम करके, ऊपर से अचानक ठंडा किया जाता है।",
  "ये कई गुना मज़बूत होता है, और टूटे तो छोटे दानों में, जो कम काटते हैं।",
  "पर सामने वाले शीशे में बीच में प्लास्टिक की परत होती है, ताकि टूटकर भी टिका रहे।"],
 "atm_pin": ["ATM पिन चार अंक का ही क्यों? पीछे है एक पत्नी की कहानी!",
  "पहला ATM, उन्नीस सौ सड़सठ, लंदन। बनाने वाले, जॉन शेफ़र्ड-बैरन।",
  "वो छह अंक चाहते थे। पर पत्नी बोलीं, मुझे तो चार ही याद रहते हैं।",
  "बस, चार अंक का पिन बन गया, और आज तक दुनिया इसी पर चल रही है।",
  "दस हज़ार कॉम्बिनेशन, और कुछ गलत कोशिशों पर कार्ड ब्लॉक। काफ़ी सुरक्षित।"],
 "lift_network": ["लिफ़्ट का दरवाज़ा बंद, और नेटवर्क गायब! क्यों?",
  "क्योंकि लिफ़्ट एक धातु का डिब्बा है।",
  "धातु मोबाइल की तरंगों को अंदर आने ही नहीं देती। इसे फ़ैराडे केज कहते हैं।",
  "इसी वजह से माइक्रोवेव की तरंगें बाहर नहीं आतीं।",
  "और लिफ़्ट में नेटवर्क मिले, तो समझो वहाँ सिग्नल बूस्टर लगा है।"],
 "plane_bijli": ["उड़ते प्लेन पर बिजली गिरे, तो अंदर बैठे लोगों का क्या होगा?",
  "ज़्यादातर बार, उन्हें पता भी नहीं चलता!",
  "बिजली प्लेन की बाहरी सतह से बहकर, दूसरी तरफ़ से निकल जाती है।",
  "अंदर केबिन सुरक्षित रहता है, और पंखों की छोटी छड़ें बचा चार्ज छोड़ देती हैं।",
  "हर प्लेन पर साल में करीब एक बार बिजली गिरती है। वो इसके लिए ही बने हैं।"],
 "black_box": ["प्लेन का ब्लैक बॉक्स काला होता ही नहीं, वो नारंगी होता है!",
  "ये उड़ान की हर बात रिकॉर्ड करता है। आवाज़, स्पीड, ऊँचाई।",
  "हादसे के बाद इसे जल्दी ढूँढना होता है, और नारंगी दूर से दिखता है।",
  "ये आग, टक्कर और गहरे पानी का दबाव झेल लेता है, और पानी में सिग्नल भी भेजता है।",
  "तो नाम ब्लैक बॉक्स क्यों? इसकी असली वजह पर आज भी बहस है!"],
 "shahad": ["मिस्र के मकबरों में हज़ारों साल पुराना शहद मिला, और कहते हैं वो खाने लायक था!",
  "शहद खराब क्यों नहीं होता?",
  "इसमें पानी बहुत कम, चीनी बहुत ज़्यादा। बैक्टीरिया का पानी ही खिंच जाता है।",
  "ऊपर से ये हल्का अम्लीय है, और मधुमक्खियों का एंज़ाइम कीटाणुओं को रोकता है।",
  "बस ढक्कन बंद रखो। और जम जाए, तो भी खराब नहीं हुआ।"],
 "plane_khidki": ["प्लेन की खिड़की में ये छोटा सा छेद क्यों? कहीं ख़तरा तो नहीं?",
  "खिड़की में एक नहीं, तीन परतें होती हैं।",
  "बाहर का कम दबाव, पूरी ताकत से सबसे बाहरी परत झेलती है।",
  "ये छेद बीच की परत में है, जो दबाव बराबर रखकर उसे बैकअप बनाए रखता है।",
  "बोनस, ये नमी निकालता है, ताकि खिड़की पर धुंध न जमे।"],
 "pani_expiry": ["पानी तो कभी खराब नहीं होता, फिर बोतल पर एक्सपायरी क्यों?",
  "वो तारीख़ पानी की कम, बोतल की ज़्यादा है।",
  "धूप और गर्मी में प्लास्टिक के कुछ तत्व पानी में आ सकते हैं, स्वाद बदल सकता है।",
  "आस-पास की तेज़ गंध भी धीरे-धीरे अंदर आ सकती है।",
  "तो बोतल छाँव में रखो, और धूप में पड़ी गाड़ी वाली बोतल से बचो।"],
 "barf_machli": ["बर्फ़ पानी पर न तैरती, तो झीलों की सारी मछलियाँ मर जातीं!",
  "हर चीज़ जमकर भारी होती है, पर पानी उल्टा है।",
  "जमते वक़्त इसकी बनावट में खाली जगह बढ़ती है, तो बर्फ़ हल्की हो जाती है।",
  "झील ऊपर से जमती है, और बर्फ़ नीचे के पानी को कंबल की तरह बचाती है।",
  "बर्फ़ डूबती, तो झीलें पूरी जम जातीं।"],
 "machis": ["माचिस दीवार पर नहीं जलती, पर डिब्बी पर तुरंत! क्यों?",
  "आग का आधा सामान तीली में है, आधा पट्टी में।",
  "पट्टी में लाल फ़ॉस्फ़ोरस, तीली में ऑक्सीजन देने वाला केमिकल।",
  "रगड़ से चिंगारी बनती है, और तीली जल उठती है।",
  "इसीलिए नाम सेफ़्टी माचिस। जेब में अपने आप नहीं जलती।"],
 "pyaz_aansu": ["प्याज़ काटते ही आँसू क्यों? प्याज़ का कोई बदला है क्या?",
  "ये प्याज़ का अपना हथियार है।",
  "काटते ही कोशिकाएँ टूटती हैं, और एक जलन वाली गैस बनती है।",
  "गैस आँख तक पहुँचती है, और उसे धोने के लिए आँसू आते हैं।",
  "जुगाड़, प्याज़ फ्रिज में ठंडा करो, और तेज़ चाकू लो।"],
 "jeans_jeb": ["जींस की ये छोटी सी जेब क्यों? इसमें तो कुछ आता ही नहीं!",
  "कहानी करीब डेढ़ सौ साल पुरानी है।",
  "तब कलाई घड़ी नहीं, जेब वाली घड़ी होती थी। ये जेब उसी के लिए थी।",
  "और ये तांबे के बटन? रिवेट, जो जेब को फटने से बचाते हैं।",
  "घड़ियाँ बदल गईं, डिज़ाइन नहीं। अब इसमें सिक्के रखो!"],
 "keyboard_fj": ["कीबोर्ड के F और J पर ये छोटा उभार क्यों?",
  "ये गलती नहीं, जानबूझकर बनाया गया है।",
  "टाइपिंग में बाएँ हाथ की उंगली F पर, दाएँ की J पर रहती है।",
  "उभार बिना देखे बता देता है कि उंगली सही जगह है। तभी लोग तेज़ टाइप करते हैं।",
  "बोनस, नंबर पैड के पाँच पर भी यही उभार होता है!"],
 "plane_shade": ["टेक-ऑफ़ पर खिड़की का शटर खुला क्यों रखवाते हैं?",
  "इसके पीछे सुरक्षा की दो वजहें हैं।",
  "इमरजेंसी हो, तो आँखें पहले से बाहर की रोशनी के लिए तैयार रहें।",
  "और बाहर आग या धुआँ दिखे, तो पता चले किस तरफ़ से निकलना है।",
  "इसीलिए रात में केबिन की लाइट भी धीमी कर देते हैं।"],
}
for e in E:
    lines = TIGHT[e["slug"]]
    assert len(lines) == len(e["scenes"]) - 1, e["slug"]
    for sc, ln in zip(e["scenes"], lines): sc["say"] = ln
    e["scenes"][-1]["say"] = CTA

assert len(E) == 20, len(E)
MOOD = {sl: m for m, v in {
    "energetic": "qr_fata train_pahiye car_sheesha keyboard_fj note_500 petrol_pump machis atm_pin",
    "mystery": "plane_bijli black_box plane_khidki plane_shade lift_network barf_machli"}.items() for sl in v.split()}
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "episodes")
os.makedirs(out, exist_ok=True)
for i, e in enumerate(E):
    d = START + datetime.timedelta(days=i // 2)   # two Shorts a day: 13:00 and 19:00 IST
    e["id"] = f"{i + 2:02d}_{e['slug']}"
    e["date"] = d.isoformat()
    e["time_ist"] = "13:00" if i % 2 == 0 else "19:00"
    tags = " ".join("#" + t for t in e["tags"])
    e["description"] = (f"{e['desc']}\n\nऐसी ही रोज़ की चीज़ों की छुपी वजह जानने के लिए @KabhiSochaOfficial को सब्सक्राइब करें 🔔\n\n"
                        f"#KabhiSocha #facts #hindifacts #didyouknow {tags} #shorts")
    e["title"] = e["title"] + " #shorts"
    e["mood"] = MOOD.get(e["slug"], "curious")   # picks the Viraj voice profile (see ks_run.VOICES)
    json.dump(e, open(os.path.join(out, e["id"] + ".json"), "w"), ensure_ascii=False, indent=1)
print("wrote", len(E), "episodes:", E[0]["date"], "->", E[-1]["date"])
