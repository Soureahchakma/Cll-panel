import asyncio
import requests
import random
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup, CopyTextButton
from telegram.error import TelegramError
import re
import html
import time
import os
from dotenv import load_dotenv

load_dotenv()

# --- CONFIGURATION ---
API_URL = 'https://www.calltimepanel.com/smsreport/'
API_TOKEN = '2_40f96ag32H7NzcxMQoy5bn3e8297'
BOT_TOKEN = '8683386539:AAGzoBRUDHMudIQp19TnvFVIBJw544j5PZM'
TARGET_CHAT = '-1003953016089'
DELETE_AFTER_SECONDS = 300

bot = Bot(token=BOT_TOKEN)

# Rate limiting variables
message_queue = asyncio.Queue()
is_processing = False
last_message_time = 0
MIN_MESSAGE_INTERVAL = 3  # 3 seconds between messages

# --- CUSTOM EMOJI IDs ---
SENDER_EMOJI = {
    "fb": "6107162307698106339",
    "facebook": "6107162307698106339",
    "ig": "6107332693345705454",
    "instagram": "6107332693345705454",
    "tiktok": "6107280329104433627",
    "tg": "6107440213556994613",
    "telegram": "6107440213556994613",
    "wp": "6107152064201105172",
    "whatsapp": "6107152064201105172",
    "whatsapp business": "6107152064201105172",
    "imo": "6107319945882772766",
    "snapchat": "6109389278305852724",
    "twitter": "6107213671212000103",
    "x": "6107213671212000103",
    "reddit": "6109493830694738598",
    "pinterest": "6107112395883160543",
    "discord": "6109351521248353788",
    "twitch": "6107213671212000103",
    "line": "5399818044866327279",
    "wechat": "5782757599560602950",
    "viber": "6106986055125179755",
    "signal": "6107319945882772766",
    "linkedin": "6224222994265279792",
    "apple": "6109619089120959414",
    "google": "6143234891908656212",
    "microsoft": "6109572647639588418",
    "teams": "6109402073013428324",
    "slack": "6107441910069075144",
    "skype": "6109402073013428324",
    "zoom": "6107255469833722867",
    "github": "6106993309324942004",
    "notion": "5336879280578138635",
    "chatgpt": "6106884028177063246",
    "canva": "5111661409008092227",
    "figma": "6107415569034650400",
    "dropbox": "5336879280578138635",
    "binance": "6231213165208673862",
    "bybit": "5348372939479751825",
    "paypal": "6107246867014229921",
    "payoneer": "6109514790135143321",
    "wise": "6107210364087180894",
    "bkash": "6230940383245770676",
    "rocket": "5346042941196507141",
    "amazon": "4995019580536524226",
    "daraz": "6107235712984162463",
    "aliexpress": "6106958490025074393",
    "shopee": "5336879280578138635",
    "foodpanda": "6107069218576932754",
    "pathao": "5336879280578138635",
    "uber": "5298715455316303708",
    "netflix": "6107239355116430291",
    "spotify": "6107265537237066390",
    "amazon prime": "6109554664611520349",
    "hoichoi": "6104822598493801746",
    "melbet": "5337102391244263212",
    "upwork": "5336879280578138635",
    "fiverr": "5336879280578138635",
    "coursera": "5336879280578138635",
    "duolingo": "5336879280578138635",
    "yahoo": "5336879280578138635",
    "other": "6107175209779864992"
}

CUSTOM_EMOJI = {
    "📢": "6233383992003927192",
    "🔑": "5330115548900501467",
    "🤡": "6233278851204521733",      
    "🤖": "6233384966961502838"   
}



