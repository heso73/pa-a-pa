import subprocess, math, io, json, datetime, cairosvg
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; R='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
WH=(255,255,255); CY=(70,215,235); BG=(8,16,48)
F=lambda s,b=True: ImageFont.truetype(B if b else R,s)
def flag(c,w,h):
    png=cairosvg.svg2png(url=f'node_modules/flag-icons/flags/4x3/{c}.svg',output_width=w,output_height=h)
    return Image.open(io.BytesIO(png)).convert('RGB')
END={'en':("Free guide\nand calculator","Link on our channel page"),'es':("Guía y\ncalculadora\ngratis","Enlace en la página del canal"),'pt':("Guia e\ncalculadora\ngrátis","Link na página do canal"),'fr':("Guide et\ncalculateur\ngratuits","Lien sur la page de la chaîne")}
TAIL={'en':"Confirm current rules with the official administration. Free guide, no sign-up:",'es':"Confirma las reglas vigentes con la administración oficial. Guía gratis, sin registro:",'pt':"Confirme as regras vigentes com a administração oficial. Guia grátis, sem cadastro:",'fr':"Vérifiez les règles en vigueur auprès de l'administration. Outil gratuit, sans inscription :"}
SRC={'en':'Source: ','es':'Fuente: ','pt':'Fonte: ','fr':'Source : '}
BASE='https://heso73.github.io/pa-a-pa/'
V=[]
def add(slug,cc,lang,name,title,slides,src,link,tag,brand='Pa a Pa World'):
    V.append(dict(slug=slug,cc=cc,lang=lang,name=name,title=title,slides=slides,src=src,link=link,tag=tag,brand=brand))
