import xmlrpc.client
import os
import json
import sys
import traceback
from datetime import datetime, timezone

# =====================================
# CONFIGURACIÓN DIRECTA (CAMPING 44)
# =====================================
URL = "https://camping44.odoo.com"
DB = "gcaceres93-camping-main-15845610"
USER = "facundocolman@camping44.com.py"
API_KEY = "55f70e57a3caa3113e3ffa559b5ba020931dc501"

# =====================================================================
# ALMACENES QUE NO SUMAN AL STOCK PUBLICADO (se comparan por CÓDIGO)
#   INDGM = Incautación DIGEMABEL     NSE  = No se Encuentra
#   PESS  = Depósito DIGEMABEL        LIC  = Licitaciones
#   IR    = Insumos Recepción
# OJO: SR44 (Showroom) NO está excluido a propósito: en el salón la
# mercadería en exhibición se vende, así que suma al stock.
# =====================================================================
ALMACENES_EXCLUIDOS = ["INDGM", "NSE", "PESS", "LIC", "IR"]

# Precios fijos de oferta. Si un SKU en PROMO está acá, se muestra ESTE precio
# en lugar de calcular el -30%.
PRECIOS_LIQUIDACION_EXACTOS = {"110306": "20.000", "110307": "20.000", "110509": "250.000", "110562": "220.000", "110563": "380.000", "110567": "275.000", "110568": "215.000", "110569": "215.000", "110582": "215.000", "110583": "190.000", "110584": "215.000", "110585": "385.000", "110586": "385.000", "110587": "385.000", "110588": "385.000", "110589": "725.000", "110734": "250.000", "110738": "250.000", "110739": "380.000", "110751": "150.000", "110753": "170.000", "110756": "390.000", "110759": "265.000", "110760": "350.000", "111564": "220.000", "111566": "220.000", "112000": "25.000", "115702": "750.000", "115703": "850.000", "115704": "900.000", "140470": "55.000", "140704": "230.000", "140705": "230.000", "140706": "230.000", "140707": "230.000", "151500": "650.000", "151501": "650.000", "151502": "570.000", "151516": "140.000", "151523": "650.000", "151531": "990.000", "151537": "890.000", "151538": "890.000", "151539": "890.000", "151543": "550.000", "151544": "550.000", "151565": "400.000", "151570": "400.000", "151590": "997.000", "151595": "1.350.000", "151661": "750.000", "160082": "55.000", "170229": "675.000", "170356": "17.000", "190001": "70.000", "200137": "280.000", "200138": "100.000", "200139": "100.000", "200320": "65.000", "200378": "85.000", "250060": "57.000", "250061": "57.000", "250062": "57.000", "250690": "130.000", "250691": "95.000", "250692": "80.000", "250693": "65.000", "250694": "80.000", "260252": "25.000", "260275": "4.000.000", "260357": "990.000", "260360": "850.000", "260361": "990.000", "260362": "420.000", "260366": "1.350.000", "260368": "1.850.000", "260372": "400.000", "260375": "70.000", "260601": "250.000", "260715": "65.000", "260850": "170.000", "261300": "75.000", "261405": "1.750.000", "261406": "700.000", "262000": "500.000", "270050": "300.000", "270056": "420.000", "270057": "140.000", "270101": "4.000.000", "270103": "2.500.000", "270150": "1.100.000", "270151": "1.200.000", "270151U": "700.000", "270152": "2.000.000", "270157": "320.000", "270198": "1.300.000", "270200": "210.000", "270202": "495.000", "270203": "265.000", "270204": "350.000", "270204U": "180.000", "270250": "175.000", "270251": "190.000", "270500": "120.000", "270501": "120.000", "270550": "210.000", "270560": "250.000", "270565": "250.000", "270570": "250.000", "270575": "250.000", "270601": "285.000", "270602": "850.000", "270650": "600.000", "270660": "75.000", "270680": "235.000", "270689": "55.000", "270801": "295.000", "270808": "320.000", "270809": "380.000", "270812": "320.000", "270813": "310.000", "270816": "280.000", "270821": "320.000", "270822": "320.000", "270823": "320.000", "270830": "320.000", "270900": "140.000", "272022": "1.600.000", "272063": "140.000", "300090": "1.800.000", "300091": "1.800.000", "300092": "1.200.000", "300093": "1.350.000", "300094": "7.875.000", "300096": "7.875.000", "320016": "142.500", "320054": "200.000", "320061": "300.000", "320065": "350.000", "320079": "520.000", "320095": "350.000", "320130": "235.000", "320155": "1.600.000", "320156": "1.750.000", "320202": "650.000", "320207": "1.450.000", "320259": "1.000.000", "320400": "950.000", "320514": "180.000", "320515": "230.000", "320516": "375.000", "320517": "100.000", "320600": "420.000", "321055": "95.000", "321057": "30.000", "321058": "30.000", "321060": "105.000", "321061": "350.000", "321062": "350.000", "321070": "50.000", "321075": "50.000", "323110": "1.490.000", "323510": "140.000", "324000": "3.750.000", "324020": "3.750.000", "350200": "320.000", "350201": "200.000", "350202": "285.000", "350203": "255.000", "400212": "6.500", "400214": "25.000", "400216": "5.000", "400217": "30.000", "400221": "12.000", "400231": "73.000", "400247": "48.000", "400253": "42.500", "400290": "35.000", "400291": "35.000", "400386": "55.000", "440154": "1.565.000", "440158": "1.565.000", "440161": "1.565.000", "440162": "1.565.000", "510260": "540.000", "510261": "480.000", "510262": "365.000", "510749": "300.000", "550259": "5.000", "550400": "990.000", "610914": "285.000", "610927": "230.000", "610932": "165.000", "610935": "11.000", "610936": "12.000", "610937": "14.000", "610939": "23.000", "610941": "29.000", "610945": "70.000", "610946": "75.000", "610947": "85.000", "610948": "95.000", "610950": "33.000", "610966": "125.000", "610967": "160.000", "610968": "160.000", "610979": "25.000", "610980": "27.000", "611254": "22.000", "620122": "45.000", "620123": "45.000", "620182": "500", "620184": "500", "620189": "500", "620193": "1.750", "620202": "3.000", "620580": "4.500", "620581": "5.500", "620582": "6.500", "620583": "8.000", "620584": "8.000", "620585": "7.000", "620586": "6.500", "620587": "6.000", "620588": "6.000", "620589": "7.000", "620590": "7.700", "620591": "10.000", "620600": "7.000", "620601": "6.000", "620602": "5.000", "620603": "5.000", "620604": "5.000", "620605": "7.000", "620606": "5.000", "620607": "8.000", "620608": "5.000", "620609": "5.500", "620610": "3.500", "620611": "7.800", "620612": "4.500", "620613": "6.000", "620615": "6.800", "620616": "7.000", "620617": "7.000", "620618": "7.000", "620619": "7.000", "620620": "7.000", "620621": "3.000", "620622": "2.500", "620623": "2.500", "620624": "2.500", "620625": "2.500", "620626": "2.500", "620627": "2.500", "620628": "2.500", "620629": "2.500", "620630": "2.500", "620631": "2.500", "620632": "2.500", "620633": "3.000", "620634": "3.500", "620644": "3.000", "620646": "3.500", "620648": "5.000", "620649": "6.500", "620650": "7.500", "620651": "9.500", "620653": "8.000", "620655": "8.000", "620656": "7.000", "620657": "6.500", "620658": "6.000", "620659": "5.000", "620660": "5.000", "620661": "5.000", "620662": "5.000", "620663": "5.000", "620664": "6.500", "620665": "6.500", "620666": "6.500", "620667": "6.500", "620668": "5.500", "620670": "6.500", "620672": "2.000", "620673": "2.000", "620674": "2.750", "620676": "3.250", "620677": "3.250", "620679": "4.000", "620680": "5.000", "620681": "2.000", "620682": "2.000", "620683": "2.000", "620684": "2.000", "620685": "2.500", "620686": "3.000", "620687": "3.000", "620688": "3.500", "620689": "4.500", "620690": "5.500", "620691": "5.500", "620692": "5.500", "620693": "5.500", "620694": "5.500", "620695": "5.000", "620696": "5.500", "620697": "6.000", "620698": "6.000", "620699": "5.500", "621010": "3.000", "621011": "3.500", "621013": "3.500", "621022": "3.000", "621040": "3.000", "621041": "3.500", "621042": "3.000", "621043": "3.500", "621044": "3.000", "621046": "3.000", "621050": "3.000", "621054": "3.000", "621058": "3.000", "621062": "3.000", "621070": "3.000", "621071": "3.500", "621072": "3.000", "621073": "4.000", "621076": "3.000", "621080": "3.500", "621084": "3.000", "621100": "7.000", "621101": "7.000", "621102": "7.000", "621103": "7.000", "621104": "7.000", "621105": "7.000", "621106": "7.000", "621107": "7.000", "621108": "7.000", "621109": "7.000", "621110": "7.000", "621111": "7.000", "621112": "7.000", "621114": "7.000", "621115": "7.000", "621116": "7.000", "621117": "7.000", "621118": "7.000", "621119": "7.000", "621120": "7.000", "621121": "4.000", "621122": "3.000", "621123": "3.000", "621124": "3.500", "621125": "2.500", "621126": "2.500", "621127": "2.500", "621128": "2.500", "621129": "2.500", "621130": "2.500", "621131": "2.500", "621132": "2.500", "621150": "8.500", "621151": "8.500", "621152": "7.500", "621153": "7.500", "621154": "7.500", "621155": "7.500", "621156": "8.000", "621200": "12.000", "621201": "9.000", "621202": "10.000", "621203": "9.000", "621204": "10.000", "621205": "12.000", "621206": "9.000", "621207": "14.000", "621208": "7.500", "621209": "19.000", "621210": "7.000", "621214": "5.500", "621218": "5.000", "621222": "5.000", "630030": "5.000", "630031": "8.500", "630032": "14.000", "630033": "6.000", "630034": "6.000", "630035": "6.000", "630036": "7.000", "630037": "5.500", "630038": "7.000", "630039": "7.000", "630040": "8.000", "670113": "50.000", "680085": "80.000", "680466": "210.000", "680477": "210.000", "680532": "345.000", "680534": "230.000", "680537": "550.000", "680539": "285.000", "680552": "110.000", "680564": "275.000", "680571": "420.000", "680572": "850.000", "680592": "1.700.000", "680597": "650.000", "680598": "570.000", "680599": "350.000", "680675": "70.000", "680848": "260.000", "680850": "155.000", "681090": "850.000", "681100": "600.000", "681101": "420.000", "681102": "550.000", "681103": "250.000", "681104": "790.000", "681105": "700.000", "681106": "580.000", "681107": "1.800.000", "681108": "1.250.000", "681109": "320.000", "681110": "500.000", "681111": "850.000", "681112": "320.000", "681113": "520.000", "681115": "550.000", "681116": "420.000", "681120": "250.000", "681122": "710.000", "710418": "390.000", "711300": "735.000", "711305": "735.000", "711307": "735.000", "712115": "195.000", "712116": "210.000", "712117": "210.000", "712118": "210.000", "712120": "25.000", "730459": "75.000", "749000": "130.000", "751000": "40.000", "751002": "48.000", "751003": "40.000", "751004": "70.000", "751005": "40.000", "751007": "40.000", "751008": "47.000", "751009": "57.000", "751010": "80.000", "760060": "95.000", "770522": "225.000", "800170": "85.000", "800173": "65.000", "830240": "17.000", "830241": "17.000", "830242": "17.000", "830243": "17.000", "830246": "17.000", "830247": "17.000", "830249": "28.500", "830250": "26.500", "830251": "30.000", "830252": "30.000", "830253": "4.500", "830254": "5.500", "830255": "5.500", "830260": "7.250", "830261": "8.000", "830262": "10.500", "830263": "14.000", "830264": "17.500", "830265": "20.000", "830266": "10.500", "830267": "12.500", "830268": "12.500", "830269": "13.500", "830270": "16.000", "830273": "18.500", "830276": "39.000", "830277": "51.000", "830278": "59.000", "830280": "14.000", "830281": "14.000", "830282": "14.000", "830283": "14.000", "830284": "14.000", "830285": "14.000", "830286": "16.500", "830287": "16.500", "830288": "16.500", "830290": "14.000", "830291": "14.000", "830293": "14.000", "830294": "14.000", "830295": "14.000", "830296": "14.000", "830313": "30.000", "830314": "30.000", "830318": "55.000", "830319": "55.000", "830322": "26.000", "830323": "26.000", "830324": "26.000", "830325": "28.000", "830327": "26.000", "830328": "26.000", "830329": "26.000", "830334": "47.000", "830335": "47.000", "830337": "47.000", "830340": "47.000", "830342": "47.000", "830345": "25.000", "830346": "25.000", "830350": "28.000", "830351": "28.000", "830352": "28.000", "830353": "28.000", "830354": "55.000", "830355": "59.000", "830356": "64.000", "830357": "72.000", "830358": "79.500", "900376": "710.000", "900379": "65.000", "900382": "95.000", "900383": "95.000", "900397": "1.590.000", "900398": "1.400.000", "900621": "100.000", "900806": "75.000", "900810": "18.000", "901001": "70.000", "901005": "70.000", "901010": "70.000", "901150": "120.000", "901152": "135.000", "901265": "115.000", "901273": "95.000", "901408": "150.000", "901410": "120.000", "901411": "80.000", "901412": "17.000", "901500": "190.000", "901600": "55.000", "901601": "500.000", "901610": "60.000", "901611": "550.000", "901620": "65.000", "901621": "600.000", "904000": "100.000", "904100": "8.000", "920120": "15.000", "920140": "8.600", "920141": "8.600", "920142": "8.600", "920143": "8.600", "920146": "50.000", "920147": "50.000", "920150": "550.000", "920184": "45.000", "920392": "95.000", "920394": "150.000", "920398": "190.000", "920414": "300.000", "920415": "300.000", "920420": "300.000", "921063": "100.000", "921140": "90.000", "940178": "90.000", "940179": "90.000", "990060": "65.000", "DES149010": "1.350.000", "DES150080": "185.000", "DES151202": "250.000", "DES151562": "220.000", "DES151563": "420.000", "DES151564": "520.000", "DES151611": "450.000", "DES151612": "550.000", "DES190001": "70.000", "DES191100": "325.000", "DES191110": "265.000", "DES320154": "820.000", "DES320202": "650.000", "DES320207": "1.400.000", "DES320259": "1.425.000", "DES320270": "1.990.000", "DES320275": "1.750.000", "DES320522": "2.200.000", "DES320850": "1.750.000", "DES321201": "600.000", "DES321202": "790.000", "DES321203": "140.000", "DES323500": "140.000", "DES325000": "400.000", "DES400258": "35.000", "DES440220": "70.000", "DES510130": "155.000", "DES611034": "335.000", "DES650225": "125.000", "DES680467": "175.000", "DES680470": "110.000", "DES680507": "140.000", "DES680509": "1.400.000", "DES680512": "245.000", "DES680513": "1.600.000", "DES680514": "1.900.000", "DES680516": "1.200.000", "DES680517": "1.100.000", "DES680518": "1.100.000", "DES680525": "150.000", "DES680529": "80.000", "DES680531": "65.000", "DES680532": "65.000", "DES680537": "65.000", "DES680539": "285.000", "DES680540": "125.000", "DES680549": "250.000", "DES680552": "65.000", "DES680554": "570.000", "DES680557": "210.000", "DES680561": "520.000", "DES681101": "415.000", "DES710031": "390.000", "DES710240": "120.000", "DES710422": "375.000", "DES750100": "95.000", "DES750185": "850.000", "DES750186": "1.125.000", "DES750190": "25.000", "DES750300": "185.000", "DES750301": "210.000", "DES750302": "250.000", "DES750305": "360.000", "DES750310": "320.000", "DES750315": "380.000", "DES750325": "275.000", "DES750330": "375.000", "DES750335": "420.000", "DES750340": "520.000", "DES750420": "220.000", "DES750422": "3.550.000", "DES750427": "227.500", "DES750428": "227.500", "DES750429": "227.500", "DES770700": "75.000", "DES880051": "1.400.000", "DES880052": "1.400.000", "DES880053": "1.400.000", "DES880054": "1.400.000", "DES880055": "1.400.000", "DES880070": "1.275.000", "DES880071": "1.275.000", "DES880072": "1.275.000", "DES880073": "1.275.000", "DES880074": "1.275.000", "DES880075": "1.275.000", "DES880091": "1.100.000", "DES880092": "1.100.000", "DES901152": "125.550", "DES901411": "80.000", "DES920155": "1.650.000", "DES920284": "400.000", "DES941058": "285.000", "DES941059": "195.000", "LIQ150970": "670.000", "LIQ150982": "3.500.000", "LIQ150983": "3.500.000", "LIQ150985": "850.000", "LIQ150995": "1.390.000", "LIQ150996": "1.350.000", "LIQ151190": "320.000", "LIQ170135": "200.000", "LIQ260048": "1.800.000", "LIQ260276": "3.300.000", "LIQ260560": "1.150.000", "LIQ320019": "350.000", "LIQ320069": "330.000", "LIQ320156": "1.800.000", "LIQ320202": "600.000", "LIQ320260": "1.650.000", "LIQ320264": "1.800.000", "LIQ320445": "330.000", "LIQ320450": "275.000", "LIQ320511": "3.300.000", "LIQ320800": "1.000.000", "LIQ320850": "1.500.000", "LIQ321000": "285.000", "LIQ322500": "1.500.000", "LIQ324100": "850.000", "LIQ610902": "99.000", "LIQ610962": "155.000", "LIQ610964": "115.000", "LIQ680465": "200.000", "LIQ680554": "530.000", "LIQ680555": "285.000", "LIQ680558": "225.000", "LIQ680595": "320.000", "LIQ680597": "1.700.000", "LIQ680598": "570.000", "LIQ680599": "350.000", "LIQ680670": "35.000", "LIQ710031": "380.000", "LIQ750301": "190.000", "LIQ750330": "340.000", "LIQ750428": "210.000", "LIQ750429": "210.000", "LIQ770301": "465.000", "LIQ800160": "40.000", "LIQ800170": "85.000", "LIQ800173": "65.000", "LIQ800175": "60.000", "LIQ800186": "60.000", "LIQ920110": "70.000"}