# --- COUNTRY DATA WITH CORRECT FLAG EMOJI IDs ---
COUNTRY_DATA = {
    "880": {"short": "BD", "flag": "6069065269177752979"},      # 🇧🇩 Bangladesh
    "93": {"short": "AF", "flag": "6230860183321451319"}, 
    "243": {"short": "CD", "flag": "6230935834875403115"},     # 🇦🇫 Afghanistan
    "358_AX": {"short": "AX", "flag": "6233278408822889177"},   # 🇦🇽 Åland Islands
    "355": {"short": "AL", "flag": "6231254487089027549"},      # 🇦🇱 Albania
    "213": {"short": "DZ", "flag": "6230824036876689742"},      # 🇩🇿 Algeria
    "1684": {"short": "AS", "flag": "6231242813367918321"},     # 🇦🇸 American Samoa
    "376": {"short": "AD", "flag": "6233266331374852531"},      # 🇦🇩 Andorra
    "244": {"short": "AO", "flag": "6233023979255243867"},      # 🇦🇴 Angola
    "1264": {"short": "AI", "flag": "6231059298005293815"},     # 🇦🇮 Anguilla
    "1268": {"short": "AG", "flag": "6233052497838087280"},     # 🇦🇬 Antigua & Barbuda
    "54": {"short": "AR", "flag": "6233303727655100453"},       # 🇦🇷 Argentina
    "374": {"short": "AM", "flag": "6231066912982309302"},      # 🇦🇲 Armenia
    "297": {"short": "AW", "flag": "6230858018657934527"},      # 🇦🇼 Aruba
    "61": {"short": "AU", "flag": "6233371596728312143"},       # 🇦🇺 Australia
    "43": {"short": "AT", "flag": "6233032603549571932"},       # 🇦🇹 Austria
    "994": {"short": "AZ", "flag": "6231141898816331524"},      # 🇦🇿 Azerbaijan
    "1242": {"short": "BS", "flag": "6231290092367912257"},     # 🇧🇸 Bahamas
    "973": {"short": "BH", "flag": "6231123357442513501"},      # 🇧🇭 Bahrain
    "880_ALT": {"short": "BD", "flag": "6231135001098854368"},  # 🇧🇩 Bangladesh (Alt ID)
    "1246": {"short": "BB", "flag": "6230760703288943917"},     # 🇧🇧 Barbados
    "375": {"short": "BY", "flag": "6233114259467803452"},      # 🇧🇾 Belarus
    "32": {"short": "BE", "flag": "6233511509582944773"},       # 🇧🇪 Belgium
    "501": {"short": "BZ", "flag": "6231012590235950826"},      # 🇧🇿 Belize
    "229": {"short": "BJ", "flag": "6230760415526133304"},      # 🇧🇯 Benin
    "975": {"short": "BT", "flag": "6230762378326186761"},      # 🇧🇹 Bhutan
    "591": {"short": "BO", "flag": "6231291398037973814"},      # 🇧🇴 Bolivia
    "267": {"short": "BW", "flag": "6231074880146643652"},      # 🇧🇼 Botswana
    "55": {"short": "BR", "flag": "6231229305695771755"},       # 🇧🇷 Brazil
    "673": {"short": "BN", "flag": "6230828787110517789"},      # 🇧🇳 Brunei
    "359": {"short": "BG", "flag": "6231198454945684725"},      # 🇧🇬 Bulgaria
    "226": {"short": "BF", "flag": "6233352681692338792"},      # 🇧🇫 Burkina Faso
    "257": {"short": "BI", "flag": "6231035452346866753"},      # 🇧🇮 Burundi
    "855": {"short": "KH", "flag": "6233431356903267294"},      # 🇰🇭 Cambodia
    "237": {"short": "CM", "flag": "6230769009755693354"},      # 🇨🇲 Cameroon
    "1_CA": {"short": "CA", "flag": "6233335201175444628"},     # 🇨🇦 Canada
    "238": {"short": "CV", "flag": "6231172375904264034"},      # 🇨🇻 Cape Verde
    "236": {"short": "CF", "flag": "6233210032943536927"},      # 🇨🇫 Central African Republic
    "235": {"short": "TD", "flag": "6231125466271457107"},      # 🇹🇩 Chad
    "56": {"short": "CL", "flag": "6231214642677423128"},       # 🇨🇱 Chile
    "86": {"short": "CN", "flag": "6230947401222334867"},       # 🇨🇳 China
    "57": {"short": "CO", "flag": "6231145021257555106"},       # 🇨🇴 Colombia
    "269": {"short": "KM", "flag": "6233363754118028349"},      # 🇰🇲 Comoros
    "242": {"short": "CG", "flag": "6230987872699161317"},      # 🇨🇬 Congo
    "682": {"short": "CK", "flag": "6233324480937076582"},      # 🇨🇰 Cook Islands
    "506": {"short": "CR", "flag": "6230935834875403115"},      # 🇨🇷 Costa Rica
    "225": {"short": "CI", "flag": "6230805705956269859"},      # 🇨🇮 Côte d’Ivoire
    "385": {"short": "HR", "flag": "6230892898087345402"},      # 🇭🇷 Croatia
    "53": {"short": "CU", "flag": "6230905671320083812"},       # 🇨🇺 Cuba
    "357": {"short": "CY", "flag": "6231015815756389963"},      # 🇨🇾 Cyprus
    "420": {"short": "CZ", "flag": "6231261956037156829"},      # 🇨🇿 Czechia
    "45": {"short": "DK", "flag": "6230934258622406363"},       # 🇩🇰 Denmark
    "253": {"short": "DJ", "flag": "6230935444033379201"},      # 🇩🇯 Djibouti
    "1767": {"short": "DM", "flag": "6231283877550235052"},     # 🇩🇲 Dominica
    "1809": {"short": "DO", "flag": "6230752302332910077"},     # 🇩🇴 Dominican Republic
    "593": {"short": "EC", "flag": "6231000242204976818"},      # 🇪🇨 Ecuador
    "20": {"short": "EG", "flag": "6230977002136936422"},       # 🇪🇬 Egypt
    "503": {"short": "SV", "flag": "6231164181106662856"},      # 🇸🇻 El Salvador
    "44_ENG": {"short": "GB-ENG", "flag": "6230976542575434953"},# 🏴󠁧󠁢󠁥󠁮󠁧󠁿 England
    "240": {"short": "GQ", "flag": "6233001598180662175"},      # 🇬🇶 Equatorial Guinea
    "291": {"short": "ER", "flag": "6231280080799145158"},      # 🇪🇷 Eritrea
    "372": {"short": "EE", "flag": "6233437614670618549"},      # 🇪🇪 Estonia
    "251": {"short": "ET", "flag": "6230986949281192741"},      # 🇪🇹 Ethiopia
    "388": {"short": "EU", "flag": "6233413760422255598"},      # 🇪🇺 European Union
    "350": {"short": "GI", "flag": "6230741556324736502"},      # 🇬🇮 Gibraltar
    "220": {"short": "GM", "flag": "6231204472194866461"},      # 🇬🇲 Gambia
    "299": {"short": "GL", "flag": "6230957949662009877"},      # 🇬🇱 Greenland
    "358": {"short": "FI", "flag": "6231256449889082351"},      # 🇫🇮 Finland
    "33": {"short": "FR", "flag": "6230818200016133732"},       # 🇫🇷 France
    "241": {"short": "GA", "flag": "6233149190436822690"},      # 🇬🇦 Gabon
    "995": {"short": "GE", "flag": "6233101207062190502"},      # 🇬🇪 Georgia
    "49": {"short": "DE", "flag": "6230853543302012423"},       # 🇩🇪 Germany
    "233": {"short": "GH", "flag": "6230985132510028891"},      # 🇬🇭 Ghana
    "30": {"short": "GR", "flag": "6233117128505959634"},       # 🇬🇷 Greece
    "245": {"short": "GW", "flag": "6231084024132016486"},      # 🇬🇼 Guinea-Bissau
    "502": {"short": "GT", "flag": "6231064151318338556"},      # 🇬🇹 Guatemala
    "224": {"short": "GN", "flag": "6230891923129769350"},      # 🇬🇳 Guinea
    "592": {"short": "GY", "flag": "6231264653276617238"},      # 🇬🇾 Guyana
    "509": {"short": "HT", "flag": "6231246751852928349"},      # 🇭🇹 Haiti
    "504": {"short": "HN", "flag": "6230939292324076682"},      # 🇭🇳 Honduras
    "852": {"short": "HK", "flag": "6233332448101407248"},      # 🇭🇰 Hong Kong
    "36": {"short": "HU", "flag": "6230795690092536650"},       # 🇭🇺 Hungary
    "354": {"short": "IS", "flag": "6231146236733300752"},      # 🇮🇸 Iceland
    "91": {"short": "IN", "flag": "6230947916618406780"},       # 🇮🇳 India
    "98": {"short": "IR", "flag": "6231177070303517353"},       # 🇮🇷 Iran
    "964": {"short": "IQ", "flag": "6233340780337961889"},      # 🇮🇶 Iraq
    "353": {"short": "IE", "flag": "6231233261360652402"},      # 🇮🇪 Ireland
    "44_IM": {"short": "IM", "flag": "6230938910071986535"},    # 🇮🇲 Isle of Man
    "972": {"short": "IL", "flag": "6233180956014943106"},      # 🇮🇱 Israel
    "39": {"short": "IT", "flag": "6230956798610775981"},       # 🇮🇹 Italy
    "1876": {"short": "JM", "flag": "6233065498704091800"},     # 🇯🇲 Jamaica
    "81": {"short": "JP", "flag": "6230914643506765552"},       # 🇯🇵 Japan
    "44_JE": {"short": "JE", "flag": "6230979063721238633"},    # 🇯🇪 Jersey
    "962": {"short": "JO", "flag": "6231247808414882093"},      # 🇯🇴 Jordan
    "7_KZ": {"short": "KZ", "flag": "6230827142138043400"},     # 🇰🇿 Kazakhstan
    "254": {"short": "KE", "flag": "6230860123191910134"},      # 🇰🇪 Kenya
    "686": {"short": "KI", "flag": "6231274918248454747"},      # 🇰🇮 Kiribati
    "850": {"short": "KP", "flag": "6230957202337701471"},      # 🇰🇵 North Korea
    "82": {"short": "KR", "flag": "6230871307286747325"},       # 🇰🇷 South Korea
    "965": {"short": "KW", "flag": "6230932746793918542"},      # 🇰🇼 Kuwait
    "996": {"short": "KG", "flag": "6231156274071871512"},      # 🇰🇬 Kyrgyzstan
    "856": {"short": "LA", "flag": "6231047087413272329"},      # 🇱🇦 Laos
    "371": {"short": "LV", "flag": "6233345951478586130"},      # 🇱🇻 Latvia
    "961": {"short": "LB", "flag": "6231117009480850894"},      # 🇱🇧 Lebanon
    "266": {"short": "LS", "flag": "6230744403888052859"},      # 🇱🇸 Lesotho
    "231": {"short": "LR", "flag": "6230980004319075787"},      # 🇱🇷 Liberia
    "218": {"short": "LY", "flag": "6233111081192004702"},      # 🇱🇾 Libya
    "423": {"short": "LI", "flag": "6230954835810720978"},      # 🇱🇮 Liechtenstein
    "370": {"short": "LT", "flag": "6230820055442004882"},      # 🇱🇹 Lithuania
    "352": {"short": "LU", "flag": "6230909274797645500"},      # 🇱🇺 Luxembourg
    "389": {"short": "MK", "flag": "6231138999713405681"},      # 🇲🇰 North Macedonia
    "261": {"short": "MG", "flag": "6233277614253940625"},      # 🇲🇬 Madagascar
    "265": {"short": "MW", "flag": "6230911027144303712"},      # 🇲🇼 Malawi
    "60": {"short": "MY", "flag": "6233419575807973722"},       # 🇲🇾 Malaysia
    "960": {"short": "MV", "flag": "6230872488402754652"},      # 🇲🇻 Maldives
    "223": {"short": "ML", "flag": "6231277508113734469"},      # 🇲🇱 Mali
    "356": {"short": "MT", "flag": "6231236379506908716"},      # 🇲🇹 Malta
    "692": {"short": "MH", "flag": "6233093952862428960"},      # 🇲🇭 Marshall Islands
    "222": {"short": "MR", "flag": "6233046480588905110"},      # 🇲🇷 Mauritania
    "230": {"short": "MU", "flag": "6230810039578271811"},      # 🇲🇺 Mauritius
    "52": {"short": "MX", "flag": "6230795385149857005"},       # 🇲🇽 Mexico
    "691": {"short": "FM", "flag": "6230912405828804006"},      # 🇫🇲 Micronesia
    "373": {"short": "MD", "flag": "6230905778694266734"},      # 🇲🇩 Moldova
    "377": {"short": "MC", "flag": "6231060204243393239"},      # 🇲🇨 Monaco
    "976": {"short": "MN", "flag": "6233130975480519925"},      # 🇲🇳 Mongolia
    "212": {"short": "MA", "flag": "6231071942389013701"},      # 🇲🇦 Morocco
    "258": {"short": "MZ", "flag": "6231226423772716752"},      # 🇲🇿 Mozambique
    "95": {"short": "MM", "flag": "6231098966323240743"},       # 🇲🇲 Myanmar (Burma)
    "264": {"short": "NA", "flag": "6233414593645910572"},      # 🇳🇦 Namibia
    "674": {"short": "NR", "flag": "6233052798485796590"},      # 🇳🇷 Nauru
    "977": {"short": "NP", "flag": "6230904387124863266"},      # 🇳🇵 Nepal
    "31": {"short": "NL", "flag": "6230768060567919413"},       # 🇳🇱 Netherlands
    "64": {"short": "NZ", "flag": "6230876989528481310"},       # 🇳🇿 New Zealand
    "505": {"short": "NI", "flag": "6231076224471408227"},      # 🇳🇮 Nicaragua
    "227": {"short": "NE", "flag": "6233354064671808480"},      # 🇳🇪 Niger
    "234": {"short": "NG", "flag": "6230890553035205467"},      # 🇳🇬 Nigeria
    "683": {"short": "NU", "flag": "6233415246480940802"},      # 🇳🇺 Niue
    "47": {"short": "NO", "flag": "6231277941905431678"},       # 🇳🇴 Norway
    "968": {"short": "OM", "flag": "6233455962770907400"},      # 🇴🇲 Oman
    "92": {"short": "PK", "flag": "6230868768961076163"},       # 🇵🇰 Pakistan
    "970": {"short": "PS", "flag": "6230922434577439845"},      # 🇵🇸 Palestine
    "507": {"short": "PA", "flag": "6230822379019312298"},      # 🇵🇦 Panama
    "675": {"short": "PG", "flag": "6231072212971953396"},      # 🇵🇬 Papua New Guinea
    "595": {"short": "PY", "flag": "6231034004942887506"},      # 🇵🇾 Paraguay
    "63": {"short": "PH", "flag": "6230926574925913097"},       # 🇵🇭 Philippines
    "51": {"short": "PE", "flag": "6233503838771355139"},       # 🇵🇪 Peru
    "48": {"short": "PL", "flag": "6230814141272039074"},       # 🇵🇱 Poland
    "351": {"short": "PT", "flag": "6230866037361876932"},      # 🇵🇹 Portugal
    "1787": {"short": "PR", "flag": "6230832708415658084"},     # 🇵🇷 Puerto Rico
    "974": {"short": "QA", "flag": "6233194966198262842"},      # 🇶🇦 Qatar
    "40": {"short": "RO", "flag": "6231209007680330634"},       # 🇷🇴 Romania
    "7": {"short": "RU", "flag": "6233323488799628712"},        # 🇷🇺 Russia
    "250": {"short": "RW", "flag": "6231131711153904537"},      # 🇷🇼 Rwanda
    "378": {"short": "SM", "flag": "6231029778695070267"},      # 🇸🇲 San Marino
    "239": {"short": "ST", "flag": "6231210884581039449"},      # 🇸🇹 São Tomé & Príncipe
    "966": {"short": "SA", "flag": "6230823654624598828"},      # 🇸🇦 Saudi Arabia
    "44_SCT": {"short": "GB-SCT", "flag": "6230750296583183154"},# 🏴󠁧󠁢󠁳󠁣󠁴󠁿 Scotland
    "221": {"short": "SN", "flag": "6230844025654484193"},      # 🇸🇳 Senegal
    "381": {"short": "RS", "flag": "6230731639245250003"},      # 🇷🇸 Serbia
    "248": {"short": "SC", "flag": "6231072028288360659"},      # 🇸🇨 Seychelles
    "232": {"short": "SL", "flag": "6231012427027192425"},      # 🇸🇱 Sierra Leone
    "65": {"short": "SG", "flag": "6231063597267557520"},       # 🇸🇬 Singapore
    "421": {"short": "SK", "flag": "6233179684704625169"},      # 🇸🇰 Slovakia
    "386": {"short": "SI", "flag": "6233372636110397032"},      # 🇸🇮 Slovenia
    "677": {"short": "SB", "flag": "6230903425052186982"},      # 🇸🇧 Solomon Islands
    "252": {"short": "SO", "flag": "6231028047823248414"},      # 🇸🇴 Somalia
    "27": {"short": "ZA", "flag": "6230824380474073224"},       # 🇿🇦 South Africa
    "34": {"short": "ES", "flag": "6230814815581903770"},       # 🇪🇸 Spain
    "94": {"short": "LK", "flag": "6230912272684818498"},       # 🇱🇰 Sri Lanka
    "249": {"short": "SD", "flag": "6233503246065867468"},      # 🇸🇩 Sudan
    "597": {"short": "SR", "flag": "6231199648946592300"},      # 🇸🇷 Suriname
    "268": {"short": "SZ", "flag": "6231194391906623820"},      # 🇸🇿 Eswatini (Swaziland)
    "46": {"short": "SE", "flag": "6231277692797328640"},       # 🇸🇪 Sweden
    "41": {"short": "CH", "flag": "6231004601596779041"},       # 🇨🇭 Switzerland
    "963": {"short": "SY", "flag": "6231266667616280599"},      # 🇸🇾 Syria
    "886": {"short": "TW", "flag": "6230909369286924540"},      # 🇹🇼 Taiwan
    "992": {"short": "TJ", "flag": "6231020905292635737"},      # 🇹🇯 Tajikistan
    "255": {"short": "TZ", "flag": "6230919501114777493"},      # 🇹🇿 Tanzania
    "66": {"short": "TH", "flag": "6233526898450768217"},       # 🇹🇭 Thailand
    "228": {"short": "TG", "flag": "6231027639801354770"},      # 🇹🇬 Togo
    "676": {"short": "TO", "flag": "6230797871935919965"},      # 🇹🇴 Tonga
    "1868": {"short": "TT", "flag": "6231255586600656021"},     # 🇹🇹 Trinidad & Tobago
    "216": {"short": "TN", "flag": "6231048122500389702"},      # 🇹🇳 Tunisia
    "90": {"short": "TR", "flag": "6233361009633927672"},       # 🇹🇷 Turkey
    "993": {"short": "TM", "flag": "6231250007438138483"},      # 🇹🇲 Turkmenistan
    "1649": {"short": "TC", "flag": "6231174081006280393"},     # 🇹🇨 Turks & Caicos
    "1": {"short": "US", "flag": "6231000925104775742"},        # 🇺🇸 United States
    "256": {"short": "UG", "flag": "6233127384887860184"},      # 🇺🇬 Uganda
    "971": {"short": "AE", "flag": "6231025728540908802"},      # 🇦🇪 United Arab Emirates
    "44": {"short": "GB", "flag": "6230878741875137313"},       # 🇬🇧 United Kingdom
    "380": {"short": "UA", "flag": "6233060014030855038"},      # 🇺🇦 Ukraine
    "678": {"short": "VU", "flag": "6230990874881301338"},      # 🇻🇺 Vanuatu
    "998": {"short": "UZ", "flag": "6233495489354931620"},      # 🇺🇿 Uzbekistan
    "598": {"short": "UY", "flag": "6231251252978653748"},      # 🇺🇾 Uruguay
    "58": {"short": "VE", "flag": "6231264107815772384"},       # 🇻🇪 Venezuela
    "84": {"short": "VN", "flag": "6230839941140584491"},       # 🇻🇳 Vietnam
    "1340": {"short": "VI", "flag": "6231273681297875373"},     # 🇻🇮 U.S. Virgin Islands
    "44_WLS": {"short": "GB-WLS", "flag": "6231225745167882512"},# 🏴󠁧󠁢󠁷󠁬󠁳󠁿 Wales
    "967": {"short": "YE", "flag": "6230843557503049393"},      # 🇾🇪 Yemen
    "263": {"short": "ZW", "flag": "6231046868369939597"}       # 🇿🇼 Zimbabwe
}


