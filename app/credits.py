"""Source titles for the optional reading drawer and the editorial record."""
from urllib.parse import urlparse,parse_qs
TITLES={
 9:'Go Hawaiʻi · Hawaiian language guide',
 171:'Kamehameha Schools · Everyday expressions',172:'Omniglot · Hawaiian phrases, recordings by Naea Stevens',173:'ʻŌlelo Online · Basic family words',174:'Kamehameha Schools · A nice day',177:'UH Hilo · Hale Kuamoʻo on asking questions',178:'Omniglot · Simon Ager, personal & educational use',180:'uTalk · Hawaiian phrase samples',
 305:'City & County of Honolulu · Lei Day',306:'State of Hawaiʻi · 2027 holidays (PDF)',307:'Kamehameha Schools · Kuʻu ʻOhana (PDF)',308:'Kamehameha Schools · Mele Hoʻomaikaʻi', 
 159:'Honolulu rail · Makalapa',158:'Honolulu rail · Terms of use',
 1:'TheBus · ʻEwa Beach streets, route 47 description',
 2:'TheBus · ʻEwa Beach corridor map (PDF)',
 8:'Hawaiʻi Volcanoes National Park · Hawaiian words and sounds',
 10:'ʻŌlelo Online · Greetings',
 11:'Honolulu rail · Kualakaʻi, East Kapolei',
 12:'Honolulu rail · Station names and locations',
 13:'WhatsApp Business Messaging Policy',14:'Twilio · U.S. WhatsApp marketing template restrictions',
 17:'National Park Service · Hawaiian Greetings and Phrases, original audio and transcript',
 18:'Ka Makana Aliʻi · The name of the center',
 19:'State historic preservation · Puʻu o Kapolei, PDF pp. 8–9 and 17 (large)',
 22:'Hawaiian Home Lands · Kapolei Regional Plan, pp. 20–21 (large PDF)',
 23:'Hawaiʻi Volcanoes National Park · Original recording (MP3)',
 24:'Honolulu rail · Keoneʻae',25:'Honolulu rail · Honouliuli',26:'Honolulu rail · Hōʻaeʻae',27:'Honolulu rail · Pouhala',28:'Honolulu rail · Hālaulani',29:'Honolulu rail · Waiawa',30:'Honolulu rail · Kalauao',31:'Honolulu rail · Hālawa',32:'Honolulu rail · Lelepaua',
 51:'Wai Kai · The name of the lagoon',52:'Hoakalei · The story of the spring',
 53:'Kumu Pono Associates · ʻEwa oral history, printed p. 807 (large PDF)',
 55:'UH West Oʻahu · Writing in Hawaiian',56:'University of Hawaiʻi · Reading place names',
 58:'City of Honolulu · Ocean Pointe and Hoakalei plan, PDF p. 60 (large)',
 59:'City of Honolulu · ʻEwa Beach street list, pp. 1–2 (PDF)',
 60:'TheBus · Route 42 destination signs (PDF)',61:'TheBus · Oʻahu system map (PDF)',
 64:'Cloudflare · Static hosting by direct upload',66:'WhatsApp Help Center · How to schedule a message',67:'WhatsApp · Say it at the right time with scheduled messages',
 68:'TheBus · Route 47 street and park names (PDF)',
 101:'UH Mānoa · The ʻilima blossom',
 102:'Cultural Surveys Hawaiʻi · Pōhakupuna, PDF pp. 3, 130 and 238 (large)',
 103:'University of Hawaiʻi · Kahoʻiwai, ʻEwa district',
 104:'Hawaiʻi Land Use Commission · Hoʻopili project statement, PDF pp. 12 and 43 (large)',
 105:'University of Hawaiʻi · Greetings (PDF)',
 107:'D.R. Horton · Naming the Hoʻopili community',
 129:'TheBus · Waimano Home Road',141:'TheBus · Fort Weaver and Kunia roads (PDF)',
 155:'The Honolulu Advertiser · Arline Eaton on naming the streets, 2006',
 156:'TheBus · Fort Weaver Road, makai and mauka',157:'University of Hawaiʻi · ʻEwa Beach field guide (PDF)'}
PRINT={20:'Kapolei',33:'Waipahu',34:'Waikele',35:'Waimalu',36:'Waipiʻo',37:'Waiau',38:'Waikīkī',39:'Honolulu',40:'ʻEwa',41:'Puʻuloa',42:'Makakilo',48:'Kalaeloa',49:'Ala Moana',50:'Oʻahu',54:'pāpipi',71:'mālie',74:'aliʻi',76:'ʻula',78:'puʻu',86:'Waiʻanae',87:'Mililani',88:'Kunia',89:'Waimānalo',90:'Mākaha',92:'Haleʻiwa',94:'Waimano',95:'Makalapa',97:'Waimea',98:'pōhaku',99:'Kahe',100:'ʻilima',108:'ʻae',109:'ʻaʻole',111:'ʻohana',113:'kāne',114:'wahine / wāhine',120:'ahupuaʻa',124:'ʻono',125:'kōkua',130:'ʻAiea',133:'Kualakaʻi',139:'Ko ʻOlina',142:'ʻiwa',145:'Laulaunui',148:'Laulani'}
def title(i,url):
    if i in TITLES:return TITLES[i]
    assert urlparse(url).netloc=='wehe.hilo.hawaii.edu',(i,url)
    return 'UH Hilo dictionaries · '+PRINT.get(i,parse_qs(urlparse(url).query)['q'][0])
