"""
Generative AI Agriculture Assistant Service.
Integrates with Google Gemini API when GEMINI_API_KEY is configured,
with a multilingual Agronomy Knowledge Engine supporting English + 12 Indian languages.
"""

LOCALIZED_RESPONSES = {
    "Hindi": {
        "disease": (
            "### पौधों के रोग प्रबंधन सलाह\n"
            "1. **प्रारंभिक जांच:** सटीक पहचान के लिए **Disease Detection** में पत्ते की फोटो अपलोड करें।\n"
            "2. **फफूंद/ब्लाइट नियंत्रण:** संक्रमित निचली पत्तियां हटाएं, शाम को ऊपर से सिंचाई न करें, और मैनकोज़ेब (2.5 ग्राम/लीटर) या ट्राईसाइक्लाज़ोल (0.6 ग्राम/लीटर) का छिड़काव करें।\n"
            "3. **रोकथाम:** पौधों के बीच उचित दूरी रखें और प्रमाणित रोग-मुक्त बीज का उपयोग करें।"
        ),
        "fertilizer": (
            "### मिट्टी पोषण और उर्वरक सलाह\n"
            "1. **मृदा परीक्षण:** **Fertilizer Guide** में अपने खेत का N-P-K और pH मान दर्ज करें।\n"
            "2. **यूरिया का विभाजन:** यूरिया को 2-3 किश्तों (बुवाई, कल्ले निकलते समय और फूल आने से पहले) में दें।\n"
            "3. **pH सुधार:** यदि pH < 5.5 है तो चूना/वर्मीकम्पोस्ट डालें; यदि pH > 7.8 है तो जिप्सम और जैविक खाद का उपयोग करें।"
        ),
        "irrigation": (
            "### स्मार्ट सिंचाई मार्गदर्शन\n"
            "1. **सही समय:** वाष्पीकरण कम करने के लिए सुबह (05:30–08:30) सिंचाई करें।\n"
            "2. **ड्रिप सिंचाई:** ड्रिप तकनीक से 35–50% पानी की बचत होती है और पत्तियों के रोग कम होते हैं।\n"
            "3. **मौसम जांच:** सिंचाई से पहले **Weather Monitor** में 5 दिन का बारिश पूर्वानुमान जरूर देखें।"
        ),
        "crop": (
            "### फसल और उपज बढ़ाने की सलाह\n"
            "1. **सही फसल चयन:** मिट्टी के NPK, pH और बारिश के अनुसार **AI Crop Advisor** का उपयोग करें।\n"
            "2. **उपज के मुख्य कारक:** बुवाई के पहले 30 दिनों में खरपतवार नियंत्रण और संतुलित NPK + जिंक/बोरॉन से उपज 15–25% तक बढ़ती है।\n"
            "3. **उपज अनुमान:** कटाई से पहले कुल उत्पादन जानने के लिए **Yield Prediction** चलाएं।"
        ),
        "general": (
            "### AgriSmart AI कृषि सहायक\n"
            "मैं आपकी इन विषयों में मदद कर सकता हूँ:\n"
            "- **फसल चयन:** मिट्टी के N-P-K, pH और मौसम के अनुसार सही फसल।\n"
            "- **रोग और कीट नियंत्रण:** पत्तियों के लक्षण और सुरक्षित उपचार।\n"
            "- **खाद और मिट्टी स्वास्थ्य:** यूरिया, डीएपी, एमओपी और जैविक खाद की मात्रा।\n"
            "- **स्मार्ट सिंचाई:** मिट्टी की नमी और मौसम के अनुसार पानी का समय।\n\n"
            "कृपया अपनी फसल या मिट्टी से जुड़ा कोई भी प्रश्न पूछें!"
        ),
    },
    "Gujarati": {
        "disease": (
            "### પાક રોગ વ્યવસ્થાપન માર્ગદર્શન\n"
            "1. **પ્રારંભિક નિદાન:** ચોક્કસ ઓળખ માટે **Disease Detection** માં પાનનો ફોટો અપલોડ કરો.\n"
            "2. **ફૂગ અને બ્લાઇટ નિયંત્રણ:** ચેપગ્રસ્ત નીચેના પાન દૂર કરો, સાંજે ઉપરથી પિયત ટાળો અને મેન્કોઝેબ (2.5 ગ્રામ/લિટર) અથવા ટ્રાયસાયક્લાઝોલ (0.6 ગ્રામ/લિટર) નો છંટકાવ કરો.\n"
            "3. **અટકાયત:** છોડ વચ્ચે યોગ્ય અંતર રાખો અને પ્રમાણિત રોગમુક્ત બિયારણ વાપરો."
        ),
        "fertilizer": (
            "### જમીન પોષણ અને ખાતર સલાહ\n"
            "1. **જમીન પરીક્ષણ:** **Fertilizer Guide** માં તમારા ખેતરના N-P-K અને pH મૂલ્યો દાખલ કરો.\n"
            "2. **યુરિયાનો વિભાજિત ઉપયોગ:** યુરિયાને 2-3 હપ્તામાં (પાયાના ખાતર તરીકે અને વૃદ્ધિ/ફૂલ અવસ્થામાં) આપો.\n"
            "3. **pH સુધારણા:** જો pH < 5.5 હોય તો ચૂનો/વર્મીકમ્પોસ્ટ અને pH > 7.8 હોય તો જીપ્સમ અને છાણિયું ખાતર ઉમેરો."
        ),
        "irrigation": (
            "### સ્માર્ટ સિંચાઈ માર્ગદર્શન\n"
            "1. **યોગ્ય સમય:** બાષ્પીભવન ઘટાડવા વહેલી સવારે (05:30–08:30) પિયત આપો.\n"
            "2. **ટપક સિંચાઈ:** ટપક પદ્ધતિથી 35–50% પાણીની બચત થાય છે અને પાનના રોગો ઘટે છે.\n"
            "3. **હવામાન તપાસ:** પિયત આપતા પહેલા **Weather Monitor** માં 5 દિવસની વરસાદની આગાહી તપાસો."
        ),
        "crop": (
            "### પાક અને ઉત્પાદન વધારવાની સલાહ\n"
            "1. **પાક પસંદગી:** તમારી જમીનના NPK, pH અને વરસાદ મુજબ **AI Crop Advisor** નો ઉપયોગ કરો.\n"
            "2. **ઉત્પાદન વધારો:** વાવણીના પ્રથમ 30 દિવસમાં નીંદણ નિયંત્રણ અને સંતુલિત NPK + સૂક્ષ્મ પોષકતત્વો (ઝિંક, બોરોન) થી 15–25% વધુ ઉપજ મળે છે.\n"
            "3. **ઉપજ આગાહી:** લણણી પહેલાં **Yield Prediction** દ્વારા અંદાજિત ટન ઉત્પાદન જાણો."
        ),
        "general": (
            "### AgriSmart AI કૃષિ સહાયક\n"
            "હું તમને આ બાબતોમાં મદદ કરી શકું છું:\n"
            "- **પાક પસંદગી:** જમીનના N-P-K, pH અને હવામાન મુજબ શ્રેષ્ઠ પાક.\n"
            "- **રોગ અને જીવાત નિયંત્રણ:** પાનના લક્ષણો અને સલામત દવાઓ.\n"
            "- **ખાતર અને જમીન:** યુરિયા, DAP, MOP અને સેન્દ્રિય ખાતરનું માપ.\n"
            "- **સ્માર્ટ સિંચાઈ:** જમીનના ભેજ અને વરસાદ મુજબ પાણીનું આયોજન.\n\n"
            "તમારા પાક અથવા જમીન વિશે કોઈ પણ પ્રશ્ન પૂછો!"
        ),
    },
    "Marathi": {
        "disease": (
            "### पीक रोग व्यवस्थापन मार्गदर्शन\n"
            "1. **अचूक निदान:** रोगाची ओळख करण्यासाठी **Disease Detection** मध्ये पानाचा फोटो अपलोड करा.\n"
            "2. **बुरशी नियंत्रण:** रोगग्रस्त खालची पाने काढा आणि मॅन्कोझेब (2.5 ग्रॅम/लिटर) किंवा ट्रायसायक्लाझोल (0.6 ग्रॅम/लिटर) फवारणी करा.\n"
            "3. **प्रतिबंध:** झाडांमध्ये योग्य अंतर ठेवा आणि प्रमाणित बियाणे वापरा."
        ),
        "fertilizer": (
            "### माती पोषण व खत सल्ला\n"
            "1. **माती परीक्षण:** **Fertilizer Guide** मध्ये N-P-K आणि pH मूल्ये भरा.\n"
            "2. **युरियाचे विभाजन:** युरिया 2-3 हप्त्यांमध्ये विभागून द्या.\n"
            "3. **pH सुधारणा:** आम्लधर्मी मातीसाठी चुना आणि अल्कधर्मी मातीसाठी जिप्सम व सेंद्रिय खत वापरा."
        ),
        "irrigation": (
            "### स्मार्ट सिंचन सल्ला\n"
            "1. **योग्य वेळ:** सकाळी लवकर (05:30–08:30) पाणी द्या.\n"
            "2. **ठिबक सिंचन:** ठिबक सिंचनामुळे 35–50% पाण्याची बचत होते.\n"
            "3. **हवामान:** सिंचनापूर्वी **Weather Monitor** वर 5 दिवसांचा अंदाज पहा."
        ),
        "crop": (
            "### पीक व उत्पन्न वाढीचा सल्ला\n"
            "1. **पीक निवड:** **AI Crop Advisor** वापरून योग्य पीक निवडा.\n"
            "2. **उत्पन्न वाढ:** वेळेवर तण नियंत्रण आणि संतुलित NPK मुळे उत्पन्न 15–25% वाढते."
        ),
        "general": (
            "### AgriSmart AI कृषी सहाय्यक\n"
            "मी तुम्हाला पीक निवड, रोग नियंत्रण, खत व्यवस्थापन आणि स्मार्ट सिंचनासाठी मदत करू शकतो. तुमचा प्रश्न विचारा!"
        ),
    },
    "Punjabi": {
        "disease": "### ਫ਼ਸਲ ਰੋਗ ਪ੍ਰਬੰਧਨ\n1. **ਜਾਂਚ:** **Disease Detection** ਵਿੱਚ ਪੱਤੇ ਦੀ ਫੋਟੋ ਅਪਲੋਡ ਕਰੋ।\n2. **ਇਲਾਜ:** ਪ੍ਰਭਾਵਿਤ ਪੱਤੇ ਹਟਾਓ ਅਤੇ ਮੈਨਕੋਜ਼ੇਬ (2.5 ਗ੍ਰਾਮ/ਲੀਟਰ) ਦਾ ਛਿੜਕਾਅ ਕਰੋ।",
        "fertilizer": "### ਖਾਦ ਅਤੇ ਮਿੱਟੀ ਸਲਾਹ\n1. **ਮਿੱਟੀ ਟੈਸਟ:** **Fertilizer Guide** ਵਿੱਚ N-P-K ਅਤੇ pH ਦਰਜ ਕਰੋ।\n2. **ਯੂਰੀਆ:** ਯੂਰੀਆ 2-3 ਕਿਸ਼ਤਾਂ ਵਿੱਚ ਪਾਓ ਅਤੇ ਜੈਵਿਕ ਖਾਦ ਦੀ ਵਰਤੋਂ ਕਰੋ।",
        "irrigation": "### ਸਮਾਰਟ ਸਿੰਚਾਈ ਸਲਾਹ\n1. ਸਵੇਰੇ ਜਲਦੀ (05:30–08:30) ਸਿੰਚਾਈ ਕਰੋ।\n2. ਤੁਪਕਾ ਸਿੰਚਾਈ ਨਾਲ 35–50% ਪਾਣੀ ਬਚਦਾ ਹੈ।",
        "crop": "### ਫ਼ਸਲ ਅਤੇ ਝਾੜ ਸਲਾਹ\nਸਹੀ ਫ਼ਸਲ ਚੁਣਨ ਲਈ **AI Crop Advisor** ਅਤੇ ਝਾੜ ਜਾਣਨ ਲਈ **Yield Prediction** ਵਰਤੋ।",
        "general": "### AgriSmart AI ਖੇਤੀ ਸਹਾਇਕ\nਮੈਂ ਫ਼ਸਲ ਚੋਣ, ਰੋਗ, ਖਾਦ ਅਤੇ ਸਿੰਚਾਈ ਬਾਰੇ ਤੁਹਾਡੀ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ। ਆਪਣਾ ਸਵਾਲ ਪੁੱਛੋ!",
    },
    "Tamil": {
        "disease": "### பயிர் நோய் மேலாண்மை\n1. **கண்டறிதல்:** **Disease Detection** பகுதியில் இலைப் படத்தை பதிவேற்றவும்.\n2. **சிகிச்சை:** பாதிக்கப்பட்ட இலைகளை அகற்றி மான்கோசெப் (2.5 கி/லி) தெளிக்கவும்.",
        "fertilizer": "### மண் வளம் & உர ஆலோசனை\n1. **Fertilizer Guide** இல் N-P-K மற்றும் pH மதிப்புகளை உள்ளிடவும்.\n2. யூரியாவை 2-3 முறை பிரித்து இடவும்.",
        "irrigation": "### ஸ்மார்ட் நீர்ப்பாசன ஆலோசனை\n1. அதிகாலை (05:30–08:30) பாசனம் செய்யவும்.\n2. சொட்டு நீர்ப்பாசனம் 35–50% நீரை சேமிக்கும்.",
        "crop": "### பயிர் & மகசூல் ஆலோசனை\nசிறந்த பயிரை தேர்ந்தெடுக்க **AI Crop Advisor** மற்றும் மகசூலை கணிக்க **Yield Prediction** பயன்படுத்தவும்.",
        "general": "### AgriSmart AI வேளாண் உதவியாளர்\nபயிர் தேர்வு, நோய் கட்டுப்பாடு, உரம் மற்றும் நீர்ப்பாசனம் குறித்து உங்கள் கேள்வியைக் கேளுங்கள்!",
    },
    "Telugu": {
        "disease": "### పంట వ్యాధి నిర్వహణ\n1. **నిర్ధారణ:** **Disease Detection** లో ఆకు ఫోటోను అప్‌లోడ్ చేయండి.\n2. **చికిత్స:** సోకిన ఆకులను తొలగించి మాంకోజెబ్ (2.5 గ్రా/లీ) పిచికారీ చేయండి.",
        "fertilizer": "### ఎరువుల సలహా\n1. **Fertilizer Guide** లో N-P-K మరియు pH విలువలు నమోదు చేయండి.\n2. యూరియాను 2-3 దశల్లో వేయండి.",
        "irrigation": "### స్మార్ట్ నీటిపారుదల సలహా\n1. ఉదయాన్నే (05:30–08:30) నీరు పెట్టండి.\n2. డ్రిప్ ఇరిగేషన్ ద్వారా 35–50% నీరు ఆదా అవుతుంది.",
        "crop": "### పంట & దిగుబడి సలహా\nసరైన పంట కోసం **AI Crop Advisor** మరియు దిగుబడి కోసం **Yield Prediction** ఉపయోగించండి.",
        "general": "### AgriSmart AI వ్యవసాయ సహాయకుడు\nపంట ఎంపిక, తెగుళ్ల నివారణ, ఎరువులు మరియు నీటిపారుదల గురించి అడగండి!",
    },
    "Kannada": {
        "disease": "### ಬೆಳೆ ರೋಗ ನಿರ್ವಹಣೆ\n1. **ಪತ್ತೆ:** **Disease Detection** ನಲ್ಲಿ ಎಲೆಯ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.\n2. **ಚಿಕಿತ್ಸೆ:** ಸೋಂಕಿತ ಎಲೆಗಳನ್ನು ತೆಗೆದು ಮ್ಯಾಂಕೋಜೆಬ್ (2.5 ಗ್ರಾಂ/ಲೀ) ಸಿಂಪಡಿಸಿ.",
        "fertilizer": "### ರಸಗೊಬ್ಬರ ಸಲಹೆ\n1. **Fertilizer Guide** ನಲ್ಲಿ N-P-K ಮತ್ತು pH ದಾಖಲಿಸಿ.\n2. ಯೂರಿಯಾವನ್ನು 2-3 ಹಂತಗಳಲ್ಲಿ ನೀಡಿ.",
        "irrigation": "### ಸ್ಮಾರ್ಟ್ ನೀರಾವರಿ ಸಲಹೆ\n1. ಬೆಳಿಗ್ಗೆ (05:30–08:30) ನೀರು ಹಾಯಿಸಿ.\n2. ಹನಿ ನೀರಾವರಿಯಿಂದ 35–50% ನೀರು ಉಳಿತಾಯವಾಗುತ್ತದೆ.",
        "crop": "### ಬೆಳೆ ಮತ್ತು ಇಳುವರಿ ಸಲಹೆ\nಉತ್ತಮ ಬೆಳೆ ಆಯ್ಕೆಗೆ **AI Crop Advisor** ಮತ್ತು ಇಳುವರಿಗೆ **Yield Prediction** ಬಳಸಿ.",
        "general": "### AgriSmart AI ಕೃಷಿ ಸಹಾಯಕ\nಬೆಳೆ ಆಯ್ಕೆ, ರೋಗ ನಿಯಂತ್ರಣ, ಗೊಬ್ಬರ ಮತ್ತು ನೀರಾವರಿ ಬಗ್ಗೆ ಕೇಳಿ!",
    },
    "Bengali": {
        "disease": "### ফসলের রোগ ব্যবস্থাপনা\n1. **শনাক্তকরণ:** **Disease Detection**-এ পাতার ছবি আপলোড করুন।\n2. **প্রতিকার:** আক্রান্ত পাতা সরিয়ে ম্যানকোজেব (2.5 গ্রাম/লিটার) স্প্রে করুন।",
        "fertilizer": "### সার ও মাটি পরামর্শ\n1. **Fertilizer Guide**-এ N-P-K ও pH দিন।\n2. ইউরিয়া 2-3 কিস্তিতে প্রয়োগ করুন।",
        "irrigation": "### স্মার্ট সেচ নির্দেশিকা\n1. ভোরে (05:30–08:30) সেচ দিন।\n2. ড্রিপ সেচে 35–50% জল সাশ্রয় হয়।",
        "crop": "### ফসল ও ফলন পরামর্শ\nসঠিক ফসলের জন্য **AI Crop Advisor** এবং ফলনের জন্য **Yield Prediction** ব্যবহার করুন।",
        "general": "### AgriSmart AI কৃষি সহায়ক\nফসল নির্বাচন, রোগ দমন, সার ও সেচ সম্পর্কে আপনার প্রশ্ন জিজ্ঞাসা করুন!",
    },
    "Malayalam": {
        "disease": "### വിള രോഗ നിയന്ത്രണം\n1. **പരിശോധന:** **Disease Detection**-ൽ ഇലയുടെ ചിത്രം അപ്‌ലോഡ് ചെയ്യുക.\n2. **ചികിത്സ:** രോഗബാധിതമായ ഇലകൾ മാറ്റി മാങ്കോസെബ് (2.5 ഗ്രാം/ലിറ്റർ) തളിക്കുക.",
        "fertilizer": "### വളം & മണ്ണ് ഉപദേശം\n1. **Fertilizer Guide**-ൽ N-P-K, pH എന്നിവ നൽകുക.\n2. യൂറിയ 2-3 തവണകളായി നൽകുക.",
        "irrigation": "### സ്മാർട്ട് ജലസേചനം\n1. അതിരാവിലെ (05:30–08:30) നനയ്ക്കുക.\n2. തുള്ളിനനയിലൂടെ 35–50% വെള്ളം ലാഭിക്കാം.",
        "crop": "### വിള & വിളവ് ഉപദേശം\nമികച്ച വിളയ്ക്കായി **AI Crop Advisor**, വിളവ് അറിയാൻ **Yield Prediction** ഉപയോഗിക്കുക.",
        "general": "### AgriSmart AI കൃഷി സഹായി\nവിളകൾ, രോഗങ്ങൾ, വളം, ജലസേചനം എന്നിവയെക്കുറിച്ച് ചോദിക്കുക!",
    },
    "Odia": {
        "disease": "### ଫସଲ ରୋଗ ପରିଚାଳନା\n1. **Disease Detection** ରେ ପତ୍ରର ଫଟୋ ଅପଲୋଡ୍ କରନ୍ତୁ।\n2. ଆକ୍ରାନ୍ତ ପତ୍ର କାଢ଼ି ମ୍ୟାନକୋଜେବ୍ (2.5 ଗ୍ରାମ/ଲିଟର) ସ୍ପ୍ରେ କରନ୍ତୁ।",
        "fertilizer": "### ସାର ଓ ମାଟି ପରାମର୍ଶ\n1. **Fertilizer Guide** ରେ N-P-K ଓ pH ଦିଅନ୍ତୁ।\n2. ୟୁରିଆକୁ 2-3 କିସ୍ତିରେ ପ୍ରୟୋଗ କରନ୍ତୁ।",
        "irrigation": "### ସ୍ମାର୍ଟ ଜଳସେଚନ\n1. ସକାଳୁ (05:30–08:30) ପାଣି ଦିଅନ୍ତୁ।\n2. ଡ୍ରିପ୍ ଜଳସେଚନରେ 35–50% ଜଳ ସଞ୍ଚୟ ହୁଏ।",
        "crop": "### ଫସଲ ଓ ଅମଳ ପରାମର୍ଶ\nସଠିକ୍ ଫସଲ ପାଇଁ **AI Crop Advisor** ଏବଂ ଅମଳ ପାଇଁ **Yield Prediction** ବ୍ୟବହାର କରନ୍ତୁ।",
        "general": "### AgriSmart AI କୃଷି ସହାୟକ\nଫସଲ, ରୋଗ, ସାର ଓ ଜଳସେଚନ ବିଷୟରେ ପଚାରନ୍ତୁ!",
    },
    "Assamese": {
        "disease": "### শস্যৰ ৰোগ ব্যৱস্থাপনা\n1. **Disease Detection**-ত পাতৰ ফটো আপলোড কৰক।\n2. আক্ৰান্ত পাত আঁতৰাই মেনকোজেব (2.5 গ্ৰাম/লিটাৰ) স্প্ৰে কৰক।",
        "fertilizer": "### সাৰ আৰু মাটিৰ পৰামৰ্শ\n1. **Fertilizer Guide**-ত N-P-K আৰু pH দিয়ক।\n2. ইউৰিয়া 2-3 বাৰত ভাগ কৰি দিয়ক।",
        "irrigation": "### স্মাৰ্ট জলসিঞ্চন\n1. পুৱা (05:30–08:30) পানী দিয়ক।\n2. ড্ৰিপ জলসিঞ্চনত 35–50% পানী ৰাহি হয়।",
        "crop": "### শস্য আৰু উৎপাদন পৰামৰ্শ\nসঠিক শস্যৰ বাবে **AI Crop Advisor** আৰু উৎপাদনৰ বাবে **Yield Prediction** ব্যৱহাৰ কৰক।",
        "general": "### AgriSmart AI কৃষি সহায়ক\nশস্য, ৰোগ, সাৰ আৰু জলসিঞ্চনৰ বিষয়ে যিকোনো প্ৰশ্ন সোধক!",
    },
    "Urdu": {
        "disease": "### فصل کی بیماریوں کا انتظام\n1. **تشخیص:** **Disease Detection** میں پتے کی تصویر اپ لوڈ کریں۔\n2. **علاج:** متاثرہ پتے ہٹائیں اور مینکوزیب (2.5 گرام فی لیٹر) کا اسپرے کریں۔",
        "fertilizer": "### کھاد اور مٹی کا مشورہ\n1. **Fertilizer Guide** میں N-P-K اور pH درج کریں۔\n2. یوریا کو 2-3 اقساط میں استعمال کریں۔",
        "irrigation": "### اسمارٹ آبپاشی\n1. صبح سویرے (05:30–08:30) آبپاشی کریں۔\n2. ڈرپ ایریگیشن سے 35–50% پانی کی بچت ہوتی ہے۔",
        "crop": "### فصل اور پیداوار کا مشورہ\nبہترین فصل کے لیے **AI Crop Advisor** اور پیداوار کے لیے **Yield Prediction** استعمال کریں۔",
        "general": "### AgriSmart AI زرعی اسسٹنٹ\nفصل، بیماری، کھاد اور آبپاشی کے بارے میں کوئی بھی سوال پوچھیں!",
    },
}