# --- COUNTRY NAME DATABASE ---
country_db = {
    "880": ("Bangladesh",),
    "92": ("Pakistan",),
    "91": ("India",),
    "1": ("USA",),
    "44": ("UK",),
    "966": ("Saudi Arabia",),
    "971": ("UAE",),
    "20": ("Egypt",),
    "90": ("Turkey",),
    "49": ("Germany",),
    "33": ("France",),
    "61": ("Australia",),
    "81": ("Japan"),
    "82": ("Korea",),
    "86": ("China",),
    "55": ("Brazil",),
    "52": ("Mexico",),
    "27": ("South Africa",),
    "34": ("Spain",),
    "39": ("Italy",),
    "31": ("Netherlands",),
    "46": ("Sweden",),
    "47": ("Norway",),
    "41": ("Switzerland",),
    "32": ("Belgium",),
    "45": ("Denmark",),
    "358": ("Finland",),
    "353": ("Ireland",),
    "351": ("Portugal",),
    "43": ("Austria",),
    "48": ("Poland",),
    "420": ("Czech",),
    "36": ("Hungary",),
    "40": ("Romania",),
    "359": ("Bulgaria",),
    "385": ("Croatia",),
    "387": ("Bosnia",),
    "381": ("Serbia",),
    "386": ("Slovenia",),
    "421": ("Slovakia",),
    "372": ("Estonia",),
    "371": ("Latvia",),
    "370": ("Lithuania",),
    "373": ("Moldova",),
    "995": ("Georgia",),
    "374": ("Armenia",),
    "994": ("Azerbaijan",),
    "996": ("Kyrgyzstan",),
    "992": ("Tajikistan",),
    "993": ("Turkmenistan",),
    "998": ("Uzbekistan",),
    "62": ("Indonesia",),
    "60": ("Malaysia",),
    "63": ("Philippines",),
    "66": ("Thailand",),
    "84": ("Vietnam",),
    "95": ("Myanmar",),
    "855": ("Cambodia",),
    "856": ("Laos",),
    "673": ("Brunei",),
    "65": ("Singapore",),
    "94": ("Sri Lanka",),
    "977": ("Nepal",),
    "960": ("Maldives",),
    "93": ("Afghanistan",),
    "98": ("Iran",),
    "964": ("Iraq",),
    "962": ("Jordan",),
    "965": ("Kuwait",),
    "961": ("Lebanon",),
    "968": ("Oman",),
    "974": ("Qatar",),
    "963": ("Syria",),
    "967": ("Yemen",),
    "212": ("Morocco",),
    "213": ("Algeria",),
    "216": ("Tunisia",),
    "218": ("Libya",),
    "249": ("Sudan",),
    "251": ("Ethiopia",),
    "254": ("Kenya",),
    "255": ("Tanzania",),
    "256": ("Uganda",),
    "257": ("Burundi",),
    "258": ("Mozambique",),
    "260": ("Zambia",),
    "261": ("Madagascar",),
    "263": ("Zimbabwe",),
    "264": ("Namibia",),
    "265": ("Malawi",),
    "266": ("Lesotho",),
    "267": ("Botswana",),
    "268": ("Eswatini",),
    "269": ("Comoros",),
}

