"""Offline interface languages, native-script keyboards and language identifiers."""

# English and the 22 languages in the Eighth Schedule of the Constitution of India.
# The audio processor advertises its own, separate language capabilities.
LANGUAGES = {
    "en": ("English", "Latin", "eng_Latn"),
    "as": ("অসমীয়া · Assamese", "Bengali", "asm_Beng"),
    "bn": ("বাংলা · Bengali", "Bengali", "ben_Beng"),
    "brx": ("बड़ो · Bodo", "Devanagari", "brx_Deva"),
    "doi": ("डोगरी · Dogri", "Devanagari", "doi_Deva"),
    "gu": ("ગુજરાતી · Gujarati", "Gujarati", "guj_Gujr"),
    "hi": ("हिन्दी · Hindi", "Devanagari", "hin_Deva"),
    "kn": ("ಕನ್ನಡ · Kannada", "Kannada", "kan_Knda"),
    "ks": ("کٲشُر · Kashmiri", "Arabic", "kas_Arab"),
    "kok": ("कोंकणी · Konkani", "Devanagari", "gom_Deva"),
    "mai": ("मैथिली · Maithili", "Devanagari", "mai_Deva"),
    "ml": ("മലയാളം · Malayalam", "Malayalam", "mal_Mlym"),
    "mni": ("ꯃꯤꯇꯩꯂꯣꯟ · Manipuri", "Meitei", "mni_Mtei"),
    "mr": ("मराठी · Marathi", "Devanagari", "mar_Deva"),
    "ne": ("नेपाली · Nepali", "Devanagari", "npi_Deva"),
    "or": ("ଓଡ଼ିଆ · Odia", "Odia", "ory_Orya"),
    "pa": ("ਪੰਜਾਬੀ · Punjabi", "Gurmukhi", "pan_Guru"),
    "sa": ("संस्कृतम् · Sanskrit", "Devanagari", "san_Deva"),
    "sat": ("ᱥᱟᱱᱛᱟᱲᱤ · Santali", "Ol Chiki", "sat_Olck"),
    "sd": ("سنڌي · Sindhi", "Arabic", "snd_Arab"),
    "ta": ("தமிழ் · Tamil", "Tamil", "tam_Taml"),
    "te": ("తెలుగు · Telugu", "Telugu", "tel_Telu"),
    "ur": ("اُردُو · Urdu", "Arabic", "urd_Arab"),
}

KEYS = {
    "Latin": ("qwertyuiop", "asdfghjkl", "zxcvbnm"),
    "Bengali": ("অআইঈউঊঋএঐওঔ", "কখগঘঙচছজঝঞ", "টঠডঢণতথদধন", "পফবভমযরলশষসহ"),
    "Devanagari": ("अआइईउऊऋएऐओऔ", "कखगघङचछजझञ", "टठडढणतथदधन", "पफबभमयरलवशषसह"),
    "Gujarati": ("અઆઇઈઉઊઋએઐઓઔ", "કખગઘઙચછજઝઞ", "ટઠડઢણતથદધન", "પફબભમયરલવશષસહ"),
    "Kannada": ("ಅಆಇಈಉಊಋಎಏಐಒಓಔ", "ಕಖಗಘಙಚಛಜಝಞ", "ಟಠಡಢಣತಥದಧನ", "ಪಫಬಭಮಯರಲವಶಷಸಹಳ"),
    "Malayalam": ("അആഇഈഉഊഋഎഏഐഒഓഔ", "കഖഗഘങചഛജഝഞ", "ടഠഡഢണതഥദധന", "പഫബഭമയരലവശഷസഹ"),
    "Meitei": ("ꯀꯁꯂꯃꯄꯅꯆꯇꯈ", "ꯉꯊꯋꯌꯍꯎꯏꯐꯑ", "ꯒꯓꯔꯕꯖꯗꯘꯙꯚ"),
    "Odia": ("ଅଆଇଈଉଊଋଏଐଓଔ", "କଖଗଘଙଚଛଜଝଞ", "ଟଠଡଢଣତଥଦଧନ", "ପଫବଭମଯରଲଵଶଷସହ"),
    "Gurmukhi": ("ੳਅੲਸਹਕਖਗਘਙ", "ਚਛਜਝਞਟਠਡਢਣ", "ਤਥਦਧਨਪਫਬਭਮ", "ਯਰਲਵੜਸ਼ਖ਼ਗ਼ਜ਼ਫ਼ਲ਼"),
    "Ol Chiki": ("ᱚᱛᱜᱝᱞᱟᱠᱡᱢᱣ", "ᱤᱥᱦᱧᱨᱩᱪᱫᱬᱭ", "ᱮᱯᱰᱱᱲᱳᱴᱵᱶᱷ"),
    "Arabic": ("ااآبپتٹثجچحخ", "دڈذرڑزژسشصض", "طظعغفقکگلم", "نںوہھءیئے"),
    "Tamil": ("அஆஇஈஉஊஎஏஐஒஓஔ", "கஙசஞடணதநபமய", "ரலவழளறனஜஷஸஹ"),
    "Telugu": ("అఆఇఈఉఊఋఎఏఐఒఓఔ", "కఖగఘఙచఛజఝఞ", "టఠడఢణతథదధన", "పఫబభమయరలవశషసహళ"),
}
MARKS = {
    "Bengali": ("ািীুূৃেৈোৌ", "্ংঃঁড়ঢ়য়ৎৰৱ"),
    "Devanagari": ("ािीुूृेैोौ", "्ंःँ़ॅॉळऴऱऽॐ"),
    "Gujarati": ("ાિીુૂૃેૈોૌ", "્ંઃઁ઼ૅૉળ"),
    "Kannada": ("ಾಿೀುೂೃೆೇೈೊೋೌ", "್ಂಃ಼ಌೠ"),
    "Malayalam": ("ാിീുൂൃെേൈൊോൗ", "്ംഃൺൻർൽൾൿളഴറ"),
    "Meitei": ("ꯛꯜꯝꯞꯟꯠꯡꯢ", "ꯣꯤꯥꯦꯧꯨꯩꯪ꯫꯭"),
    "Odia": ("ାିୀୁୂୃେୈୋୌ", "୍ଂଃଁ଼ଳୟଡ଼ଢ଼ୱ"),
    "Gurmukhi": ("ਾਿੀੁੂੇੈੋੌ", "੍ੰਂੱ਼ੴ"),
    "Ol Chiki": ("ᱸᱹᱺᱻᱼᱽ᱾᱿", "᱐᱑᱒᱓᱔᱕᱖᱗᱘᱙"),
    "Arabic": ("ٻڀٿٺٽٽيپڦڄڃڇ", "ڏڌڊڍڙڳڱڻڪڤہھ", "ٲۍېۆؤۄؠۂئء", "ًٌٍَُِّْٰ"),
    "Tamil": ("ாிீுூெேைொோௌ", "்ஃௐ"),
    "Telugu": ("ాిీుూృెేైొోౌ", "్ంఃఁఱళౠ"),
}