# =====================================================================
# CAMPAÑAS CON FECHA (reglas fechadas de la tarifa SALGS en Odoo)
# El botón del catálogo muestra la campaña vigente o, si no hay ninguna,
# la próxima. Cuando pasan todas, el botón no aparece.
# Fechas en UTC (Paraguay = UTC-3).
# =====================================================================
CAMPANAS = [
    {"nombre": "🖤 BLACK FRIDAY", "desde": "2026-11-27 03:00:00", "hasta": "2026-12-01 02:59:59",
     "msg": "Black Friday: del viernes 27/11 al lunes 30/11. Los productos aparecen acá cuando empieza la promo.",
     "color": "#000000"},
    {"nombre": "🎯 FERIA DE ARMAS", "desde": "2026-12-17 03:00:00", "hasta": "2026-12-20 02:59:59",
     "msg": "Feria de Armas 2026: del jueves 17/12 al sábado 19/12. Los productos aparecen acá cuando empieza la feria.",
     "color": "#081226"},
]

def campana_actual(ahora_utc):
    """Campaña vigente; si no hay, la próxima; si ya pasaron todas, None."""
    for c in CAMPANAS:
        if c["desde"] <= ahora_utc <= c["hasta"]:
            return c
    futuras = [c for c in CAMPANAS if c["desde"] > ahora_utc]
    return min(futuras, key=lambda c: c["desde"]) if futuras else None