def get_country_info(phone):
    phone_str = str(phone).lstrip('+')
    for code in sorted(COUNTRY_DATA.keys(), key=len, reverse=True):
        if phone_str.startswith(code):
            return COUNTRY_DATA[code]
    return {"short": "UN", "flag": None}

def detect_language(message):
    msg_lower = message.lower()
    
    if "est votre" in msg_lower or "est ton" in msg_lower:
        return "French"
    elif "ni msimbo" in msg_lower or "ni nambari" in msg_lower:
        return "Swahili"
    elif "is your" in msg_lower or "verification code" in msg_lower:
        return "English"
    elif "es tu" in msg_lower or "es su" in msg_lower or "código" in msg_lower:
        return "Spanish"
    elif "ist dein" in msg_lower or "ist ihr" in msg_lower:
        return "German"
    elif "è il tuo" in msg_lower or "è il vostro" in msg_lower:
        return "Italian"
    elif "é seu" in msg_lower or "é o teu" in msg_lower:
        return "Portuguese"
    elif "твой" in msg_lower or "ваш" in msg_lower:
        return "Russian"
    elif "twój" in msg_lower:
        return "Polish"
    elif "jou" in msg_lower:
        return "Dutch"
    elif "din" in msg_lower:
        return "Swedish"
    elif "আপনার কোড" in message or "তোমার কোড" in message or "আপনার ভেরিফিকেশন কোড" in message:
        return "Bengali"
    elif "आपका कोड" in message or "तुम्हारा कोड" in message:
        return "Hindi"
    elif "உங்கள் குறியீடு" in message:
        return "Tamil"
    elif "మీ కోడ్" in message:
        return "Telugu"
    elif "ನಿಮ್ಮ ಕೋಡ್" in message:
        return "Kannada"
    elif "നിങ്ങളുടെ കോഡ്" in message:
        return "Malayalam"
    elif "تمہارا کوڈ" in message or "آپ کا کوڈ" in message:
        return "Urdu"
    elif "是你的验证码" in message or "你的验证码" in message:
        return "Chinese"
    elif "あなたのコード" in message:
        return "Japanese"
    elif "너의 코드" in message or "당신의 코드" in message:
        return "Korean"
    elif "mã của bạn" in msg_lower:
        return "Vietnamese"
    elif "รหัสของคุณ" in message:
        return "Thai"
    elif "သင်၏ကုဒ်" in message:
        return "Burmese"
    elif "هل هو رمزك" in message or "رمز التحقق" in message:
        return "Arabic"
    elif "הקוד שלך" in message:
        return "Hebrew"
    elif "şifren" in msg_lower or "kodun" in msg_lower:
        return "Turkish"
    elif "کد شما" in message:
        return "Persian"
    
    return "English"