def _detect_topic(prompt: str) -> str:
    q = prompt.lower()
    if any(k in q for k in ("blight", "rust", "blast", "disease", "fungus", "spot", "leaf", "रोग", "રોગ", "रोग", "ਰੋਗ", "நோய்", "వ్యాధి", "ರೋಗ", "রোগ", "രോഗ", "ରୋଗ", "ৰোগ", "بیماری")):
        return "disease"
    if any(k in q for k in ("fertilizer", "urea", "dap", "mop", "npk", "nitrogen", "phosphorus", "potassium", "soil", "खाद", "उर्वरक", "ખાતર", "खत", "ਖਾਦ", "உரம்", "ఎరువు", "ಗೊಬ್ಬರ", "সার", "വളം", "ସାର", "সাৰ", "کھاد")):
        return "fertilizer"
    if any(k in q for k in ("irrigat", "water", "moisture", "drip", "drought", "सिंचाई", "સિંચાઈ", "पियत", "सिंचन", "ਸਿੰਚਾਈ", "பாசனம்", "నీటి", "ನೀರಾವರಿ", "সেচ", "ജലസേചനം", "ଜଳସେଚନ", "জলসিঞ্চন", "آبپاشی")):
        return "irrigation"
    if any(k in q for k in ("yield", "harvest", "production", "crop", "sow", "plant", "फसल", "उपज", "પાક", "ઉપજ", "पीक", "ਫ਼ਸਲ", "பயிர்", "పంట", "ಬೆಳೆ", "ফসল", "വിള", "ଫସଲ", "শস্য", "فصل")):
        return "crop"
    return "general"


