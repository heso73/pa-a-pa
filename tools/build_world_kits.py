# Builds one Excel kit per country in world/data/thresholds.json -> world/kit/<slug>/...
import json, os, re, sys
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule

ROOT = os.path.join(os.path.dirname(__file__), '..')
D = json.load(open(os.path.join(ROOT, 'world/data/thresholds.json'), encoding='utf-8'))

# numeric limit used by the watch: (amount, currency, alt amount or None, basis note key)
LIM = {
 'Australia': (75000, 'AUD', 150000, 'turnover'),
 'Canada': (30000, 'CAD', None, 'turnover'),
 'Ghana': (750000, 'GHS', None, 'turnover'),
 'India': (4000000, 'INR', 2000000, 'turnover'),
 'Ireland': (85000, 'EUR', 42500, 'turnover'),
 'Kenya': (5000000, 'KES', None, 'turnover'),
 'Malaysia': (500000, 'MYR', 1500000, 'turnover'),
 'New Zealand': (60000, 'NZD', None, 'turnover'),
 'Nigeria': (100000000, 'NGN', None, 'turnover'),
 'Philippines': (3000000, 'PHP', None, 'turnover'),
 'Singapore': (1000000, 'SGD', None, 'turnover'),
 'South Africa': (2300000, 'ZAR', None, 'turnover'),
 'United Arab Emirates': (375000, 'AED', 187500, 'turnover'),
 'United Kingdom': (90000, 'GBP', None, 'turnover'),
 'United States': (400, 'USD', None, 'net'),
 'Colombia': (183309000, 'COP', None, 'turnover'),
 'Mexico': (3500000, 'MXN', 5000000, 'turnover'),
 'Morocco': (500000, 'MAD', 200000, 'turnover'),
 'Germany': (25000, 'EUR', 100000, 'turnover'),
 'Brazil': (110000, 'BRL', 81000, 'turnover'),
 'Japan': (10000000, 'JPY', None, 'turnover'),
 'Indonesia': (4800000000, 'IDR', None, 'turnover'),
 'Thailand': (1800000, 'THB', None, 'turnover'),
 'Saudi Arabia': (375000, 'SAR', 187500, 'turnover'),
 'Egypt': (500000, 'EGP', None, 'turnover'),
 'Poland': (240000, 'PLN', None, 'turnover'),
 'Sri Lanka': (60000000, 'LKR', None, 'turnover'),
 'Netherlands': (20000, 'EUR', None, 'turnover'),
}
# countries whose limit is counted per calendar year instead of over 12 rolling months
CAL = {'Germany','Brazil','Japan','Indonesia','Thailand','Poland','Netherlands'}
# second limit per quarter (3 consecutive months)
QUARTER = {'Sri Lanka': 15000000}
# per-country wording that replaces the generic text
EXTRA = {
 'Germany': dict(note='Two limits: over €25,000 in a calendar year ends the exemption for the following year; over €100,000 in the current year ends it immediately.',
   over='Over €25,000: no exemption next year (over €100,000: it ends now)', warn='80% or more of €25,000: plan for VAT', step3='Check whether you can use the Kleinunternehmerregelung (see the Sales watch).'),
 'Brazil': dict(rule='R$ 81.000 por ano em 2026; R$ 110.000 em 2027; R$ 140.000 em 2028 (Lei Complementar 238/2026)', note='Limite de R$ 110.000 a partir de 2027 (R$ 81.000 em 2026). No ano de abertura o limite é proporcional: R$ 9.166,67 por mês de atividade em 2027. Passou em até 20%: DASN em janeiro; mais de 20%: procure um contador.',
   warn='80% ou mais: planeje a saída do MEI', over='Limite atingido: confira o excesso e fale com um contador'),
 'Japan': dict(note='Your status depends on sales two years earlier (the base period), and on the first six months of the previous year. Registered qualified invoice issuers must file even below ¥10 million.',
   over='Over ¥10 million: expect to be taxable two years later; check the six-month test', warn='80% or more: plan ahead', step3='Decide whether to register as a qualified invoice issuer, and track the ¥10 million limit.'),
 'Indonesia': dict(note='The financial year is taken as January to December; change the start month if yours differs. Report for PKP confirmation by the end of the month after you pass the limit.'),
 'Thailand': dict(note='The watch counts January to December. Register within 30 days after income reaches the threshold.'),
 'Saudi Arabia': dict(note='Also register if supplies are expected to pass SAR 375,000 in the next 12 months. Voluntary registration from SAR 187,500.'),
 'Egypt': dict(note='Count taxable and exempt sales together. The threshold can be changed by ministerial decree: confirm it with the tax authority.'),
 'Poland': dict(note='Enter sales excluding VAT. When you start during the year the limit is proportional. The exemption ends from the transaction that passes the limit.',
   over='Limit reached: the exemption ends with the sale that passes it'),
 'Sri Lanka': dict(note='Two tests: LKR 15 million in a quarter or LKR 60 million in twelve months. The status uses whichever is closer; the quarter test here looks at any three months in a row.'),
 'Netherlands': dict(note='The KOR is optional. Enter turnover excluding VAT. Over €20,000 in a calendar year you must deregister from the KOR straight away.',
   warn='80% or more: prepare to leave the KOR', over='Over the limit: deregister from the KOR straight away', step3='Check whether you want to apply for the KOR (see the Sales watch).'),
}
CALT = {
 'en': dict(h3='3. Sales watch: shows each calendar year’s sales against the threshold and warns at 80%.', roll='Year to date', yours='Your highest calendar year', sub='Income and expense logs, a {tax} threshold watch, a set-aside estimate, an invoice template and a start-up checklist.'),
 'pt': dict(h3='3. Controle de vendas: mostra o faturamento de cada ano frente ao limite e avisa em 80%.', roll='Acumulado no ano', yours='Seu maior ano'),
}
T = {
 'en': dict(
  start='Start here', rates='Rates', income='Income', expenses='Expenses', watch='Sales watch', setaside='Set-aside', invoice='Invoice', checklist='Checklist',
  title='{c} Small Business Starter Kit', sub='Income and expense logs, a {tax} threshold watch, a set-aside estimate, an invoice template and a start-up checklist.',
  how='How to use it', h1='1. Rates: check the figures against the official source, change them if they move.', h2='2. Income and Expenses: one line per invoice or cost.',
  h3='3. Sales watch: shows your rolling 12 months against the threshold and warns at 80%.', h4='4. Set-aside: tells you how much to keep aside for tax from what you earn.',
  h5='5. Invoice: fill it, print it or save it as PDF.', h6='6. Checklist: the first registrations, in order.',
  notadv='Planning tool, not tax or legal advice. Confirm every figure with the official source before you register, file or pay.',
  checked='Figures checked on', src='Official source', item='Item', value='Value', tax='Tax', thr='Threshold used by the watch', alt='Alternative threshold (copy it into B4 to switch)', cur='Currency', basis='Basis',
  turnover='Turnover (sales)', net='Net earnings (income minus expenses)', rule='Rule as published', guide='Free guide',
  date='Date', who='Client', ref='Invoice no.', desc='Description', amt='Amount', cat='Category', note='Note', supplier='Supplier',
  startm='First month of the log (1st of the month)', month='Month', sales='Sales in the month', roll='Rolling 12 months', pct='% of threshold', status='Status',
  ok='Below 80%: fine', warn='80% or more: prepare to register', over='Threshold reached: check the deadline', yours='Your rolling 12 months', limit='Threshold',
  rate='Share to set aside (%)', rate_note='Type the percentage your accountant or the tax authority gives you', gross='Income in the period', exp='Expenses in the period', profit='Profit', keep='To set aside for tax', keepnet='Left for you',
  inv='INVOICE', from_='From', to='Bill to', taxid='Tax number', invno='Invoice no.', idate='Date', due='Due date', qty='Qty', unit='Unit price', line='Line total', sub_='Subtotal', taxr='Tax rate (%)', taxamt='Tax', total='Total due', pay='Payment details',
  step='Step', what='What to do', where='Where', done='Done?',
  steps=['Register your business or sole-trader activity.', 'Get your tax number from the tax authority.', 'Check whether you must register for {tax} now or later (see the Sales watch).', 'Register for social security or pension where it applies.', 'Open a separate account for business money.', 'Keep every invoice and receipt.', 'Note your filing and payment dates in a calendar.', 'Re-check the Rates sheet once a year.'],
  where_='See the official source on the Rates sheet.'),
 'es': dict(
  start='Empieza aquí', rates='Tasas', income='Ingresos', expenses='Gastos', watch='Control de ventas', setaside='Reserva', invoice='Factura', checklist='Lista',
  title='Kit de inicio para pequeños negocios en {c}', sub='Registros de ingresos y gastos, control del umbral de {tax}, estimación de reserva para impuestos, factura y lista de arranque.',
  how='Cómo usarlo', h1='1. Tasas: compara las cifras con la fuente oficial y cámbialas si varían.', h2='2. Ingresos y Gastos: una línea por factura o gasto.',
  h3='3. Control de ventas: muestra tus 12 meses móviles frente al umbral y avisa al 80 %.', h4='4. Reserva: calcula cuánto apartar para impuestos.',
  h5='5. Factura: rellénala, imprímela o guárdala en PDF.', h6='6. Lista: los primeros trámites, en orden.',
  notadv='Herramienta de planificación, no asesoría fiscal ni legal. Confirma cada cifra con la fuente oficial antes de inscribirte, declarar o pagar.',
  checked='Cifras verificadas el', src='Fuente oficial', item='Concepto', value='Valor', tax='Impuesto', thr='Umbral usado por el control', alt='Umbral alternativo (cópialo en B4 para cambiar)', cur='Moneda', basis='Base',
  turnover='Ingresos brutos (ventas)', net='Ganancia neta (ingresos menos gastos)', rule='Regla publicada', guide='Guía gratuita',
  date='Fecha', who='Cliente', ref='N.º de factura', desc='Descripción', amt='Importe', cat='Categoría', note='Nota', supplier='Proveedor',
  startm='Primer mes del registro (día 1)', month='Mes', sales='Ventas del mes', roll='12 meses móviles', pct='% del umbral', status='Estado',
  ok='Menos del 80 %: bien', warn='80 % o más: prepara tu inscripción', over='Umbral alcanzado: revisa el plazo', yours='Tus 12 meses móviles', limit='Umbral',
  rate='Porcentaje a reservar (%)', rate_note='Escribe el porcentaje que te indique tu contador o la autoridad fiscal', gross='Ingresos del periodo', exp='Gastos del periodo', profit='Ganancia', keep='A reservar para impuestos', keepnet='Te queda',
  inv='FACTURA', from_='De', to='Facturar a', taxid='N.º fiscal', invno='N.º de factura', idate='Fecha', due='Vencimiento', qty='Cant.', unit='Precio unitario', line='Total línea', sub_='Subtotal', taxr='Tasa de impuesto (%)', taxamt='Impuesto', total='Total a pagar', pay='Datos de pago',
  step='Paso', what='Qué hacer', where='Dónde', done='¿Hecho?',
  steps=['Registra tu negocio o actividad.', 'Obtén tu número fiscal en la autoridad tributaria.', 'Comprueba si debes inscribirte en {tax} ahora o más adelante (Control de ventas).', 'Inscríbete en seguridad social o pensión si corresponde.', 'Abre una cuenta aparte para el dinero del negocio.', 'Guarda todas las facturas y recibos.', 'Anota tus fechas de declaración y pago en un calendario.', 'Revisa la hoja Tasas una vez al año.'],
  where_='Consulta la fuente oficial de la hoja Tasas.'),
 'fr': dict(
  start='Démarrer', rates='Taux', income='Recettes', expenses='Dépenses', watch='Suivi des ventes', setaside='Mise de côté', invoice='Facture', checklist='Liste',
  title='Kit de démarrage petite entreprise : {c}', sub='Registres de recettes et dépenses, suivi du seuil de {tax}, estimation de mise de côté, modèle de facture et liste de démarrage.',
  how='Mode d’emploi', h1='1. Taux : comparez les chiffres à la source officielle, modifiez-les s’ils changent.', h2='2. Recettes et Dépenses : une ligne par facture ou dépense.',
  h3='3. Suivi des ventes : vos 12 derniers mois face au seuil, avec alerte à 80 %.', h4='4. Mise de côté : combien garder pour les impôts.',
  h5='5. Facture : remplissez-la, imprimez-la ou enregistrez-la en PDF.', h6='6. Liste : les premières démarches, dans l’ordre.',
  notadv='Outil de planification, pas un conseil fiscal ni juridique. Vérifiez chaque chiffre auprès de la source officielle avant de vous inscrire, déclarer ou payer.',
  checked='Chiffres vérifiés le', src='Source officielle', item='Élément', value='Valeur', tax='Taxe', thr='Seuil utilisé par le suivi', alt='Seuil alternatif (copiez-le en B4 pour basculer)', cur='Devise', basis='Base',
  turnover='Chiffre d’affaires', net='Bénéfice net (recettes moins dépenses)', rule='Règle publiée', guide='Guide gratuit',
  date='Date', who='Client', ref='N° de facture', desc='Description', amt='Montant', cat='Catégorie', note='Note', supplier='Fournisseur',
  startm='Premier mois du registre (le 1er)', month='Mois', sales='Ventes du mois', roll='12 mois glissants', pct='% du seuil', status='État',
  ok='Moins de 80 % : tout va bien', warn='80 % ou plus : préparez l’inscription', over='Seuil atteint : vérifiez le délai', yours='Vos 12 mois glissants', limit='Seuil',
  rate='Part à mettre de côté (%)', rate_note='Saisissez le pourcentage donné par votre comptable ou l’administration fiscale', gross='Recettes de la période', exp='Dépenses de la période', profit='Bénéfice', keep='À mettre de côté pour l’impôt', keepnet='Il vous reste',
  inv='FACTURE', from_='De', to='Facturé à', taxid='N° fiscal', invno='N° de facture', idate='Date', due='Échéance', qty='Qté', unit='Prix unitaire', line='Total ligne', sub_='Sous-total', taxr='Taux de taxe (%)', taxamt='Taxe', total='Total à payer', pay='Coordonnées de paiement',
  step='Étape', what='À faire', where='Où', done='Fait ?',
  steps=['Déclarez votre entreprise ou votre activité.', 'Obtenez votre numéro fiscal auprès de l’administration.', 'Vérifiez si vous devez vous inscrire à la {tax} maintenant ou plus tard (Suivi des ventes).', 'Inscrivez-vous à la sécurité sociale ou à la retraite si nécessaire.', 'Ouvrez un compte séparé pour l’argent de l’entreprise.', 'Conservez chaque facture et chaque reçu.', 'Notez vos dates de déclaration et de paiement dans un calendrier.', 'Relisez la feuille Taux une fois par an.'],
  where_='Voir la source officielle dans la feuille Taux.'),
 'pt': dict(
  start='Comece aqui', rates='Limites', income='Receitas', expenses='Despesas', watch='Controle de vendas', setaside='Reserva', invoice='Fatura', checklist='Checklist',
  title='Kit inicial para pequenos negócios: {c}', sub='Registro de receitas e despesas, controle do limite do MEI, reserva para impostos, modelo de fatura e checklist inicial.',
  how='Como usar', h1='1. Limites: compare os valores com a fonte oficial e altere se mudarem.', h2='2. Receitas e Despesas: uma linha por venda ou gasto.',
  h3='3. Controle de vendas: mostra seus 12 meses frente ao limite e avisa em 80%.', h4='4. Reserva: quanto separar para impostos.',
  h5='5. Fatura: preencha, imprima ou salve em PDF (não substitui a nota fiscal).', h6='6. Checklist: os primeiros registros, em ordem.',
  notadv='Ferramenta de planejamento, não é consultoria fiscal ou jurídica. Confirme cada valor na fonte oficial antes de se registrar, declarar ou pagar.',
  checked='Valores verificados em', src='Fonte oficial', item='Item', value='Valor', tax='Regime', thr='Limite usado no controle', alt='Limite alternativo (copie em B4 para trocar)', cur='Moeda', basis='Base',
  turnover='Faturamento (vendas)', net='Lucro líquido', rule='Regra publicada', guide='Guia gratuito',
  date='Data', who='Cliente', ref='Nº da fatura', desc='Descrição', amt='Valor', cat='Categoria', note='Observação', supplier='Fornecedor',
  startm='Primeiro mês do registro (dia 1)', month='Mês', sales='Vendas no mês', roll='12 meses', pct='% do limite', status='Situação',
  ok='Abaixo de 80%: tudo certo', warn='80% ou mais: prepare-se', over='Limite atingido: verifique o prazo', yours='Seus 12 meses', limit='Limite',
  rate='Parte a reservar (%)', rate_note='Digite o percentual indicado pelo seu contador (o MEI paga um DAS mensal fixo)', gross='Receitas do período', exp='Despesas do período', profit='Lucro', keep='Reservar para impostos', keepnet='Sobra para você',
  inv='FATURA', from_='De', to='Para', taxid='CNPJ', invno='Nº', idate='Data', due='Vencimento', qty='Qtd.', unit='Preço unitário', line='Total da linha', sub_='Subtotal', taxr='Alíquota (%)', taxamt='Imposto', total='Total a pagar', pay='Dados para pagamento',
  step='Passo', what='O que fazer', where='Onde', done='Feito?',
  steps=['Formalize-se como MEI no Portal do Empreendedor.', 'Guarde o número do CNPJ e o certificado do MEI.', 'Acompanhe o limite anual de faturamento (Controle de vendas).', 'Pague o DAS todo mês.', 'Abra uma conta separada para o dinheiro do negócio.', 'Guarde todas as notas e recibos.', 'Entregue a DASN-SIMEI até 31 de maio.', 'Revise a aba Limites uma vez por ano.'],
  where_='Veja a fonte oficial na aba Limites.'),
}
NAVY='0B1B3A'; BLUE='0B4FA0'; SOFT='E6EFFB'; AMBER='FFF3D6'
hfont=Font(bold=True,color='FFFFFF'); hfill=PatternFill('solid',fgColor=BLUE); inp=PatternFill('solid',fgColor=AMBER)
thin=Side(style='thin',color='D6E0EE'); bd=Border(left=thin,right=thin,top=thin,bottom=thin)
def hdr(ws,row,vals,col=1):
    for i,v in enumerate(vals):
        c=ws.cell(row=row,column=col+i,value=v); c.font=hfont; c.fill=hfill; c.alignment=Alignment(wrap_text=True,vertical='center'); c.border=bd