def get_sender_emoji_id(sender):
    sender_lower = sender.lower()
    if "facebook" in sender_lower or "fb" in sender_lower:
        return SENDER_EMOJI["fb"]
    elif "instagram" in sender_lower or "ig" in sender_lower:
        return SENDER_EMOJI["ig"]
    elif "tiktok" in sender_lower:
        return SENDER_EMOJI["tiktok"]
    elif "telegram" in sender_lower or "tg" in sender_lower:
        return SENDER_EMOJI["tg"]
    elif "whatsapp" in sender_lower or "wa" in sender_lower:
        return SENDER_EMOJI["wp"]
    return SENDER_EMOJI["other"]

def mask_phone_number(phone):
    phone_str = str(phone).lstrip('+')
    if len(phone_str) >= 10:
        return phone_str[:5] + "❖𝐏𝐑𝐈𝐌𝐄❖" + phone_str[-4:]
    elif len(phone_str) >= 7:
        return phone_str[:4] + "❖𝐏𝐑𝐈𝐌𝐄❖" + phone_str[-3:]
    else:
        return phone_str[:3] + "❖𝐏𝐑𝐈𝐌𝐄❖" + phone_str[-2:]

def extract_otp_code(message):
    msg = str(message)
    
    patterns = [
        (r'\b\d{6}\b', None), (r'\b\d{4}\b', None), (r'\b\d{5}\b', None),
        (r'\b\d{7}\b', None), (r'\b\d{8}\b', None),
        (r'\b\d{3}-\d{3}\b', None), (r'\b\d{3}\s\d{3}\b', None),
        (r'\b\d{4}-\d{4}\b', None), (r'\b\d{2}-\d{2}-\d{2}\b', None),
        (r'(?:code|otp|verification|pin|auth)[:\s]*(\d{4,8})', 1),
        (r'(?:is|:|।)\s*(\d{4,8})', 1), (r'#\s*(\d{4,8})', 1),
        (r'(?:verification|verify|valid|enter)\s+(?:code|otp|pin)?\s*:?\s*(\d{4,8})', 1),
        (r'\[(\d{4,8})\]', 1), (r'\((\d{4,8})\)', 1),
        (r'(?:আপনার কোড|তোমার কোড|ভেরিফিকেশন কোড)[:\s]*(\d{4,8})', 1),
        (r'(\d{4,8})(?:\s|$|\.|!|\?)', 1)
    ]
    
    for pattern, group in patterns:
        match = re.search(pattern, msg, re.IGNORECASE)
        if match:
            if group:
                code = match.group(group)
            else:
                code = match.group(0)
            code = re.sub(r'\D', '', code)
            if len(code) >= 4:
                return code
    
    all_numbers = re.findall(r'\b\d{4,8}\b', msg)
    if all_numbers:
        return max(all_numbers, key=len)
    
    return "N/A"