FR='Pa a Pa France & Outre-mer'
EP='Entreprendre Service Public'
# France et Outre-mer
add('fr-metropole','fr','fr','France',"France : à partir de quand facturer la TVA ?",["Auto-entrepreneur\nen France ?\nQuand facturer\nla TVA ?","Services\n37 500 €","Ventes\n85 000 €","Seuils majorés :\n41 250 € (services)\n93 500 € (ventes).\nAu-delà, TVA due\ndès le dépassement."],EP,'guides/franchise-tva-2026/','#France #TVA #AutoEntrepreneur',FR)
add('fr-guadeloupe','gp','fr','Guadeloupe',"Guadeloupe : le seuil de TVA 2026",["Auto-entrepreneur\nen Guadeloupe ?\nEt la TVA ?","Mêmes seuils\nqu'en métropole","Services\n37 500 €\n\nVentes\n85 000 €","Au-dessus,\nla TVA normale\nlocale est\nde 8,5 %."],'impots.gouv.fr et '+EP,'seuil-tva-franchise-en-base.html','#Guadeloupe #TVA #AutoEntrepreneur',FR)
add('fr-martinique','fr','fr','Martinique',"Martinique : quels taux de TVA ?",["Entreprendre\nen Martinique ?\nLa TVA locale","Taux normal\n8,5 %","Taux réduit\n2,1 %","En franchise\nen base : pas de\nTVA facturée jusqu'à\n37 500 € (services)\nou 85 000 € (ventes)."],'impots.gouv.fr et '+EP,'guides/franchise-tva-2026/','#Martinique #TVA #Entreprise',FR)
add('fr-reunion','re','fr','La Réunion',"La Réunion : le seuil de TVA 2026",["Auto-entrepreneur\nà La Réunion ?\nQuand la TVA\ncommence-t-elle ?","Services\n37 500 €","Ventes\n85 000 €","Même règle qu'en\nmétropole.\nTaux normal local :\n8,5 %."],'impots.gouv.fr et '+EP,'guides/franchise-tva-2026/','#LaReunion #TVA #AutoEntrepreneur',FR)
add('fr-guyane','gf','fr','Guyane',"Guyane : faut-il facturer la TVA ?",["Entreprendre\nen Guyane ?\nFaut-il facturer\nla TVA ?","TVA non\napplicable","Mesure provisoire\nprévue par\nl'article 294\ndu Code général\ndes impôts.","Mais l'octroi de mer\ns'applique aux\nmarchandises\nimportées.\nPrévoyez-le."],'impots.gouv.fr, BOFiP','app/','#Guyane #TVA #Entreprise',FR)
add('fr-mayotte','yt','fr','Mayotte',"Mayotte : faut-il facturer la TVA ?",["Entreprendre\nà Mayotte ?\nFaut-il facturer\nla TVA ?","TVA non\napplicable","Mesure provisoire\nprévue par\nl'article 294\ndu Code général\ndes impôts.","Les cotisations\nsociales et les\nautres impôts\nrestent à prévoir."],'impots.gouv.fr, BOFiP','app/','#Mayotte #TVA #Entreprise',FR)
# World
def w(slug,cc,lang,name,title,slides,src,tag,link): add(slug,cc,lang,name,title,slides,src,link,tag)
w('au-gst','au','en','Australia',"Australia: when must you register for GST?",["Small business\nin Australia?\nGST registration","A$75,000\nor more\nGST turnover","Register within\n21 days.","Taxi and\nride-sourcing:\nregister from\nthe first dollar."],'ATO','#Australia #GST','world/australia/guides/gst-registration-threshold-australia/')
w('ca-gst','ca','en','Canada',"Canada: the C$30,000 GST/HST rule",["Selling in\nCanada?\nGST/HST account","Over\nC$30,000","In one calendar\nquarter, or over\nfour quarters\nin a row.","You then have\n29 days\nto register."],'Canada Revenue Agency','#Canada #GST','world/canada/guides/gst-hst-small-supplier-threshold-canada/')
w('gh-vat','gh','en','Ghana',"Ghana: the new VAT threshold",["Trading goods\nin Ghana?\nVAT changed\nin 2026.","GH₵750,000","It was\nGH₵200,000\nbefore\n1 January 2026.","Effective rate:\n20%\n(VAT 15% +\nNHIL and GETFund)"],'Ghana Revenue Authority','#Ghana #VAT','world/ghana/guides/vat-registration-threshold-ghana/')
w('ie-vat','ie','en','Ireland',"Ireland: when must you register for VAT?",["Business in\nIreland?\nVAT thresholds","Services\n€42,500","Goods\n€85,000","Below the limit,\nyou can still\nregister\nvoluntarily."],'Revenue','#Ireland #VAT','world/ireland/guides/vat-registration-threshold-ireland/')
w('ke-vat','ke','en','Kenya',"Kenya: when must you register for VAT?",["Business in\nKenya?\nVAT registration","KES\n5 million\na year","Taxable supplies,\nmade or\nexpected.","Foreign online\nsellers: register\nwhatever the\namount."],'Kenya Revenue Authority','#Kenya #VAT','world/kenya/guides/vat-registration-threshold-kenya/')
w('my-sst','my','en','Malaysia',"Malaysia: the sales and service tax threshold",["Business in\nMalaysia?\nSales and\nservice tax","RM500,000\nin 12 months","Some services:\nRM1,500,000","Register online\non MySST."],'Royal Malaysian Customs','#Malaysia #SST','world/malaysia/guides/sst-registration-threshold-malaysia/')
w('nz-gst','nz','en','New Zealand',"New Zealand: when must you register for GST?",["Self-employed in\nNew Zealand?\nGST","NZ$60,000\nturnover","Last 12 months,\nor expected in\nthe next 12.","You have\n21 days\nto register."],'Inland Revenue','#NewZealand #GST','world/new-zealand/guides/gst-registration-threshold-new-zealand/')
w('ph-vat','ph','en','Philippines',"Philippines: VAT and the 8% option",["Self-employed in\nthe Philippines?","VAT above\n₱3,000,000","At or below:\nyou can choose\n8% income tax\non receipts over\n₱250,000.","Not available\nif you are\nVAT-registered."],'Bureau of Internal Revenue','#Philippines #VAT','world/philippines/guides/vat-threshold-8-percent-tax-philippines/')
w('sg-gst','sg','en','Singapore',"Singapore: the S$1 million GST rule",["Business in\nSingapore?\nGST registration","S$1 million\ntaxable\nturnover","Register within\n30 days of the\nend of the\ncalendar year.","Expect to pass it\nin the next\n12 months?\nRegister too."],'IRAS','#Singapore #GST','world/singapore/guides/gst-registration-threshold-singapore/')
w('za-vat','za','en','South Africa',"South Africa: the VAT threshold changed",["Business in\nSouth Africa?\nVAT changed\nin 2026.","R2.3 million\ncompulsory","It was R1 million\nbefore\n1 April 2026.","Voluntary\nregistration:\nfrom R120,000."],'SARS','#SouthAfrica #VAT','world/south-africa/guides/vat-registration-threshold-south-africa/')
w('ae-vat','ae','en','United Arab Emirates',"UAE: when must you register for VAT?",["Business in\nthe UAE?\nVAT registration","AED 375,000\nmandatory","Past 12 months,\nor expected in\nthe next 30 days.\nApply within\n30 days.","Voluntary:\nfrom\nAED 187,500."],'Federal Tax Authority','#UAE #VAT','world/united-arab-emirates/guides/vat-registration-threshold-uae/')
w('gb-vat','gb','en','United Kingdom',"UK: the £90,000 VAT rule",["Self-employed\nin the UK?\nVAT","£90,000\ntaxable\nturnover","Over the last\n12 months.","Register within\n30 days of the\nend of that month."],'GOV.UK','#UK #VAT','world/united-kingdom/guides/vat-registration-threshold-uk/')
w('de-vat','de','en','Germany',"Germany: the small business VAT rule",["Small business\nin Germany?\nDo you charge\nVAT?","Last year:\n€25,000\nor less","This year:\nnot over\n€100,000","Using the rule?\nDo not show VAT\non your invoices."],'§ 19 UStG','#Germany #VAT','world/germany/guides/small-business-vat-exemption-germany/')
w('jp-ct','jp','en','Japan',"Japan: are you exempt from consumption tax?",["Business in\nJapan?\nConsumption tax","¥10 million\nor less","Taxable sales\ntwo years before\n(base period).","A second test\napplies to the first\nsix months of\nlast year.","Registered for\nqualified invoices?\nNo exemption."],'National Tax Agency','#Japan #ConsumptionTax','world/japan/guides/consumption-tax-exemption-10-million-yen-japan/')
w('id-vat','id','en','Indonesia',"Indonesia: when must you register for VAT?",["Business in\nIndonesia?\nVAT (PKP)","Over\nRp4.8 billion","Gross turnover\nin a financial year.","Register by the\nend of the\nfollowing month."],'Directorate General of Taxes','#Indonesia #VAT','world/indonesia/guides/vat-pkp-threshold-indonesia/')
w('th-vat','th','en','Thailand',"Thailand: the 1.8 million baht VAT rule",["Business in\nThailand?\nVAT registration","Over\n1.8 million\nbaht a year","Register within\n30 days.\nForm VAT 01.","VAT rate\ncurrently 7%."],'Revenue Department','#Thailand #VAT','world/thailand/guides/vat-registration-threshold-thailand/')
w('sa-vat','sa','en','Saudi Arabia',"Saudi Arabia: when is VAT registration mandatory?",["Business in\nSaudi Arabia?\nVAT registration","Over\nSAR 375,000\nin 12 months","Voluntary:\nfrom\nSAR 187,500.","Late registration\ncan be fined."],'ZATCA','#SaudiArabia #VAT','world/saudi-arabia/guides/vat-registration-threshold-saudi-arabia/')
w('eg-vat','eg','en','Egypt',"Egypt: when must you register for VAT?",["Business in\nEgypt?\nVAT registration","EGP 500,000\nin 12 months","Taxable and\nexempt sales\nboth count.","Apply within\n30 days."],'Egyptian Tax Authority, Law 67/2016','#Egypt #VAT','world/egypt/guides/vat-registration-threshold-egypt/')
w('pl-vat','pl','en','Poland',"Poland: the VAT exemption limit in 2026",["Small business\nin Poland?\nVAT exemption","PLN 240,000\na year","Sales excluding\nVAT. The limit\nsince 1 January\n2026.","Go over it: the\nexemption ends\nfrom that sale.\nSome activities\nare excluded."],'podatki.gov.pl','#Poland #VAT','world/poland/guides/vat-exemption-limit-poland/')
w('lk-vat','lk','en','Sri Lanka',"Sri Lanka: when must you register for VAT?",["Business in\nSri Lanka?\nVAT registration","LKR 60 million\nin 12 months","Or\nLKR 15 million\nin a quarter.","Thresholds\nunchanged in 2026."],'Inland Revenue Department','#SriLanka #VAT','world/sri-lanka/guides/vat-registration-threshold-sri-lanka/')
w('nl-kor','nl','en','Netherlands',"Netherlands: can your business skip VAT?",["Small business in\nthe Netherlands?\nThe KOR scheme","€20,000\nper calendar year\nor less","No VAT charged,\nno VAT returns,\nno VAT deducted\non costs.","Go over the limit?\nDeregister\nstraight away."],'Netherlands Tax Administration','#Netherlands #VAT','world/netherlands/guides/small-business-scheme-kor-netherlands/')
w('co-iva','co','es','Colombia',"Colombia: ¿eres responsable del IVA?",["¿Persona natural\nen Colombia?\n¿Cobras IVA?","Menos de\n3.500 UVT","En 2026:\n$183.309.000\nde ingresos brutos.","Y hay que cumplir\notras seis\ncondiciones."],'DIAN','#Colombia #IVA','world/es/guias/colombia-iva-no-responsable-3500-uvt/')
w('mx-iva','mx','es','México',"México: ¿hay un mínimo para pagar IVA?",["¿Vendes o prestas\nservicios\nen México?","IVA:\nsin monto\nmínimo","Tasa general:\n16%","RESICO: ingresos\nmenores a\n3.5 millones.\nNo libera del IVA."],'Ley del IVA y SAT','#Mexico #IVA','world/es/guias/mexico-iva-sin-umbral-resico/')
w('ma-tva','ma','fr','Maroc',"Maroc : le seuil de TVA de 500 000 DH",["Entreprendre\nau Maroc ?\nEt la TVA ?","500 000 DH\nde chiffre\nd'affaires","Exonération :\nfabricants et\nprestataires\npersonnes\nphysiques.","Auto-entrepreneur :\n500 000 DH\n(commerce, artisanat)\n200 000 DH\n(services)"],'DGI, Code général des impôts','#Maroc #TVA','world/fr/guides/maroc-tva-seuil-500000-auto-entrepreneur/')
w('br-mei','br','pt','Brasil',"Brasil: qual é o limite do MEI?",["Você é MEI\nno Brasil?\nAtenção ao limite","R$ 81 mil\nem 2026","2027:\nR$ 110 mil\n\n2028:\nR$ 140 mil","Declaração\nDASN-SIMEI\naté 31 de maio,\nmesmo sem\nfaturamento."],'gov.br, LC 238/2026','#Brasil #MEI','world/pt/guias/brasil-mei-limite-faturamento/')
# Question de fin (World seulement, approuvée par Heso le 3 déc. 2026)
ASK={'en':("Did you know\nthis threshold?","Tell us in the comments.\nFree guide: link on our channel page"),'es':("¿Conocías\neste umbral?","Cuéntanos en los comentarios.\nGuía gratis: enlace en la página del canal"),'pt':("Você conhecia\neste limite?","Conte nos comentários.\nGuia grátis: link na página do canal"),'fr':("Vous connaissiez\nce seuil ?","Dites-le en commentaire.\nGuide gratuit : lien sur la page de la chaîne")}
def render(v):
    c,l=v['cc'],v['lang']
    src=SRC[l]+v['src']
    end=END[l]
    slides=v['slides']+[None,'END']
    files=[]
    last=end[0]+"\n\n"+v['brand']
    if v['brand']!=FR:
        q,under=ASK[l]
        if v['slug']=='mx-iva': q="¿Lo sabías?"
        last,end=q+"\n\n"+v['brand'],(None,under)
    slides=v['slides']+[src,last]
    for i,t in enumerate(slides):
        im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
        for k in range(70):
            x=(k*397+i*53)%W; y=(k*911+i*31)%H; d.ellipse([x-3,y-3,x+3,y+3],fill=(40,70,120))
        d.text((W/2,90),v['brand'],font=F(40),fill=CY,anchor='mm')
        d.text((W/2,160),v['name'],font=F(48),fill=WH,anchor='mm')
        if i==0: im.paste(flag(c,560,420),(260,300)); mid=1180
        else:
            top=250 if i%2 else 1480; im.paste(flag(c,220,165),(430,top)); mid=960 if i%2 else 860
        if i==len(slides)-2:
            t=t.replace(' et Entreprendre',' et\nEntreprendre').replace(': ',':\n',1).replace(' : ',' :\n',1).replace(', ',',\n')
        big = i==1
        fs=150 if big else 80
        while True:
            f=F(fs); box=d.multiline_textbbox((0,0),t,font=f,spacing=28)
            if box[2]-box[0]<=W-100 and box[3]-box[1]<=720: break
            fs-=4
        d.multiline_text((W/2,mid),t,font=f,fill=WH,anchor='mm',align='center',spacing=28)
        if i==len(slides)-1:
            d.multiline_text((W/2,mid+(box[3]-box[1])/2+130),end[1],font=F(40,False),fill=CY,anchor='mm',align='center',spacing=18)
        p=f'all/{v["slug"]}-{i}.png'; im.save(p); files.append(p)
    args=['ffmpeg','-y','-loglevel','error']
    for p in files: args+=['-loop','1','-t','3.8','-i',p]
    n=len(files)
    args+=['-filter_complex',''.join(f'[{i}:v]' for i in range(n))+f'concat=n={n}:v=1:a=0,format=yuv420p','-r','30','-c:v','libx264','-crf','22','-movflags','+faststart',f'all/{v["slug"]}.mp4']
    subprocess.run(args,check=True)
    sheet=Image.new('RGB',(216*7,384),WH)
    for i,p in enumerate(files): sheet.paste(Image.open(p).resize((216,384)),(216*i,0))
    return sheet