def widths(ws,ws_):
    for i,w in enumerate(ws_,1): ws.column_dimensions[get_column_letter(i)].width=w

def slug(n): return re.sub(r'[^a-z0-9]+','-',n.lower()).strip('-')

def build(c):
    name=c['country']; lang='pt' if name=='Brazil' else c.get('language','en'); t=dict(T[lang])
    cal=name in CAL; quarter=QUARTER.get(name); x_=EXTRA.get(name,{})
    if cal: t.update(CALT[lang])
    for key in ('over','warn'):
        if key in x_: t[key]=x_[key]
    if 'step3' in x_: t['steps']=t['steps'][:2]+[x_['step3']]+t['steps'][3:]
    amt,cur,alt,basis=LIM[name]; fmt='#,##0.00'; fmt0='#,##0'
    wb=Workbook()
    # Start
    ws=wb.active; ws.title=t['start']; widths(ws,[110])
    ws['A1']=t['title'].format(c=name); ws['A1'].font=Font(bold=True,size=18,color=NAVY)
    ws['A2']=t['sub'].format(tax=c['tax']); ws['A2'].alignment=Alignment(wrap_text=True)
    ws['A4']=t['how']; ws['A4'].font=Font(bold=True,size=13,color=BLUE)
    for i,k in enumerate(['h1','h2','h3','h4','h5','h6']): ws.cell(row=5+i,column=1,value=t[k])
    ws['A12']=t['notadv']; ws['A12'].font=Font(italic=True); ws['A12'].alignment=Alignment(wrap_text=True)
    ws['A14']=f"{t['checked']} {c['checked_on']}. {t['src']}: {c['official_sources'][0]['url']}"
    ws['A15']=f"{t['guide']}: {c['guide_url']}"
    ws['A16']='Pa a Pa World · heso73.github.io/pa-a-pa/world/'
    # Rates
    r=wb.create_sheet(t['rates']); widths(r,[44,60,16]); hdr(r,1,[t['item'],t['value']])
    rows=[(t['tax'],c['tax']),(t['rule'],x_.get('rule',c['main_threshold'])),(t['thr'],amt),(t['cur'],cur),(t['alt'],alt if alt else '—'),(t['basis'],t[basis]),(t['src'],c['official_sources'][0]['url']),(t['checked'],c['checked_on']),(t['guide'],c['guide_url'])]
    for i,(a,b) in enumerate(rows,2):
        r.cell(row=i,column=1,value=a); x=r.cell(row=i,column=2,value=b); x.alignment=Alignment(wrap_text=True,vertical='top')
        r.cell(row=i,column=1).alignment=Alignment(wrap_text=True,vertical='top')
    r['B4'].fill=inp; r['B4'].number_format=fmt0; r['B6'].fill=inp
    # B4 = threshold used (row 4), B6 = alternative? keep mapping: rows start at 2 -> tax B2, rule B3, thr B4, cur B5, alt B6
    # Income / Expenses
    inc=wb.create_sheet(t['income']); widths(inc,[13,26,16,40,16,18]); hdr(inc,1,[t['date'],t['who'],t['ref'],t['desc'],f"{t['amt']} ({cur})",t['note']])
    ex=wb.create_sheet(t['expenses']); widths(ex,[13,26,16,40,16,18]); hdr(ex,1,[t['date'],t['supplier'],t['ref'],t['desc'],f"{t['amt']} ({cur})",t['cat']])
    for sh in (inc,ex):
        sh.freeze_panes='A2'
        for i in range(2,502):
            sh.cell(row=i,column=1).number_format='yyyy-mm-dd'; sh.cell(row=i,column=5).number_format=fmt
            for col in range(1,7): sh.cell(row=i,column=col).fill=inp if col in (1,5) else PatternFill()
    I=f"'{t['income']}'"; E=f"'{t['expenses']}'"; R=f"'{t['rates']}'"
    # Watch
    w=wb.create_sheet(t['watch']); widths(w,[44,20,20,16,40])
    w['A1']=t['startm']; w['B1']=date(2027,1,1) if cal else date(2026,12,1); w['B1'].number_format='yyyy-mm-dd'; w['B1'].fill=inp
    w['A2']=t['limit']+f' ({cur})'; w['B2']=f"={R}!B4"; w['B2'].number_format=fmt0
    w['A3']=t['yours']
    w['A4']=t['pct']; w['A5']=t['status']
    hdr(w,7,[t['month'],t['sales'],t['roll']])
    for i in range(24):
        row=8+i
        w.cell(row=row,column=1,value='=EDATE($B$1,%d)'%i).number_format='mmm yyyy'
        w.cell(row=row,column=2,value=f"=SUMIFS({I}!$E$2:$E$501,{I}!$A$2:$A$501,\">=\"&A{row},{I}!$A$2:$A$501,\"<\"&EDATE(A{row},1))" if basis=='turnover' else
            f"=SUMIFS({I}!$E$2:$E$501,{I}!$A$2:$A$501,\">=\"&A{row},{I}!$A$2:$A$501,\"<\"&EDATE(A{row},1))-SUMIFS({E}!$E$2:$E$501,{E}!$A$2:$A$501,\">=\"&A{row},{E}!$A$2:$A$501,\"<\"&EDATE(A{row},1))").number_format=fmt
        w.cell(row=row,column=3,value=f'=SUMIFS($B$8:B{row},$A$8:A{row},">="&DATE(YEAR(A{row}),1,1))' if cal else f"=SUM(B{max(8,row-11)}:B{row})").number_format=fmt
    # current rolling 12 = last month that has any sales up to now: use max of col C
    w['B3']='=MAX(C8:C31)'; w['B3'].number_format=fmt
    w['B4']='=IF(B2>0,B3/B2,0)'; w['B4'].number_format='0%'
    w['B5']=f'=IF(B4>=1,"{t["over"]}",IF(B4>=0.8,"{t["warn"]}","{t["ok"]}"))'
    w.conditional_formatting.add('B5',FormulaRule(formula=['$B$4>=1'],fill=PatternFill('solid',bgColor='F4C7C3')))
    w.conditional_formatting.add('B5',FormulaRule(formula=['AND($B$4>=0.8,$B$4<1)'],fill=PatternFill('solid',bgColor='FFE08A')))
    w.conditional_formatting.add('B5',FormulaRule(formula=['$B$4<0.8'],fill=PatternFill('solid',bgColor='CDEBD7')))
    w.column_dimensions['B'].width=34
    if quarter:
        w['C3']='Highest 3 months in a row'; w['D3']='=MAX(E8:E31)'; w['D3'].number_format=fmt
        w['C4']='Quarter limit'; w['D4']=quarter; w['D4'].number_format=fmt0; w['D4'].fill=inp
        for i in range(24):
            row=8+i; w.cell(row=row,column=5,value=f'=SUM(B{max(8,row-2)}:B{row})').number_format=fmt
        hdr(w,7,['3 months'],col=5)
        w['B4']='=MAX(IF(B2>0,B3/B2,0),IF(D4>0,D3/D4,0))'
    if x_.get('note'):
        w.merge_cells('A33:C36'); w['A33']=x_['note']; w['A33'].alignment=Alignment(wrap_text=True,vertical='top'); w['A33'].font=Font(italic=True)
        w['A6']=t['note']+': ↓ A33'
    # Set-aside
    s=wb.create_sheet(t['setaside']); widths(s,[44,22,60])
    s['A1']=t['rate']; s['B1']=0.25; s['B1'].number_format='0.0%'; s['B1'].fill=inp; s['C1']=t['rate_note']; s['C1'].alignment=Alignment(wrap_text=True)
    s['A3']=t['gross']; s['B3']=f"=SUM({I}!E2:E501)"
    s['A4']=t['exp']; s['B4']=f"=SUM({E}!E2:E501)"
    s['A5']=t['profit']; s['B5']='=B3-B4'
    s['A6']=t['keep']; s['B6']='=MAX(0,B5)*B1'
    s['A7']=t['keepnet']; s['B7']='=B5-B6'
    for rr in range(3,8): s.cell(row=rr,column=2).number_format=fmt
    s['A6'].font=Font(bold=True); s['A7'].font=Font(bold=True)
    # Invoice
    v=wb.create_sheet(t['invoice']); widths(v,[40,10,16,16,6,6])
    v['A1']=t['inv']; v['A1'].font=Font(bold=True,size=18,color=NAVY)
    for rr,(k) in enumerate(['from_','to','taxid','invno','idate','due'],3):
        v.cell(row=rr,column=1,value=t[k]).font=Font(bold=True); v.cell(row=rr,column=2).fill=inp
        v.merge_cells(start_row=rr,start_column=2,end_row=rr,end_column=4)
    hdr(v,10,[t['desc'],t['qty'],t['unit'],t['line']])
    for rr in range(11,21):
        v.cell(row=rr,column=4,value=f'=IF(OR(B{rr}="",C{rr}=""),"",B{rr}*C{rr})').number_format=fmt
        for col in (1,2,3): v.cell(row=rr,column=col).fill=inp
        v.cell(row=rr,column=3).number_format=fmt
    v['C22']=t['sub_']; v['D22']='=SUM(D11:D20)'
    v['C23']=t['taxr']; v['D23']=0; v['D23'].fill=inp
    v['C24']=t['taxamt']; v['D24']='=D22*D23/100'
    v['C25']=t['total']+f' ({cur})'; v['D25']='=D22+D24'; v['C25'].font=Font(bold=True); v['D25'].font=Font(bold=True)
    for rr in (22,24,25): v.cell(row=rr,column=4).number_format=fmt
    v['A27']=t['pay']; v['A27'].font=Font(bold=True); v['A28'].fill=inp; v['A29'].fill=inp
    # Checklist
    k=wb.create_sheet(t['checklist']); widths(k,[8,70,48,10]); hdr(k,1,[t['step'],t['what'],t['where'],t['done']])
    for i,st in enumerate(t['steps'],1):
        k.cell(row=i+1,column=1,value=i); k.cell(row=i+1,column=2,value=st.format(tax=c['tax'])).alignment=Alignment(wrap_text=True)
        k.cell(row=i+1,column=3,value=t['where_']).alignment=Alignment(wrap_text=True); k.cell(row=i+1,column=4).fill=inp
    dv=DataValidation(type='list',formula1='"✓"',allow_blank=True); k.add_data_validation(dv); dv.add('D2:D9')
    out=os.path.join(ROOT,'world','kit-thanks-a0413e2728'); os.makedirs(out,exist_ok=True)
    fn=f"Pa-a-Pa-{slug(name)}-Small-Business-Kit.xlsx"
    wb.save(os.path.join(out,fn)); return slug(name),fn

if __name__=='__main__':
    only=sys.argv[1:]
    for c in D['countries']:
        if not only or c['country'] in only: print(build(c))