async def send_message_with_retry(text, reply_markup, retry_count=3):
    """মেসেজ পাঠানোর ফাংশন রেট লিমিট সহ"""
    global last_message_time
    
    for attempt in range(retry_count):
        try:
            # মেসেজের মধ্যে সময়ের ব্যবধান বজায় রাখা
            current_time = time.time()
            time_since_last = current_time - last_message_time
            if time_since_last < MIN_MESSAGE_INTERVAL:
                wait_time = MIN_MESSAGE_INTERVAL - time_since_last
                await asyncio.sleep(wait_time)
            
            sent_msg = await bot.send_message(
                chat_id=TARGET_CHAT, 
                text=text, 
                parse_mode="HTML", 
                reply_markup=reply_markup,
                disable_web_page_preview=True
            )
            last_message_time = time.time()
            return sent_msg
            
        except TelegramError as e:
            error_msg = str(e)
            if "Flood control" in error_msg or "Too Many Requests" in error_msg:
                match = re.search(r'(\d+) seconds', error_msg)
                wait_seconds = int(match.group(1)) if match else 15
                print(f"⏳ Flood control: waiting {wait_seconds} seconds...")
                await asyncio.sleep(wait_seconds + 1)
            elif "Timed out" in error_msg:
                print(f"⏰ Timeout, retrying in 5 seconds... (attempt {attempt+1}/{retry_count})")
                await asyncio.sleep(5)
            else:
                print(f"❌ Telegram error: {error_msg}")
                if attempt < retry_count - 1:
                    await asyncio.sleep(3)
                else:
                    raise
        except Exception as e:
            print(f"❌ Error sending message: {e}")
            if attempt < retry_count - 1:
                await asyncio.sleep(3)
            else:
                raise
    return None