sheets=[render(v) for v in V if v['brand']!=FR]
for k in range(0,len(sheets),5):
    g=sheets[k:k+5]; m=Image.new('RGB',(216*7,394*len(g)),(255,0,0))
    for i,s in enumerate(g): m.paste(s,(0,394*i))
    m.save(f'all/check{k//5}.png')
# plan
plan=[]; fr=[v for v in V if v['brand']==FR]; wo=[v for v in V if v['brand']!=FR]
slots=[(d,t) for d in range(4,17) for t in ('14:00','18:00')]
for v,(d,t) in zip(fr,[(d,'10:00') for d in range(4,10)]): plan.append((v,d,t))
for v,(d,t) in zip(wo,slots): plan.append((v,d,t))
out=[]
for v,d,t in plan:
    l=v['lang']
    facts=' '.join(s.replace('\n',' ').strip() for s in v['slides'][1:])
    title=f"{v['title']} | {'Pa a Pa' if v['brand']==FR else 'Pa a Pa World'} #Shorts"
    assert len(title)<=100,title
    desc=f"{v['name']}. {facts} {SRC[l]}{v['src']}. {TAIL[l]} {BASE}{v['link']}?utm_campaign=yt-short #Shorts {v['tag']}"
    out.append(dict(f='all/'+v['slug'],title=title,desc=desc,day=str(d),time=t,fr=v['brand']==FR))
json.dump(out,open('all/plan2.json','w'),ensure_ascii=False,indent=1)
print(len(out))