def obtener_stock_publicable(models, uid):
    """Devuelve {product_id: cantidad} sumando SOLO las ubicaciones internas que
    NO pertenecen a los almacenes de ALMACENES_EXCLUIDOS.
    Reemplaza a qty_available, que suma todas las ubicaciones internas."""
    wh_data = models.execute_kw(DB, uid, API_KEY, 'stock.warehouse', 'search_read',
        [[['company_id', '=', 1]]], {'fields': ['id', 'name', 'code', 'view_location_id']})
    if not isinstance(wh_data, list):
        wh_data = []

    codigos_excluidos = [c.upper().strip() for c in ALMACENES_EXCLUIDOS]
    loc_excluidas = []
    encontrados = []
    for wh in wh_data:
        code = str(wh.get('code') or '').upper().strip()
        if code in codigos_excluidos and wh.get('view_location_id'):
            loc_excluidas.append(wh['view_location_id'][0])
            encontrados.append(code)

    faltantes = [c for c in codigos_excluidos if c not in encontrados]
    print(f"  Almacenes excluidos del stock: {', '.join(encontrados) if encontrados else '(ninguno)'}")
    if faltantes:
        print(f"  ! Aviso: estos códigos de almacén no existen en Odoo: {', '.join(faltantes)}")
    disponibles = sorted({str(w.get('code') or '').upper().strip() for w in wh_data} - set(encontrados))
    print(f"  Almacenes que SÍ suman: {', '.join(disponibles) if disponibles else '(ninguno)'}")

    dominio = [['company_id', '=', 1], ['location_id.usage', '=', 'internal']]
    if loc_excluidas:
        dominio = ['&', '&',
                   ['company_id', '=', 1],
                   ['location_id.usage', '=', 'internal'],
                   '!', ['location_id', 'child_of', loc_excluidas]]

    grupos = models.execute_kw(DB, uid, API_KEY, 'stock.quant', 'read_group',
        [dominio, ['quantity:sum'], ['product_id']], {'lazy': False})
    if not isinstance(grupos, list):
        grupos = []

    stock = {}
    for g in grupos:
        pid = g.get('product_id')
        if not pid:
            continue
        pid = pid[0] if isinstance(pid, list) else pid
        stock[pid] = float(g.get('quantity') or 0.0)

    print(f"  Productos con stock publicable: {len(stock)}")
    return stock