async def dispatch_update(service, phone, msg, timestamp, country_name, country_code):
    clean_phone = str(phone).replace("+", "")
    masked = mask_phone_number(clean_phone)
    code = extract_otp_code(msg)
    lang = detect_language(msg)
    sender_emoji_id = get_sender_emoji_id(service)
    country_flag_id = country_code if country_code else None
    country_short = country_name if country_name else "UN"
    
    if country_flag_id:
        text = (f'<tg-emoji emoji-id="{country_flag_id}">🚩</tg-emoji> {country_short} | '
               f'<tg-emoji emoji-id="{sender_emoji_id}">📘</tg-emoji> <b>{masked}</b> | '
               f'<tg-emoji emoji-id="{CUSTOM_EMOJI["🤡"]}">🤡</tg-emoji> {lang}')
    else:
        text = (f'{country_short} | '
               f'<tg-emoji emoji-id="{sender_emoji_id}">📘</tg-emoji> {masked} | '
               f'<tg-emoji emoji-id="{CUSTOM_EMOJI["🤡"]}">🤡</tg-emoji> {lang}')
    
    keyboard = [
        [
            InlineKeyboardButton(text="Channel", style="primary", url="https://t.me/Team_X_Run", icon_custom_emoji_id=CUSTOM_EMOJI["📢"]),
            InlineKeyboardButton(text="OTP", style="success", copy_text=CopyTextButton(text=code), icon_custom_emoji_id=CUSTOM_EMOJI["🔑"])
        ],
        [InlineKeyboardButton(text="Number Bot", style="danger", url="https://t.me/Prime_Number_XBot", icon_custom_emoji_id=CUSTOM_EMOJI["🤖"])]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    sent_msg = await send_message_with_retry(text, reply_markup)
    if sent_msg:
        async def delete_message():
            await asyncio.sleep(DELETE_AFTER_SECONDS)
            try:
                await bot.delete_message(chat_id=TARGET_CHAT, message_id=sent_msg.message_id)
                print(f"✅ Deleted message {sent_msg.message_id}")
            except TelegramError as e:
                print(f"❌ Failed to delete message: {e}")
        asyncio.create_task(delete_message())

async def send_random_startup_otp():
    services = ["WhatsApp", "Telegram", "Google", "Instagram", "TikTok", "Facebook", "Microsoft"]
    random_srv = random.choice(services)
    random_num = "88" + "".join([str(random.randint(0,9)) for _ in range(9)])
    random_code = f"{random.randint(100000,999999)}"
    
    country_short = "BD"
    country_flag = "6231135001098854368"
    lang = detect_language(f"Your verification code is {random_code}")
    sender_emoji_id = get_sender_emoji_id(random_srv)
    masked = mask_phone_number(random_num)
    
    text = (f'<tg-emoji emoji-id="{country_flag}">🚩</tg-emoji> {country_short} | '
           f'<tg-emoji emoji-id="{sender_emoji_id}">📘</tg-emoji> <b>{masked}</b> | '
           f'<tg-emoji emoji-id="{CUSTOM_EMOJI["🤡"]}">🤡</tg-emoji> {lang}')
    
    keyboard = [
        [
            InlineKeyboardButton(text="Channel", style="primary", url="https://t.me/Team_X_Run", icon_custom_emoji_id=CUSTOM_EMOJI["📢"]),
            InlineKeyboardButton(text="OTP", style="success", copy_text=CopyTextButton(text=random_code), icon_custom_emoji_id=CUSTOM_EMOJI["🔑"])
        ],
        [InlineKeyboardButton(text="Number Bot", style="danger", url="https://t.me/Prime_Number_XBot", icon_custom_emoji_id=CUSTOM_EMOJI["🤖"])]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await send_message_with_retry(text, reply_markup)

async def sync_engine(url, token, last_sync):
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        params = {"token": token}
        
        if last_sync:
            date_part = last_sync.split(' ')[0] if ' ' in last_sync else last_sync
            params["date1"] = date_part
            params["page"] = 1
        
        response = requests.get(url, params=params, headers=headers, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            
            if isinstance(data, list):
                records = data
            elif isinstance(data, dict) and "data" in data:
                records = data["data"]
            else:
                records = []
            
            if not records:
                return last_sync
            
            latest_date = records[0].get("senddate", "") if records else ""
            
            if last_sync is None:
                return latest_date
            
            for record in reversed(records):
                record_date = record.get("senddate", "")
                
                if last_sync and record_date > last_sync:
                    sender = record.get("sender", "Unknown")
                    clean_sender = re.sub(r'^\d+', '', sender)
                    if not clean_sender:
                        clean_sender = sender
                    
                    phone = record.get("reciever", "")
                    message = record.get("text", "")
                    timestamp = record_date
                    
                    raw_num = str(phone).lstrip("+")
                    country_info = get_country_info(raw_num)
                    country_short = country_info["short"]
                    country_flag_id = country_info["flag"]
                    
                    await dispatch_update(clean_sender, phone, message, timestamp, country_short, country_flag_id)
                    
                    # একটির পর একটি মেসেজ পাঠানোর জন্য ডিলে
                    await asyncio.sleep(2)
            
            return latest_date if latest_date > last_sync else last_sync
            
        else:
            print(f"HTTP Error: {response.status_code}")
            
    except requests.exceptions.Timeout:
        print("API Timeout - check connection")
    except requests.exceptions.ConnectionError:
        print("Connection Error - API may be down")
    except Exception as e:
        print(f"Error in sync_engine: {e}")
    
    return last_sync

async def main_loop():
    last_sync_time = None
    print("=" * 50)
    print("🤖 OTP Auto-Forward Telegram Bot (CallTime API)")
    print("=" * 50)
    print(f"📡 API URL: {API_URL}")
    print(f"🔑 Token: {API_TOKEN[:20]}...")
    print("⏳ Waiting for OTPs...\n")
    print("⚠️ Note: Rate limit is 2 requests per minute.\n")
    
    await send_random_startup_otp()
    
    loop_count = 0
    while True:
        loop_count += 1
        last_sync_time = await sync_engine(API_URL, API_TOKEN, last_sync_time)
        
        if loop_count % 12 == 0:
            print(f"❤️ Bot active - Last sync: {last_sync_time or 'Waiting...'}")
        
        await asyncio.sleep(30)

if __name__ == "__main__":
    try:
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user")
    except Exception as e:
        print(f"\n❌ Fatal Error: {e}")