def _agronomy_fallback(prompt: str, language: str = "English") -> str:
    topic = _detect_topic(prompt)
    if language in LOCALIZED_RESPONSES:
        return LOCALIZED_RESPONSES[language][topic]

    if topic == "disease":
        return (
            "### Plant Disease Management Guidance\n"
            "1. **Early Diagnosis:** Upload a clear leaf photo in **Disease Detection** to classify the pathogen.\n"
            "2. **Fungal Blight / Blast Control:** Remove heavily infected lower leaves, avoid overhead irrigation in the evening, "
            "and apply targeted fungicides (e.g., Mancozeb 2.5 g/L or Tricyclazole 0.6 g/L).\n"
            "3. **Prevention:** Maintain proper plant spacing and rotate crops."
        )
    if topic == "fertilizer":
        return (
            "### Soil Nutrition & Fertilizer Advisory\n"
            "1. **Soil Testing First:** Enter your exact N-P-K and pH values in **Fertilizer Guide**.\n"
            "2. **Split Nitrogen:** Apply Urea in 2–3 split doses (basal, vegetative, and pre-flowering).\n"
            "3. **pH Correction:** If soil pH < 5.5, add agricultural lime/vermicompost; if pH > 7.8, apply gypsum and organic compost."
        )
    if topic == "irrigation":
        return (
            "### Smart Irrigation Guidance\n"
            "1. **Timing:** Irrigate during early morning (05:30–08:30) to minimize evaporation loss.\n"
            "2. **Drip Efficiency:** Drip irrigation saves 35–50% water and lowers foliar disease risk.\n"
            "3. **Weather Check:** Check **Weather Monitor** 5-day rain forecast before irrigating."
        )
    if topic == "crop":
        return (
            "### Precision Crop & Yield Optimization\n"
            "1. **Crop Selection:** Use **AI Crop Advisor** to match your soil NPK, pH, and rainfall.\n"
            "2. **Yield Drivers:** Early weed control and balanced NPK + Zinc/Boron improve yield by 15–25%.\n"
            "3. **Forecasting:** Run **Yield Prediction** to estimate total metric tons before harvest."
        )
    return (
        "### AgriSmart AI Agronomy Assistant\n"
        "I can help you with:\n"
        "- **Crop Selection:** Matching crops to your soil N-P-K, pH, temperature, and rainfall.\n"
        "- **Disease & Pest Control:** Identifying leaf symptoms and recommending safe treatments.\n"
        "- **Fertilizer & Soil Health:** Balancing Urea, DAP, MOP, and organic compost.\n"
        "- **Smart Irrigation:** Scheduling water based on soil moisture and weather forecasts.\n\n"
        "Ask a specific question about your crop, soil values, or symptoms!"
    )


def ask_assistant(prompt: str, api_key: str = "", context: str = "", language: str = "English") -> dict:
    system_instruction = (
        "You are AgriSmart AI, an expert precision agriculture and agronomy assistant. "
        f"Always respond in {language} using clear, practical, scientifically accurate advice for farmers. "
        "Use bullet points and actionable dosages/steps when relevant."
    )
    full_prompt = f"{context}\n\nFarmer Question ({language}): {prompt}".strip() if context else prompt

    if api_key:
        try:
            from google import genai
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=full_prompt,
                config={"system_instruction": system_instruction},
            )
            if response and response.text:
                return {"reply": response.text.strip(), "provider": f"Google Gemini API ({language})"}
        except Exception:
            pass

    return {"reply": _agronomy_fallback(prompt, language), "provider": f"AgriSmart Agronomy Engine ({language})"}