def main():
    try:
        common = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/common')
        uid = common.authenticate(DB, USER, API_KEY, {})
        models = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/object')

        print("Conectado a Odoo exitosamente. Extrayendo datos de la empresa...")
        comp_data = models.execute_kw(DB, uid, API_KEY, 'res.company', 'search_read', [[['id', '=', 1]]], {'fields': ['logo_web']})
        logo_base64 = ""
        if isinstance(comp_data, list) and comp_data and comp_data[0].get('logo_web'):
            logo_base64 = comp_data[0]['logo_web']
            if isinstance(logo_base64, bytes):
                logo_base64 = logo_base64.decode('utf-8')

        print("Extrayendo listas de precios...")
        pl_data = models.execute_kw(DB, uid, API_KEY, 'product.pricelist', 'search_read',
            [[['company_id', '=', 1]]], {'fields': ['id', 'name'], 'limit': 500})

        if not isinstance(pl_data, list):
            pl_data = []

        pl_name_mapping = {}
        for pl in pl_data:
            raw_name = str(pl.get('name') or "").upper().strip()
            if "USD" in raw_name or "PROMO" in raw_name or "DIA CONTI" in raw_name:
                continue

            nombre = None
            if "DIST" in raw_name and "1" in raw_name: nombre = "DIST 1"
            elif "DIST" in raw_name and "2" in raw_name: nombre = "DIST 2"
            elif "CONGS" in raw_name: nombre = "CONGS"
            elif "CREGS" in raw_name: nombre = "CREGS"
            elif "MAYGS" in raw_name: nombre = "MAYGS"
            elif "SALGS" in raw_name: nombre = "SALGS"

            if nombre:
                pl_name_mapping[pl['id']] = nombre

        orden_precios = ["CONGS", "DIST 1", "DIST 2", "CREGS", "MAYGS", "SALGS"]

        print("Extrayendo items de listas de precios (AMPLIADO Y BLINDADO ANTI-CEROS)...")
        pl_ids_to_fetch = list(pl_name_mapping.keys())
        pl_items = models.execute_kw(DB, uid, API_KEY, 'product.pricelist.item', 'search_read',
            [[['pricelist_id', 'in', pl_ids_to_fetch]]],
            {'fields': ['pricelist_id', 'product_tmpl_id', 'product_id', 'fixed_price', 'date_start', 'date_end'], 'limit': 300000})

        if not isinstance(pl_items, list):
            pl_items = []

        # =====================================================================
        # REGLAS CON FECHA (promos como Black Friday)
        # Una regla con fecha de inicio/fin solo vale mientras está vigente.
        # Antes se leían todas sin mirar la fecha: el precio de una promo que
        # todavía no había empezado se mostraba como precio normal, y a los
        # productos PROMO el catálogo le sumaba otro 30% encima (doble descuento).
        # Ahora:
        #   - las reglas sin fecha son el precio normal;
        #   - las reglas con fecha vigente son el precio promocional;
        #   - las reglas con fecha que no empezaron o ya terminaron se ignoran.
        # Odoo guarda las fechas en UTC, igual que este "ahora".
        # =====================================================================
        ahora_utc = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')

        mapa_precios_tmpl = {}
        mapa_precios_prod = {}
        mapa_promo_tmpl = {}
        mapa_promo_prod = {}

        def _guardar(mapa, clave, tarifa, precio):
            if clave not in mapa: mapa[clave] = {}
            mapa[clave][tarifa] = max(precio, mapa[clave].get(tarifa, 0.0))

        for item in pl_items:
            pl_id = item['pricelist_id'][0] if item.get('pricelist_id') else None
            if not pl_id or pl_id not in pl_name_mapping: continue

            nombre_tarifa = pl_name_mapping[pl_id]
            precio = float(item.get('fixed_price') or 0.0)
            if precio <= 0: continue

            fecha_ini = item.get('date_start') or ''
            fecha_fin = item.get('date_end') or ''
            con_fecha = bool(fecha_ini or fecha_fin)
            if fecha_ini and fecha_ini > ahora_utc: continue   # promo que todavía no empezó
            if fecha_fin and fecha_fin < ahora_utc: continue   # promo que ya terminó

            # Misma lógica de siempre (variante y plantilla), pero las reglas con
            # fecha vigente van a sus propios mapas de promo.
            destino_tmpl = mapa_promo_tmpl if con_fecha else mapa_precios_tmpl
            destino_prod = mapa_promo_prod if con_fecha else mapa_precios_prod

            tmpl_id = item.get('product_tmpl_id')
            if tmpl_id:
                t_id = tmpl_id[0] if isinstance(tmpl_id, list) else tmpl_id
                _guardar(destino_tmpl, t_id, nombre_tarifa, precio)

            prod_id = item.get('product_id')
            if prod_id:
                p_id = prod_id[0] if isinstance(prod_id, list) else prod_id
                _guardar(destino_prod, p_id, nombre_tarifa, precio)

        print("Extrayendo productos base de Odoo...")
        filtros = [['sale_ok', '=', True], ['active', '=', True], ['company_id', '=', 1]]
        campos = ['id', 'name', 'default_code', 'qty_available', 'categ_id', 'product_brand_id', 'product_tmpl_id']
        products = models.execute_kw(DB, uid, API_KEY, 'product.product', 'search_read', [filtros], {'fields': campos, 'limit': 50000})

        if not isinstance(products, list):
            products = []

        print(f"Se encontraron {len(products)} productos. Extrayendo imágenes...")
        product_ids = [p['id'] for p in products]
        imagenes_dict = {}
        chunk_size = 300

        for i in range(0, len(product_ids), chunk_size):
            chunk_ids = product_ids[i:i+chunk_size]
            try:
                img_data = models.execute_kw(DB, uid, API_KEY, 'product.product', 'search_read', [[['id', 'in', chunk_ids]]], {'fields': ['id', 'image_128']})
                if isinstance(img_data, list):
                    for img in img_data:
                        if img.get('image_128'):
                            val = img['image_128']
                            imagenes_dict[img['id']] = val.decode('utf-8') if isinstance(val, bytes) else val
            except Exception as e_chunk:
                pass

        print("Calculando stock publicable por almacén...")
        stock_publicable = obtener_stock_publicable(models, uid)

        categorias_datos = {}
        orden_hojas = [
            "Todo", "Municiones", "Armas", "Cargadores", "ASG", "TSS", "CROSMAN", "UMAREX",
            "DOBERMAN RIFLES", "DOBERMAN MOCHILAS", "DOBERMAN BOTAS", "DOBERMAN LINTERNAS", "DOBERMAN BALINES",
            "VECTOR OPTICS", "KONUS", "BWC", "TRUGLO", "MIGUEL NIETO", "NTK", "COLEMAN", "IMALENT",
            "APOLO", "AITOR", "ROCKY BOOTS", "KCI", "NITECORE", "CATERPILLAR", "POLYMER", "SNAKE",
            "FOBUS", "BERETTA MOD", "B.E ARMOR", "OTRO"
        ]
        for hoja in orden_hojas: categorias_datos[hoja] = []

        print("Filtrando catálogo minorista...")
        for p in products:
            ref = str(p.get('default_code') or "").upper().strip()
            if ref.startswith("AVE") or ref.startswith("NSE") or ref.startswith("INT"): continue

            categoria_str = p['categ_id'][1].upper() if p.get('categ_id') else ""
            desc = str(p.get('name') or "").upper()

            palabras_bloqueadas = ["VITALICA", "RRHH", "UNIFORME", "SERVICIO TECNICO", "GASTO", "CONSUMO INTERNO", "ACTIVO FIJO", "OFICINA"]
            if any(pb in categoria_str or pb in desc for pb in palabras_bloqueadas): continue

            # STOCK: solo almacenes publicables.
            # SR44 SÍ suma; se excluyen INDGM, NSE, PESS, LIC e IR.
            stock = float(stock_publicable.get(p['id'], 0.0))

            tmpl_id = p['product_tmpl_id'][0] if p.get('product_tmpl_id') else 0
            prod_id = p['id']
            marca_str = p['product_brand_id'][1].upper() if p.get('product_brand_id') else "SIN MARCA"

            # ASEGURAMOS QUE LAS ARMAS TENGAN PRECIO SALGS
            es_arma = "ARMA" in categoria_str and "ACCESORIO" not in categoria_str
            if es_arma:
                precio_salgs = mapa_precios_prod.get(prod_id, {}).get("SALGS")
                if not precio_salgs or precio_salgs <= 0:
                    precio_salgs = mapa_precios_tmpl.get(tmpl_id, {}).get("SALGS", 0.0)
                if float(precio_salgs or 0) <= 0: continue

            # ===========================================================
            # 30% OFF: SE DEFINE **SOLO** POR LA CATEGORIA DE PRODUCTO
            # Si el categ_id contiene "PROMO" -> va con descuento.
            # ===========================================================
            es_promo = "PROMO" in categoria_str

            # AHORA EL PRODUCTO SE VA A SU MARCA SIEMPRE (Ignora si es promo para la caja)
            hoja = "OTRO"
            if "MUNICION" in categoria_str: hoja = "Municiones"
            elif es_arma: hoja = "Armas"
            elif "ASG" in categoria_str or "ASG" in marca_str or "ASG" in desc: hoja = "ASG"
            elif "TSS" in marca_str: hoja = "TSS"
            elif "CROSMAN" in marca_str: hoja = "CROSMAN"
            elif "UMAREX" in marca_str: hoja = "UMAREX"
            elif "VECTOR" in marca_str: hoja = "VECTOR OPTICS"
            elif "KONUS" in marca_str: hoja = "KONUS"
            elif "BWC" in marca_str: hoja = "BWC"
            elif "TRUGLO" in marca_str: hoja = "TRUGLO"
            elif "MIGUEL" in marca_str: hoja = "MIGUEL NIETO"
            elif "NTK" in marca_str: hoja = "NTK"
            elif "COLEMAN" in marca_str: hoja = "COLEMAN"
            elif "IMALENT" in marca_str: hoja = "IMALENT"
            elif "APOLO" in marca_str: hoja = "APOLO"
            elif "AITOR" in marca_str: hoja = "AITOR"
            elif "ROCKY" in marca_str: hoja = "ROCKY BOOTS"
            elif "KCI" in marca_str: hoja = "KCI"
            elif "NITECORE" in marca_str: hoja = "NITECORE"
            elif "CATERPILLAR" in marca_str: hoja = "CATERPILLAR"
            elif "POLYMER" in marca_str: hoja = "POLYMER"
            elif "SNAKE" in marca_str: hoja = "SNAKE"
            elif "FOBUS" in marca_str: hoja = "FOBUS"
            elif "BERETTA" in marca_str: hoja = "BERETTA MOD"
            elif "B.E" in marca_str: hoja = "B.E ARMOR"

            if "DOBERMAN" in marca_str:
                if "RIFLE" in desc: hoja = "DOBERMAN RIFLES"
                if "MOCHIL" in desc: hoja = "DOBERMAN MOCHILAS"
                if "BOTA" in desc: hoja = "DOBERMAN BOTAS"
                if "LINTERNA" in desc: hoja = "DOBERMAN LINTERNAS"
                if "BALIN" in desc: hoja = "DOBERMAN BALINES"

            if "CARGADOR" in desc and not any(x in desc for x in ["PORTA", "BASE", "PISO", "ACOPLE"]) and not es_promo:
                hoja = "Cargadores"

            p['stock_calculado'] = stock
            p['hoja_asignada'] = hoja
            p['marca_limpia'] = p['product_brand_id'][1] if p.get('product_brand_id') else "Sin Marca"
            # ETIQUETA PARA JS
            p['es_promo'] = True if es_promo else False

            def _precio(mapa_prod, mapa_tmpl, tarifa):
                val = mapa_prod.get(prod_id, {}).get(tarifa)
                if not val or val <= 0:
                    val = mapa_tmpl.get(tmpl_id, {}).get(tarifa, 0.0)
                return float(val or 0.0)

            p_precios = []
            p['oferta_vigente'] = None
            for tarifa in orden_precios:
                normal = _precio(mapa_precios_prod, mapa_precios_tmpl, tarifa)
                promo = _precio(mapa_promo_prod, mapa_promo_tmpl, tarifa)
                if promo > 0 and tarifa == "SALGS" and normal > promo:
                    # Promo vigente en SALGS: se muestra el normal tachado y la
                    # promo como oferta, sin sumar el 30% de PROMO encima.
                    p['oferta_vigente'] = promo
                    p_precios.append(normal)
                elif promo > 0:
                    p_precios.append(promo)
                else:
                    p_precios.append(normal)

            p['lista_precios_vals'] = p_precios

            categorias_datos[hoja].append(p)
            categorias_datos["Todo"].append(p)

        print("Separando datos livianos...")
        productos_js = []
        imagenes_js = {}

        for p in categorias_datos["Todo"]:
            base_price = 0.0
            for val in p['lista_precios_vals']:
                if float(val or 0.0) > 0:
                    base_price = float(val)
                    break

            cod_limpio = str(p.get('default_code') or '-').strip()
            nombre_limpio = str(p.get('name') or '')

            prod_dict = {
                "c": cod_limpio,
                "n": nombre_limpio,
                "m": p['marca_limpia'],
                "s": int(p['stock_calculado']),
                "h": p['hoja_asignada'],
                "l": p['es_promo'], # promo flag (categoria con PROMO)
                "pr": base_price,
                "p": {}
            }

            img_base64 = imagenes_dict.get(p['id'])
            if img_base64:
                imagenes_js[cod_limpio] = img_base64

            for idx, precio in enumerate(p['lista_precios_vals']):
                pl_name = orden_precios[idx]
                precio_val = float(precio or 0.0)
                if precio_val > 0:
                    prod_dict["p"][pl_name] = f"{int(round(precio_val)):,}".replace(",", ".") + " Gs."

            # Promo con fecha vigente en SALGS (ej. Black Friday): precio y % de descuento
            oferta = p.get('oferta_vigente')
            normal_salgs = p['lista_precios_vals'][orden_precios.index("SALGS")]
            if oferta and normal_salgs > 0:
                prod_dict["o"] = f"{int(round(oferta)):,}".replace(",", ".") + " Gs."
                prod_dict["d"] = int(round((1 - oferta / normal_salgs) * 100))

            productos_js.append(prod_dict)

        json_str = json.dumps(productos_js)
        json_images_str = json.dumps(imagenes_js)
        json_ofertas_str = json.dumps(PRECIOS_LIQUIDACION_EXACTOS)
        logo_html = f"data:image/png;base64,{logo_base64}" if logo_base64 else ""

        print("Generando index.html...")

        html = """<!DOCTYPE html><html lang='es'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'><title>Catálogo Salón - Camping 44</title>
        <link href='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css' rel='stylesheet'>
        <script src='https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js'></script>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js"></script>
        <script src="https://cdnjs.cloudflare.com/ajax/libs/jspdf-autotable/3.5.31/jspdf.plugin.autotable.min.js"></script>
        <style>
            body{background-color:#f4f6f9;font-family:'Segoe UI',sans-serif;padding-bottom:80px;}
            .stock-rojo{background-color:#FEE2E2!important;color:#991B1B;}
            .stock-amarillo{background-color:#FEF3C7!important;color:#92400E;}
            .stock-verde{background-color:#D1FAE5!important;color:#065F46;}
            .desktop-sidebar{position:sticky;top:0;height:100vh;overflow-y:auto;background:#fff;border-right:1px solid #e5e7eb;padding:25px 15px;box-shadow:2px 0 10px rgba(0,0,0,0.03);}
            .btn-filtro{color:#081226;font-size:0.9rem;padding:9px 14px;font-weight:600;border-radius:30px;border:1px solid #dee2e6;text-align:left;width:100%;cursor:pointer;background:#fff;transition:0.2s;margin-bottom:4px;}
            .btn-filtro.active{background-color:#081226;color:white;border-color:#081226;}
            .btn-filtro[data-filtro="PROMO_FECHA"] { color: ##CAMP_COLOR##; border-color: ##CAMP_COLOR##; background-color: #fff; font-weight: 700; }
            .btn-filtro[data-filtro="PROMO_FECHA"].active { background-color: ##CAMP_COLOR##; color: #fff; border-color: ##CAMP_COLOR##; }
            .btn-filtro[data-filtro="🔥 PROMO"] { color: #dc3545; border-color: #f8d7da; background-color: #fff5f5; }
            .btn-filtro[data-filtro="🔥 PROMO"].active { background-color: #dc3545; color: white; border-color: #dc3545; }
            
            .btn-tarifa{color:#166534;font-size:0.9rem;padding:8px 12px;font-weight:600;border-radius:30px;border:1px solid #bbf7d0;text-align:left;width:100%;cursor:pointer;background:#f0fdf4;transition:0.2s;margin-bottom:5px;}
            .btn-tarifa.active{background-color:#166534;color:white;border-color:#166534;}
            .pdf-panel{background:#fff;border:1px solid #e5e7eb;border-radius:14px;padding:15px;display:flex;flex-wrap:wrap;gap:15px;align-items:center;justify-content:space-between;}
            .pdf-panel-title{font-size:0.85rem;font-weight:800;color:#dc3545;margin:0;}
            .check-group{display:flex;flex-wrap:wrap;gap:20px;align-items:center;}
            .tarjeta-contenedor{contain: content;}
            .producto-img{width:100%;height:140px;object-fit:contain;background:white;padding:5px;}
            @media(min-width:768px){.producto-img{height:185px;}}
            .card-producto{border-radius:14px;overflow:hidden;background:#fff;border:1px solid #e5e7eb;height:100%;transition:transform 0.15s;}
            .price-box{background:#f9fafb;border-radius:8px;padding:5px;font-size:0.75rem;text-align:center;border:1px solid #e5e7eb;height:100%;display:flex;flex-direction:column;justify-content:center;}
            .zona-seguridad{display:none;}
            .mobile-header{background:#fff;border-bottom:1px solid #e5e7eb;position:sticky;top:0;z-index:1020;padding:12px 20px;}
            .btn-floating-menu{position:fixed;bottom:20px;right:20px;z-index:1030;background:#081226;color:#fff;border:none;padding:14px 28px;border-radius:30px;font-weight:bold;box-shadow:0 4px 15px rgba(0,0,0,0.25);}
            @media print{#web-app{display:none!important;}#print-placeholder{display:block!important;width:100%;}.print-table{width:100%!important;border-collapse:collapse!important;margin-top:20px;}.print-table th{background-color:#081226!important;color:white!important;padding:8px;font-size:11px;text-align:center;}.print-table td{padding:6px;border:1px solid #ddd;font-size:11px;vertical-align:middle;}}
            .custom-check-spacing { margin-right: 15px !important; margin-bottom: 5px !important; }
        </style></head><body><div id="web-app">
        
        <div class="mobile-header d-flex justify-content-between align-items-center d-lg-none shadow-sm">
            <img src="##LOGO_HTML##" alt="Logo" style="height:55px; object-fit:contain; max-width:180px;">
            <button class="btn btn-sm btn-danger fw-bold rounded-pill px-3" onclick="toggleModoSeguridad()" id="btnToggleSeguridadMob">🔓 Seguridad</button>
        </div>

        <button class="btn-floating-menu d-lg-none shadow" data-bs-toggle="offcanvas" data-bs-target="#sidebarOffcanvas">📦 Categorías / Marcas</button>

        <div class="offcanvas offcanvas-start" id="sidebarOffcanvas" style="width:280px;">
            <div class="offcanvas-header border-bottom">
                <h5 class="offcanvas-title fw-bold">Filtros de Catálogo</h5>
                <button type="button" class="btn-close" data-bs-dismiss="offcanvas"></button>
            </div>
            <div class="offcanvas-body bg-light" id="contenedorFiltrosMovil"></div>
        </div>

        <div class='container-fluid'><div class='row'>
        
        <div class='col-lg-2 d-none d-lg-block desktop-sidebar' id="sidebarDesktop">
            <div class='text-center mb-3'><img src='##LOGO_HTML##' alt='Logo' style='height:75px;max-width:100%;object-fit:contain;'><h5 class='fw-bold mt-2 text-dark' style="font-size:1.05rem;">Catálogo de Salón</h5></div>
            <button id="btnToggleSeguridad" class="btn btn-outline-danger btn-sm w-100 fw-bold rounded-pill mb-3" onclick="toggleModoSeguridad()">🔓 Modo Clientes Seguridad</button>
            <div id="seccionFiltrosMaster">
                <h6 class='fw-bold mb-2 text-success px-1' style='font-size:0.8rem;'>1. TARIFA EN PANTALLA</h6>
                <ul class='nav flex-column gap-1 mb-3'>
                    <li class='nav-item'><button class='btn-tarifa active' data-tarifa='Todas'>👁️ Mostrar Todas</button></li>
                    <li class='nav-item'><button class='btn-tarifa' data-tarifa='SALGS'>💲 Tarifa SALGS (Salón)</button></li>
                    <li class='nav-item zona-seguridad'><button class='btn-tarifa' data-tarifa='MAYGS'>🛡️ Tarifa MAYGS</button></li>
                    <li class='nav-item zona-seguridad'><button class='btn-tarifa' data-tarifa='DIST 1'>🛡️ Tarifa DIST 1</button></li>
                    <li class='nav-item zona-seguridad'><button class='btn-tarifa' data-tarifa='DIST 2'>🛡️ Tarifa DIST 2</button></li>
                    <li class='nav-item zona-seguridad'><button class='btn-tarifa' data-tarifa='CREGS'>🛡️ Tarifa CREGS</button></li>
                    <li class='nav-item zona-seguridad'><button class='btn-tarifa' data-tarifa='CONGS'>🛡️ Tarifa CONGS</button></li>
                </ul>
                <hr>
                <h6 class='fw-bold mb-2 text-dark px-1' style='font-size:0.8rem;'>2. FILTRAR CATEGORÍA</h6>
                <ul class='nav flex-column gap-1' id="listaCategoriasM">"""
        
        html = html.replace('##LOGO_HTML##', logo_html)
        
        # Generar los botones dinámicos (contando los PROMO al vuelo)
        total_promo = sum(1 for p in productos_js if p["l"] == True)
        # Sector de la campaña con fecha (Black Friday, Feria de Armas...): productos con
        # precio promocional de Odoo vigente (campo "o"). Fuera de la fecha queda vacío (0).
        total_campana = sum(1 for p in productos_js if p.get("o"))
        camp = campana_actual(datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S'))
        
        html += f"<li class='nav-item'><button class='btn-filtro active' data-filtro='Todo'>📦 Todo ({len(productos_js)})</button></li>"
        if camp:
            html += f"<li class='nav-item'><button class='btn-filtro' data-filtro='PROMO_FECHA'>{camp['nombre']} ({total_campana})</button></li>"
        html += f"<li class='nav-item'><button class='btn-filtro' data-filtro='🔥 PROMO'>🔥 PROMO ({total_promo})</button></li>"

        for hoja in orden_hojas:
            if hoja in ["Todo", "🔥 PROMO", "PROMO_FECHA"]: continue
            pandas_clone = categorias_datos[hoja]
            if not pandas_clone: continue
            html += f"<li class='nav-item'><button class='btn-filtro' data-filtro='{hoja}'>📦 {hoja} ({len(pandas_clone)})</button></li>"

        html += """</ul></div></div>
        
        <div class='col-12 col-lg-10 py-3'>
            <div class='row g-2 mb-3'>
                <div class='col-12 col-md-8'><input type='text' id='buscadorWeb' class='form-control form-control-lg border-2 shadow-sm rounded-pill px-4' placeholder='🔍 Escribe código o nombre para buscar...'></div>
                <div class='col-12 col-md-4'><select id='ordenarPor' class='form-select form-select-lg border-2 shadow-sm rounded-pill'><option value='default'>⇅ Ordenar por...</option><option value='az'>🔤 A - Z (Alfabético)</option><option value='za'>🔤 Z - A (Alfabético)</option><option value='stock_desc'>📦 Mayor Stock</option><option value='stock_asc'>📦 Menor Stock</option><option value='precio_asc'>💲 Menor Precio</option><option value='precio_desc'>💲 Mayor Precio</option></select></div>
            </div>
            
            <div class='pdf-panel shadow-sm mb-3'>
                <div class='check-group'>
                    <span class='pdf-panel-title pe-3'>📄 COTIZACIÓN PDF:</span>
                    <div class='form-check form-check-inline custom-check-spacing'><input class='form-check-input check-tarifa-pdf' type='checkbox' value='SALGS' id='chk_SALGS' checked><label class='form-check-label fw-bold text-dark ms-1' for='chk_SALGS'>SALGS</label></div>
                    <div class='form-check form-check-inline custom-check-spacing zona-seguridad'><input class='form-check-input check-tarifa-pdf' type='checkbox' value='MAYGS' id='chk_MAYGS'><label class='form-check-label fw-bold text-danger ms-1' for='chk_MAYGS'>MAYGS</label></div>
                    <div class='form-check form-check-inline custom-check-spacing zona-seguridad'><input class='form-check-input check-tarifa-pdf' type='checkbox' value='DIST 1' id='chk_DIST1'><label class='form-check-label fw-bold text-danger ms-1' for='chk_DIST1'>DIST 1</label></div>
                    <div class='form-check form-check-inline custom-check-spacing zona-seguridad'><input class='form-check-input check-tarifa-pdf' type='checkbox' value='DIST 2' id='chk_DIST2'><label class='form-check-label fw-bold text-danger ms-1' for='chk_DIST2'>DIST 2</label></div>
                    <div class='form-check form-check-inline custom-check-spacing border-start ps-4'><input class='form-check-input' type='checkbox' id='chkMostrarStock' checked><label class='form-check-label small text-muted fw-bold ms-1' for='chkMostrarStock'>📦 Stock</label></div>
                    <div class='form-check form-check-inline custom-check-spacing border-start ps-4'><input class='form-check-input' type='checkbox' id='chkOcultarAgotados' checked><label class='form-check-label small text-muted fw-bold ms-1' for='chkOcultarAgotados'>🚫 Ocultar Agotados</label></div>
                </div>
                <div class="d-flex align-items-center mt-2 mt-md-0">
                    <span id="lblSeleccionados" class="small fw-bold text-primary me-3"></span>
                    <button id='btnGenerarPDF' onclick='descargarPDFNativo()' class='btn btn-danger btn-sm fw-bold px-4 py-2 rounded-pill shadow-sm'>DESCARGAR PDF</button>
                </div>
            </div>
            
            <div class='row row-cols-2 row-cols-md-3 row-cols-lg-4 g-2 g-md-3' id='grilla-productos'></div>
        </div>
        
        </div></div></div></div></div><div id='print-placeholder'></div>
        <script>
            let debounceTimer;
            const PRODUCTOS = ##JSON_DATA##;
            const IMAGENES = ##JSON_IMAGES##;
            const OFERTAS_EXACTAS = ##JSON_OFERTAS##;
            
            let stateCat = 'Todo'; let stateSearch = ''; let stateTarifa = 'Todas'; let stateSort = 'default';
            let modoSeguridadActivo = false;
            let productosFiltrados = []; let paginaActual = 0; const ITEMS_POR_PAGINA = 30;
            let selectedSKUs = new Set();

            document.getElementById('contenedorFiltrosMovil').innerHTML = document.getElementById('seccionFiltrosMaster').innerHTML;

            // Producto con promo de Odoo vigente en SALGS (p.o): se usa ese precio tal cual.
            function tieneOferta(p, tarifa) { return p.l === true || (!!p.o && tarifa === 'SALGS'); }
            function textoDescuento(p, tarifa) { return (p.o && tarifa === 'SALGS') ? p.d : 30; }

            function formatPromo(sku, precioOriginal, p, tarifa) {
                if (p && p.o && tarifa === 'SALGS') return p.o;
                if (p && p.l !== true) return precioOriginal;
                if (OFERTAS_EXACTAS[sku] && OFERTAS_EXACTAS[sku] !== "-") {
                    return OFERTAS_EXACTAS[sku] + ' Gs.';
                }
                if (!precioOriginal || precioOriginal === '-' || precioOriginal === 'Consulte') return '-';
                if (precioOriginal.includes('US$')) {
                    let num = parseFloat(precioOriginal.replace('US$', '').replace(/,/g, '').trim());
                    return `US$ ${(num * 0.7).toFixed(2)}`;
                } else {
                    let num = parseInt(precioOriginal.replace('Gs.', '').replace(/\\./g, '').trim());
                    return Math.round(num * 0.7).toLocaleString('de-DE') + ' Gs.';
                }
            }

            function toggleModoSeguridad() {
                modoSeguridadActivo = !modoSeguridadActivo;
                document.querySelectorAll('.zona-seguridad').forEach(el => {
                    el.style.display = modoSeguridadActivo ? 'block' : 'none';
                    if(el.tagName === 'DIV' || el.tagName === 'INPUT') el.style.display = modoSeguridadActivo ? 'inline-block' : 'none';
                });
                
                document.getElementById('btnToggleSeguridad').innerHTML = modoSeguridadActivo ? '🔒 Salir Seguridad' : '🔓 Modo Clientes Seguridad';
                document.getElementById('btnToggleSeguridad').className = modoSeguridadActivo ? 'btn btn-success btn-sm w-100 fw-bold rounded-pill mb-3' : 'btn btn-outline-danger btn-sm w-100 fw-bold rounded-pill mb-3';
                document.getElementById('btnToggleSeguridadMob').innerHTML = modoSeguridadActivo ? '🔒 Salir' : '🔓 Seguridad';
                document.getElementById('btnToggleSeguridadMob').className = modoSeguridadActivo ? 'btn btn-sm btn-success fw-bold rounded-pill px-3' : 'btn btn-sm btn-danger fw-bold rounded-pill px-3';
                
                if(!modoSeguridadActivo) {
                    stateTarifa = 'Todas';
                    document.querySelectorAll('.btn-tarifa').forEach(b => b.classList.remove('active'));
                    document.querySelectorAll('.btn-tarifa[data-tarifa="Todas"]').forEach(b => b.classList.add('active'));
                    document.querySelectorAll('.check-tarifa-pdf').forEach(cb => { if(cb.value !== 'SALGS') cb.checked = false; });
                }
                aplicarFiltros();
            }

            function toggleProdPDF(sku, isChecked) {
                if (isChecked) selectedSKUs.add(sku);
                else selectedSKUs.delete(sku);
                
                let lbl = document.getElementById('lblSeleccionados');
                if(selectedSKUs.size > 0) {
                    lbl.innerHTML = `🛒 ${selectedSKUs.size} para PDF <a href="javascript:void(0)" onclick="limpiarSeleccion()" class="text-danger ms-1">Limpiar</a>`;
                } else {
                    lbl.innerHTML = '';
                }
            }

            function limpiarSeleccion() {
                selectedSKUs.clear();
                document.getElementById('lblSeleccionados').innerHTML = '';
                document.getElementById('grilla-productos').innerHTML = '';
                paginaActual = 0;
                renderizarPagina();
            }

            function aplicarFiltros() {
                let q = stateSearch.toUpperCase().trim();
                let ocultarAgotados = document.getElementById('chkOcultarAgotados').checked;
                
                productosFiltrados = PRODUCTOS.filter(p => {
                    if (ocultarAgotados && p.s <= 0) return false;
                    
                    let matchCat = false;
                    if (stateCat === 'Todo') matchCat = true;
                    else if (stateCat === '🔥 PROMO') matchCat = p.l === true;
                    else if (stateCat === 'PROMO_FECHA') matchCat = !!p.o;
                    else matchCat = (p.h === stateCat);

                    let matchSearch = (q === '' || p.n.toUpperCase().includes(q) || p.c.toUpperCase().includes(q));
                    let matchTarifa = stateTarifa === 'Todas' ? true : p.p[stateTarifa] !== undefined;
                    return matchCat && matchSearch && matchTarifa;
                });
                
                if (stateSort==='az') productosFiltrados.sort((a,b)=>a.n.localeCompare(b.n));
                else if (stateSort==='za') productosFiltrados.sort((a,b)=>b.n.localeCompare(a.n));
                else if (stateSort==='stock_desc') productosFiltrados.sort((a,b)=>b.s - a.s);
                else if (stateSort==='stock_asc') productosFiltrados.sort((a,b)=>a.s - b.s);
                else if (stateSort==='precio_asc') productosFiltrados.sort((a,b)=>a.pr - b.pr);
                else if (stateSort==='precio_desc') productosFiltrados.sort((a,b)=>b.pr - a.pr);
                
                paginaActual = 0; 
                document.getElementById('grilla-productos').innerHTML = ''; 
                renderizarPagina();
            }

            document.getElementById('ordenarPor').addEventListener('change', function() { stateSort = this.value; aplicarFiltros(); });
            document.getElementById('chkOcultarAgotados').addEventListener('change', aplicarFiltros);

            function renderizarPagina() {
                let start = paginaActual * ITEMS_POR_PAGINA; 
                let end = start + ITEMS_POR_PAGINA;
                let items = productosFiltrados.slice(start, end);
                
                if (items.length === 0 && paginaActual === 0) {
                    let msgVacio = (stateCat === 'PROMO_FECHA' && !stateSearch) ? '##CAMP_MSG##' : 'No se encontraron productos';
                    document.getElementById('grilla-productos').innerHTML = '<div class="col-12 text-center py-5"><h5 class="text-muted">' + msgVacio + '</h5></div>'; return;
                }
                
                let html = '';
                items.forEach(p => {
                    let b64 = IMAGENES[p.c];
                    let imgTag = b64 ? `<img src="data:image/png;base64,${b64}" class="producto-img" loading="lazy">` : `<div class="producto-img d-flex align-items-center justify-content-center text-muted border-bottom"><small style="font-size:0.7rem;">Sin foto</small></div>`;
                    let stockClass = p.s <= 0 ? 'bg-danger text-white' : (p.s <= 5 ? 'stock-rojo' : (p.s <= 20 ? 'stock-amarillo' : 'stock-verde'));
                    let stockText = p.s <= 0 ? 'AGOTADO' : `Stock: ${p.s}`;
                    let badgeLiq = (p.l === true || p.o) ? `<span class='position-absolute top-0 end-0 m-2 badge bg-danger text-white fw-bold shadow' style='font-size:0.8rem; padding:5px 9px; border-radius:8px; z-index:11; letter-spacing:0.5px;'>💥 ${p.o ? p.d : 30}% OFF</span>` : '';
                    
                    if (p.l === true && !p.p['SALGS'] && OFERTAS_EXACTAS[p.c]) {
                        p.p['SALGS'] = '-';
                    }

                    let preciosHtml = '';
                    for (const [tarifa, precio] of Object.entries(p.p)) {
                        if(!modoSeguridadActivo && tarifa !== 'SALGS') continue;
                        
                        if (tieneOferta(p, tarifa)) {
                            let precioOferta = formatPromo(p.c, precio, p, tarifa);
                            if (precioOferta === precio || precio === '-' || precio === 'Consulte') {
                                preciosHtml += `<div class='col-12 p-1'><div class='price-box border-danger' style='background-color:#FFF5F5;'><span class='text-muted d-block fw-bold' style='font-size:0.6rem; line-height:1;'>${tarifa}</span><strong class='text-danger fw-black' style='font-size:0.85rem;'>🔥 Oferta: ${precioOferta}</strong></div></div>`;
                            } else {
                                preciosHtml += `<div class='col-12 p-1'><div class='price-box border-danger' style='background-color:#FFF5F5;'><span class='text-muted d-block fw-bold' style='font-size:0.6rem; line-height:1;'>${tarifa}</span><span class='text-muted text-decoration-line-through d-block small' style='font-size:0.65rem;'>Antes: ${precio}</span><strong class='text-danger fw-black' style='font-size:0.85rem;'>🔥 Oferta: ${precioOferta}</strong></div></div>`;
                            }
                        } else {
                            preciosHtml += `<div class='col-12 col-md-6 p-1'><div class='price-box'><span class='text-muted d-block fw-bold' style='font-size:0.6rem; line-height:1;'>${tarifa}</span><strong class='text-success fw-bold' style='font-size:0.75rem;'>${precio}</strong></div></div>`;
                        }
                    }
                    if(preciosHtml === '') {
                        preciosHtml = `<div class='col-12'><div class='price-box text-muted small fw-semibold py-1'>Consulte</div></div>`;
                    }
                    
                    let checkChecked = selectedSKUs.has(p.c) ? 'checked' : '';

                    html += `<div class='col tarjeta-contenedor'>
                        <div class='card card-producto shadow-sm d-flex flex-column justify-content-between h-100'>
                            <div class='position-relative' style='overflow:hidden;'>
                                ${badgeLiq}
                                ${imgTag}
                                <span class='position-absolute top-0 start-0 m-1 badge bg-dark font-monospace' style='font-size:0.7rem; padding:3px 6px;'>${p.c}</span>
                                <span class='position-absolute bottom-0 end-0 m-1 badge ${stockClass} fw-bold' style='font-size:0.75rem; padding:4px 7px;'>${stockText}</span>
                            </div>
                            <div class='card-body d-flex flex-column justify-content-between p-2 bg-white' style='flex-grow:1;'>
                                <div class='mb-1'>
                                    <h6 class='fw-bold text-dark text-uppercase mb-0' style='font-size:0.78rem; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; height:34px; line-height:1.1;'>${p.n}</h6>
                                    <small class='text-muted d-block font-weight-bold' style='font-size:0.68rem; overflow:hidden; white-space:nowrap; text-overflow:ellipsis;'>${p.m}</small>
                                </div>
                                <div class="form-check mt-1 mb-2">
                                    <input class="form-check-input" type="checkbox" value="${p.c}" id="chk_${p.c}" ${checkChecked} onchange="toggleProdPDF('${p.c}', this.checked)" style="border-color:#0d6efd; cursor:pointer;">
                                    <label class="form-check-label fw-bold text-primary" for="chk_${p.c}" style="font-size:0.75rem; cursor:pointer; user-select:none;">Añadir al PDF</label>
                                </div>
                                <div class='row g-0 pt-1 border-top'>${preciosHtml}</div>
                            </div>
                        </div>
                    </div>`;
                });
                document.getElementById('grilla-productos').insertAdjacentHTML('beforeend', html); 
                paginaActual++;
            }

            window.addEventListener('scroll', () => {
                if ((window.innerHeight + window.scrollY) >= document.body.offsetHeight - 900) {
                    if (paginaActual * ITEMS_POR_PAGINA < productosFiltrados.length) renderizarPagina();
                }
            });

            document.getElementById('buscadorWeb').addEventListener('input', function() {
                clearTimeout(debounceTimer); let query = this.value;
                debounceTimer = setTimeout(() => {
                    stateSearch = query; 
                    aplicarFiltros();
                }, 250);
            });

            document.addEventListener('click', function(e) {
                let filtroBtn = e.target.closest('.btn-filtro');
                if(filtroBtn) {
                    let val = filtroBtn.getAttribute('data-filtro');
                    document.querySelectorAll('.btn-filtro').forEach(b => b.classList.remove('active'));
                    document.querySelectorAll(`.btn-filtro[data-filtro="${val}"]`).forEach(b => b.classList.add('active'));
                    stateCat = val;
                    let buscador = document.getElementById('buscadorWeb');
                    if(buscador.value !== '') { buscador.value = ''; stateSearch = ''; }
                    aplicarFiltros();
                    
                    let canvasEl = document.getElementById('sidebarOffcanvas');
                    let instance = bootstrap.Offcanvas.getInstance(canvasEl);
                    if(instance) instance.hide();
                    window.scrollTo({top:0});
                }

                let tarifaBtn = e.target.closest('.btn-tarifa');
                if(tarifaBtn) {
                    let val = tarifaBtn.getAttribute('data-tarifa');
                    document.querySelectorAll('.btn-tarifa').forEach(b => b.classList.remove('active'));
                    document.querySelectorAll(`.btn-tarifa[data-tarifa="${val}"]`).forEach(b => b.classList.add('active'));
                    stateTarifa = val;
                    aplicarFiltros();
                }
            });

            function descargarPDFNativo() {
                let checkboxes = document.querySelectorAll('.check-tarifa-pdf:checked');
                let tarifasSeleccionadas = Array.from(checkboxes).map(cb => cb.value);
                if (tarifasSeleccionadas.length === 0) { alert('Por favor, tildá al menos 1 Tarifa.'); return; }
                
                let btnPdf = document.getElementById('btnGenerarPDF'); let originalText = btnPdf.innerHTML;
                btnPdf.innerHTML = '⏳ Procesando Archivo...'; btnPdf.disabled = true;

                setTimeout(async () => {
                    try {
                        const { jsPDF } = window.jspdf; const doc = new jsPDF();
                        let mostrarStock = document.getElementById('chkMostrarStock').checked;
                        let logoBase64 = '##LOGO_HTML##';
                        let textX = 14;
                        if (logoBase64.length > 100) {
                            let imgProps = doc.getImageProperties(logoBase64); let imgRatio = imgProps.height / imgProps.width;
                            let targetWidth = 45; let targetHeight = targetWidth * imgRatio;
                            if (targetHeight > 18) { targetHeight = 18; targetWidth = targetHeight / imgRatio; }
                            doc.addImage(logoBase64, 'PNG', 14, 10, targetWidth, targetHeight); textX = 14 + targetWidth + 5;
                        }
                        doc.setFontSize(16); doc.setTextColor(8, 18, 38); doc.text("CAMPING 44", textX, 16);
                        doc.setFontSize(10); doc.setTextColor(100, 100, 100); doc.text("Cotización de Salón", textX, 22);

                        let columnas = ["Img", "Código", "Descripción"];
                        if (mostrarStock) columnas.push("Stock");
                        tarifasSeleccionadas.forEach(t => columnas.push(t));

                        let filas = []; let skusPdf = [];
                        
                        let productosParaPDF = [];
                        if (selectedSKUs.size > 0) {
                            productosParaPDF = PRODUCTOS.filter(p => selectedSKUs.has(p.c));
                        } else {
                            productosParaPDF = productosFiltrados;
                        }

                        productosParaPDF.forEach(p => {
                            let preciosFila = []; let tienePrecio = false;
                            
                            if (p.l === true && !p.p['SALGS'] && OFERTAS_EXACTAS[p.c]) p.p['SALGS'] = '-';

                            tarifasSeleccionadas.forEach(t => { 
                                if (p.p[t]) { 
                                    if (tieneOferta(p, t)) {
                                        let po = formatPromo(p.c, p.p[t], p, t);
                                        preciosFila.push(po + " (" + textoDescuento(p, t) + "% OFF)"); 
                                    } else {
                                        preciosFila.push(p.p[t]); 
                                    }
                                    tienePrecio = true; 
                                } else { 
                                    preciosFila.push('-'); 
                                } 
                            });
                            
                            if (!tienePrecio) return;
                            
                            let nombreFinal = (p.l === true || p.o) ? "[PROMO] " + p.n : p.n;
                            let row = ["", p.c, nombreFinal + "\\nMarca: " + p.m];
                            
                            if (mostrarStock) row.push(p.s <= 0 ? 'AGOTADO' : p.s.toString());
                            preciosFila.forEach(precio => row.push(precio));
                            filas.push(row); 
                            skusPdf.push(p.c);
                        });

                        doc.autoTable({
                            head: [columnas], body: filas, startY: 35, rowPageBreak: 'avoid',
                            styles: { fontSize: 8, valign: 'middle' },
                            headStyles: { fillColor: [8, 18, 38], textColor: 255 },
                            columnStyles: { 0: { cellWidth: 20, halign: 'center' }, 1: { cellWidth: 25 } },
                            bodyStyles: { minCellHeight: 20 },
                            didDrawCell: function(data) {
                                if (data.column.index === 0 && data.cell.section === 'body') {
                                    let sku = skusPdf[data.row.index];
                                    let b64Str = IMAGENES[sku];
                                    if (b64Str) {
                                        try { doc.addImage("data:image/png;base64," + b64Str, 'PNG', data.cell.x + 2, data.cell.y + 2, 16, 16); } catch(e) {}
                                    }
                                }
                            }
                        });
                        doc.save("Cotizacion_Salon_Camping44.pdf");
                        btnPdf.innerHTML = originalText; btnPdf.disabled = false;
                    } catch (err) {
                        alert("Error al armar el PDF."); btnPdf.innerHTML = originalText; btnPdf.disabled = false;
                    }
                }, 100);
            }

            aplicarFiltros();
        </script></body></html>"""

        html = html.replace('##LOGO_HTML##', logo_html)
        html = html.replace('##JSON_DATA##', json_str)
        html = html.replace('##CAMP_COLOR##', camp['color'] if camp else '#081226')
        html = html.replace('##CAMP_MSG##', (camp['msg'] if camp else 'No se encontraron productos').replace("'", "\\'"))
        html = html.replace('##JSON_IMAGES##', json_images_str)
        html = html.replace('##JSON_OFERTAS##', json_ofertas_str)

        with open("index.html", "w", encoding="utf-8") as f:
            f.write(html)

    except Exception as e:
        print(f"ERROR FATAL: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
