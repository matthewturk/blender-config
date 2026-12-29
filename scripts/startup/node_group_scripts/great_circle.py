"""Node group "Make Curves" as nodebpy code.

Exported by Script Runner from /home/mturk/avl-blender/Globe with Links.blend
on 2026-11-13 with nodebpy 530.0.3. Hand-edited 2026-12-29 so it builds with
nodebpy 530.0.3 (Find First Match list nodes; Resolution subtype="" removed).
Put it in a Script Runner Node Groups folder and its groups are created
in every file that doesn't have them.
"""

import bpy
import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class CountryCodeList(CustomGeometryGroup):
    _name = "Country Code List"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        d3_key = tree.outputs.string("d3_key")
        geo_continent = tree.outputs.string("geo_continent")
        geo_iso2 = tree.outputs.string("geo_iso2")
        geo_iso3 = tree.outputs.string("geo_iso3")
        geo_kind = tree.outputs.string("geo_kind")
        geo_lat = tree.outputs.string("geo_lat")
        geo_lon = tree.outputs.string("geo_lon")
        geo_lonlat_flat = tree.outputs.string("geo_lonlat_flat")
        geo_m49 = tree.outputs.string("geo_m49")
        geo_name = tree.outputs.string("geo_name")
        partner_countries = tree.outputs.string("partner_countries")
        partner_country_code = tree.outputs.string("partner_country_code")

        string = g.String("Afghanistan\nAkrotiri\nAlbania\nAlgeria\nAmerican Samoa\nAndorra\nAngola\nAnguilla\nAntarctica\nAntigua and Barb.\nArgentina\nArmenia\nAruba\nAshmore and Cartier Is.\nAustralia\nAustria\nAzerbaijan\nBahamas\nBahrain\nBaikonur\nBajo Nuevo Bank\nBangladesh\nBarbados\nBelarus\nBelgium\nBelize\nBenin\nBermuda\nBhutan\nBir Tawil\nBolivia\nBosnia and Herz.\nBotswana\nBr. Indian Ocean Ter.\nBrazil\nBrazilian I.\nBritish Virgin Is.\nBrunei\nBulgaria\nBurkina Faso\nBurundi\nCabo Verde\nCambodia\nCameroon\nCanada\nCayman Is.\nCentral African Rep.\nChad\nChile\nChina\nClipperton I.\nColombia\nComoros\nCongo\nCook Is.\nCoral Sea Is.\nCosta Rica\nCroatia\nCuba\nCuraçao\nCyprus\nCyprus U.N. Buffer Zone\nCzechia\nCôte d'Ivoire\nDem. Rep. Congo\nDenmark\nDhekelia\nDjibouti\nDominica\nDominican Rep.\nEcuador\nEgypt\nEl Salvador\nEq. Guinea\nEritrea\nEstonia\neSwatini\nEthiopia\nFaeroe Is.\nFalkland Is.\nFiji\nFinland\nFr. Polynesia\nFr. S. Antarctic Lands\nFrance\nGabon\nGambia\nGeorgia\nGermany\nGhana\nGibraltar\nGreece\nGreenland\nGrenada\nGuam\nGuatemala\nGuernsey\nGuinea\nGuinea-Bissau\nGuyana\nHaiti\nHeard I. and McDonald Is.\nHonduras\nHong Kong\nHungary\nIceland\nIndia\nIndian Ocean Ter.\nIndonesia\nIran\nIraq\nIreland\nIsle of Man\nIsrael\nItaly\nJamaica\nJapan\nJersey\nJordan\nKazakhstan\nKenya\nKiribati\nKosovo\nKuwait\nKyrgyzstan\nLaos\nLatvia\nLebanon\nLesotho\nLiberia\nLibya\nLiechtenstein\nLithuania\nLuxembourg\nMacao\nMadagascar\nMalawi\nMalaysia\nMaldives\nMali\nMalta\nMarshall Is.\nMauritania\nMauritius\nMexico\nMicronesia\nMoldova\nMonaco\nMongolia\nMontenegro\nMontserrat\nMorocco\nMozambique\nMyanmar\nN. Cyprus\nN. Mariana Is.\nNamibia\nNauru\nNepal\nNetherlands\nNew Caledonia\nNew Zealand\nNicaragua\nNiger\nNigeria\nNiue\nNorfolk Island\nNorth Korea\nNorth Macedonia\nNorway\nOman\nPakistan\nPalau\nPalestine\nPanama\nPapua New Guinea\nParaguay\nPeru\nPhilippines\nPitcairn Is.\nPoland\nPortugal\nPuerto Rico\nQatar\nRomania\nRussia\nRwanda\nS. Geo. and the Is.\nS. Sudan\nSaint Helena\nSaint Lucia\nSamoa\nSan Marino\nSaudi Arabia\nScarborough Reef\nSenegal\nSerbia\nSerranilla Bank\nSeychelles\nSiachen Glacier\nSierra Leone\nSingapore\nSint Maarten\nSlovakia\nSlovenia\nSolomon Is.\nSomalia\nSomaliland\nSouth Africa\nSouth Korea\nSouthern Patagonian Ice Field\nSpain\nSpratly Is.\nSri Lanka\nSt-Barthélemy\nSt-Martin\nSt. Kitts and Nevis\nSt. Pierre and Miquelon\nSt. Vin. and Gren.\nSudan\nSuriname\nSweden\nSwitzerland\nSyria\nSão Tomé and Principe\nTaiwan\nTajikistan\nTanzania\nThailand\nTimor-Leste\nTogo\nTonga\nTrinidad and Tobago\nTunisia\nTurkey\nTurkmenistan\nTurks and Caicos Is.\nTuvalu\nU.S. Minor Outlying Is.\nU.S. Virgin Is.\nUganda\nUkraine\nUnited Arab Emirates\nUnited Kingdom\nUnited States of America\nUruguay\nUSNB Guantanamo Bay\nUzbekistan\nVanuatu\nVatican\nVenezuela\nVietnam\nW. Sahara\nWallis and Futuna Is.\nYemen\nZambia\nZimbabwe\nÅland").props(label="Prop: d3_key")
        string_1 = g.String("Asia\nAsia\nEurope\nAfrica\nOceania\nEurope\nAfrica\nNorth America\nAntarctica\nNorth America\nSouth America\nAsia\nNorth America\nOceania\nOceania\nEurope\nAsia\nNorth America\nAsia\nAsia\nNorth America\nAsia\nNorth America\nEurope\nEurope\nNorth America\nAfrica\nNorth America\nAsia\nAfrica\nSouth America\nEurope\nAfrica\nSeven seas (open ocean)\nSouth America\nSouth America\nNorth America\nAsia\nEurope\nAfrica\nAfrica\nAfrica\nAsia\nAfrica\nNorth America\nNorth America\nAfrica\nAfrica\nSouth America\nAsia\nSeven seas (open ocean)\nSouth America\nAfrica\nAfrica\nOceania\nOceania\nNorth America\nEurope\nNorth America\nNorth America\nAsia\nAsia\nEurope\nAfrica\nAfrica\nEurope\nAsia\nAfrica\nNorth America\nNorth America\nSouth America\nAfrica\nNorth America\nAfrica\nAfrica\nEurope\nAfrica\nAfrica\nEurope\nSouth America\nOceania\nEurope\nOceania\nSeven seas (open ocean)\nEurope\nAfrica\nAfrica\nAsia\nEurope\nAfrica\nEurope\nEurope\nNorth America\nNorth America\nOceania\nNorth America\nEurope\nAfrica\nAfrica\nSouth America\nNorth America\nSeven seas (open ocean)\nNorth America\nAsia\nEurope\nEurope\nAsia\nAsia\nAsia\nAsia\nAsia\nEurope\nEurope\nAsia\nEurope\nNorth America\nAsia\nEurope\nAsia\nAsia\nAfrica\nOceania\nEurope\nAsia\nAsia\nAsia\nEurope\nAsia\nAfrica\nAfrica\nAfrica\nEurope\nEurope\nEurope\nAsia\nAfrica\nAfrica\nAsia\nSeven seas (open ocean)\nAfrica\nEurope\nOceania\nAfrica\nSeven seas (open ocean)\nNorth America\nOceania\nEurope\nEurope\nAsia\nEurope\nNorth America\nAfrica\nAfrica\nAsia\nAsia\nOceania\nAfrica\nOceania\nAsia\nEurope\nOceania\nOceania\nNorth America\nAfrica\nAfrica\nOceania\nOceania\nAsia\nEurope\nEurope\nAsia\nAsia\nOceania\nAsia\nNorth America\nOceania\nSouth America\nSouth America\nAsia\nOceania\nEurope\nEurope\nNorth America\nAsia\nEurope\nEurope\nAfrica\nSeven seas (open ocean)\nAfrica\nSeven seas (open ocean)\nNorth America\nOceania\nEurope\nAsia\nAsia\nAfrica\nEurope\nNorth America\nSeven seas (open ocean)\nAsia\nAfrica\nAsia\nNorth America\nEurope\nEurope\nOceania\nAfrica\nAfrica\nAfrica\nAsia\nSouth America\nEurope\nAsia\nAsia\nNorth America\nNorth America\nNorth America\nNorth America\nNorth America\nAfrica\nSouth America\nEurope\nEurope\nAsia\nAfrica\nAsia\nAsia\nAfrica\nAsia\nAsia\nAfrica\nOceania\nNorth America\nAfrica\nAsia\nAsia\nNorth America\nOceania\nNorth America\nNorth America\nAfrica\nEurope\nAsia\nEurope\nNorth America\nSouth America\nNorth America\nAsia\nOceania\nEurope\nSouth America\nAsia\nAfrica\nOceania\nAsia\nAfrica\nAfrica\nEurope").props(label="Prop: geo_contin")
        string_2 = g.String("AF\n-99\nAL\nDZ\nAS\nAD\nAO\nAI\nAQ\nAG\nAR\nAM\nAW\n-99\nAU\nAT\nAZ\nBS\nBH\n-99\n-99\nBD\nBB\nBY\nBE\nBZ\nBJ\nBM\nBT\n-99\nBO\nBA\nBW\nIO\nBR\n-99\nVG\nBN\nBG\nBF\nBI\nCV\nKH\nCM\nCA\nKY\nCF\nTD\nCL\nCN\n-99\nCO\nKM\nCG\nCK\n-99\nCR\nHR\nCU\nCW\nCY\n-99\nCZ\nCI\nCD\nDK\n-99\nDJ\nDM\nDO\nEC\nEG\nSV\nGQ\nER\nEE\nSZ\nET\nFO\nFK\nFJ\nFI\nPF\nTF\n-99\nGA\nGM\nGE\nDE\nGH\nGI\nGR\nGL\nGD\nGU\nGT\nGG\nGN\nGW\nGY\nHT\nHM\nHN\nHK\nHU\nIS\nIN\n-99\nID\nIR\nIQ\nIE\nIM\nIL\nIT\nJM\nJP\nJE\nJO\nKZ\nKE\nKI\n-99\nKW\nKG\nLA\nLV\nLB\nLS\nLR\nLY\nLI\nLT\nLU\nMO\nMG\nMW\nMY\nMV\nML\nMT\nMH\nMR\nMU\nMX\nFM\nMD\nMC\nMN\nME\nMS\nMA\nMZ\nMM\n-99\nMP\nNA\nNR\nNP\nNL\nNC\nNZ\nNI\nNE\nNG\nNU\nNF\nKP\nMK\n-99\nOM\nPK\nPW\nPS\nPA\nPG\nPY\nPE\nPH\nPN\nPL\nPT\nPR\nQA\nRO\nRU\nRW\nGS\nSS\nSH\nLC\nWS\nSM\nSA\n-99\nSN\nRS\n-99\nSC\n-99\nSL\nSG\nSX\nSK\nSI\nSB\nSO\n-99\nZA\nKR\n-99\nES\n-99\nLK\nBL\nMF\nKN\nPM\nVC\nSD\nSR\nSE\nCH\nSY\nST\nCN-TW\nTJ\nTZ\nTH\nTL\nTG\nTO\nTT\nTN\nTR\nTM\nTC\nTV\nUM\nVI\nUG\nUA\nAE\nGB\nUS\nUY\n-99\nUZ\nVU\nVA\nVE\nVN\nEH\nWF\nYE\nZM\nZW\nAX").props(label="Prop: geo_iso2")
        string_3 = g.String("AFG\n-99\nALB\nDZA\nASM\nAND\nAGO\nAIA\nATA\nATG\nARG\nARM\nABW\n-99\nAUS\nAUT\nAZE\nBHS\nBHR\n-99\n-99\nBGD\nBRB\nBLR\nBEL\nBLZ\nBEN\nBMU\nBTN\n-99\nBOL\nBIH\nBWA\nIOT\nBRA\n-99\nVGB\nBRN\nBGR\nBFA\nBDI\nCPV\nKHM\nCMR\nCAN\nCYM\nCAF\nTCD\nCHL\nCHN\n-99\nCOL\nCOM\nCOG\nCOK\n-99\nCRI\nHRV\nCUB\nCUW\nCYP\n-99\nCZE\nCIV\nCOD\nDNK\n-99\nDJI\nDMA\nDOM\nECU\nEGY\nSLV\nGNQ\nERI\nEST\nSWZ\nETH\nFRO\nFLK\nFJI\nFIN\nPYF\nATF\n-99\nGAB\nGMB\nGEO\nDEU\nGHA\nGIB\nGRC\nGRL\nGRD\nGUM\nGTM\nGGY\nGIN\nGNB\nGUY\nHTI\nHMD\nHND\nHKG\nHUN\nISL\nIND\n-99\nIDN\nIRN\nIRQ\nIRL\nIMN\nISR\nITA\nJAM\nJPN\nJEY\nJOR\nKAZ\nKEN\nKIR\n-99\nKWT\nKGZ\nLAO\nLVA\nLBN\nLSO\nLBR\nLBY\nLIE\nLTU\nLUX\nMAC\nMDG\nMWI\nMYS\nMDV\nMLI\nMLT\nMHL\nMRT\nMUS\nMEX\nFSM\nMDA\nMCO\nMNG\nMNE\nMSR\nMAR\nMOZ\nMMR\n-99\nMNP\nNAM\nNRU\nNPL\nNLD\nNCL\nNZL\nNIC\nNER\nNGA\nNIU\nNFK\nPRK\nMKD\n-99\nOMN\nPAK\nPLW\nPSE\nPAN\nPNG\nPRY\nPER\nPHL\nPCN\nPOL\nPRT\nPRI\nQAT\nROU\nRUS\nRWA\nSGS\nSSD\nSHN\nLCA\nWSM\nSMR\nSAU\n-99\nSEN\nSRB\n-99\nSYC\n-99\nSLE\nSGP\nSXM\nSVK\nSVN\nSLB\nSOM\n-99\nZAF\nKOR\n-99\nESP\n-99\nLKA\nBLM\nMAF\nKNA\nSPM\nVCT\nSDN\nSUR\nSWE\nCHE\nSYR\nSTP\nTWN\nTJK\nTZA\nTHA\nTLS\nTGO\nTON\nTTO\nTUN\nTUR\nTKM\nTCA\nTUV\nUMI\nVIR\nUGA\nUKR\nARE\nGBR\nUSA\nURY\n-99\nUZB\nVUT\nVAT\nVEN\nVNM\nESH\nWLF\nYEM\nZMB\nZWE\nALA").props(label="Prop: geo_iso3")
        string_4 = g.String("country\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry").props(label="Prop: geo_kind")
        string_5 = g.String("33.93282653800006\n34.63690745400009\n41.14563914300005\n28.050989177000062\n-14.311130466499947\n42.536035258000055\n-11.931491794999943\n18.223903713000055\n-76.60564544049993\n17.079169012500074\n-37.090499776499954\n40.078872579000034\n12.52704498950007\n-12.432549737499897\n-24.922906182999924\n47.69458343500007\n40.137038476000065\n26.652820196500073\n26.00208161000006\n45.95724761950008\n15.795579331500079\n23.677716064500075\n13.193670966000042\n53.69943654400008\n50.49821075450008\n17.19755687050005\n9.306791977000088\n32.31919878402023\n27.523971394248804\n21.851796073191537\n-16.287841898999936\n43.91899993900003\n-22.345301614999933\n-6.192315362499926\n-14.238862402999942\n-30.187049909442614\n18.41846344600006\n4.537941182500113\n42.73222483350001\n12.222614237500053\n-3.3845868454999035\n17.062404689500084\n12.558769429500082\n7.37244517000007\n56.83692047750006\n19.329474188000063\n6.614791158000109\n15.444342651500065\n-35.71034107849994\n36.90367259350006\n10.297410386500047\n4.11346893650007\n-12.225844007999939\n-0.6542225134998816\n-21.221530857499943\n-21.029554945999934\n9.62101878450008\n44.74512420950004\n21.519761460500064\n12.212062893000052\n34.904893296500035\n35.05855885850002\n49.800449728000046\n7.519516296500086\n-4.0421294149998985\n56.27433909750005\n35.02615773550008\n11.819934594000067\n15.425340074000047\n18.77654775300008\n-1.7887190374999165\n26.824387925000053\n13.806225586500119\n1.6306013045000611\n15.181809800500048\n58.58848704650006\n-26.539567566499905\n9.129095052000068\n62.19918447500004\n-51.794244073499925\n-17.792006117999932\n64.94389476100005\n-9.782159112499926\n-49.188164971999925\n46.70584981650007\n-0.8151994769999362\n13.442775783500082\n42.286955366000065\n51.08512583450006\n7.951841329000096\n36.12683746950006\n39.070318914500064\n71.81100088100004\n12.123317775500084\n13.459621486500055\n15.77389150600004\n49.47284577050007\n9.932263082500093\n11.801784572500054\n4.8624950155000946\n18.982046611000072\n-53.082533461499935\n14.504658406500049\n22.411200262500074\n47.15798828150007\n64.96470774950004\n21.78674957900006\n-10.496351820499939\n0.10490550300005452\n32.421665548000064\n33.221448771500064\n53.41606273000005\n54.23865387600006\n31.44616440850004\n42.49248678850006\n18.119147039500064\n43.462123927500045\n49.21832916900004\n31.269849549000057\n48.010869039000056\n0.15482371000009465\n-5.620944919499948\n42.555530192500015\n29.314304746500056\n41.22466827400005\n18.205504862500035\n56.86802866650007\n33.86919993100011\n-29.615297139499944\n6.455679423500079\n26.342579244000035\n47.15735524550004\n55.172731628500046\n49.80703847300009\n22.136175848500073\n-18.769016208999943\n-13.275364277999927\n3.989447332500049\n4.199474744041979\n17.6056706750001\n35.895005601000065\n11.157212632000068\n21.011440334000042\n-20.253635349499916\n23.629266424000065\n6.885036525500055\n46.97301249250006\n43.74160654441735\n46.85869130500005\n42.701410074500046\n16.752305405500067\n28.679754950000046\n-18.637465921999897\n19.26183573400006\n35.34591299050004\n14.158433335500064\n-22.957492771499915\n-0.5212541644999362\n28.376628215000096\n52.105632019500035\n-21.233819268999923\n-43.595472914499936\n12.845729885000083\n17.60355194100009\n9.07621714300005\n-19.058038018999923\n-29.03948333099993\n40.34273866300006\n41.60514892600008\n79.85177236550004\n20.81732819250007\n30.380058899000048\n7.544277248000043\n31.941887053625308\n8.417209170500058\n-6.639903666499926\n-23.438619893499904\n-9.18341753599993\n7.698004461500062\n-24.368706963999927\n51.91991984050007\n39.56507707500006\n18.221161724500064\n25.363653876000086\n45.96169179300003\n59.46461281850006\n-1.9473218784999204\n-54.429782810499944\n7.857841899000107\n-37.10133228999993\n13.913153387500074\n-13.635389906999933\n43.934181740500065\n24.24413656650006\n15.153128220500065\n14.48857829100006\n44.20567494700006\n15.865647691000078\n-9.341607354999923\n35.418186025250066\n8.45963948850008\n1.3645490580000512\n18.039496161000073\n48.67465281200006\n46.15020741850006\n-9.588718357499914\n5.127952884000088\n9.740104268500083\n-28.474591572999913\n36.460451240000054\n-49.51904347699997\n39.899476626500025\n10.728583075000046\n7.878892320000091\n17.91044749550005\n18.076727606500043\n17.317409572500083\n46.78162262600006\n13.263169663500065\n15.450595499500054\n3.9260276290000604\n62.194525458000044\n46.811949971500056\n34.8081326325001\n0.2155215515000748\n23.616649110000083\n38.86113037150005\n-6.354117733999942\n13.03238067950008\n-8.881076755999942\n8.63447408050012\n-21.16607024499993\n10.439988511000053\n33.79141398150004\n38.96104675350006\n38.96607086800006\n21.803778387500046\n-7.479668877999927\n5.8803571635000935\n17.732977606000077\n1.3801679885000553\n48.7912606810001\n24.352618310000047\n54.314093328500064\n37.246364650500055\n-32.52663217849994\n19.934685624500048\n41.37142934200003\n-17.675144138499945\n41.90322763100001\n6.420629883000103\n15.962429103500057\n24.200255228500055\n-14.262627862499926\n15.802394924000083\n-13.125502624499951\n-19.00762420649992\n60.228644110500056").props(label="Prop: geo_lat")
        string_6 = g.String("65.17783584231378\n32.9360675893484\n20.006494492517476\n0.5875031639466028\n-170.7534477187046\n1.5617361337659112\n18.86364162779072\n-63.04297045025042\n66.27535230790848\n-61.78821511445005\n-63.96988168085082\n44.83659190504394\n-69.98493643434237\n123.58634696871113\n133.08112633550004\n14.763600225864185\n47.72575533429071\n-78.33549223099914\n50.54478707919914\n63.38387485750009\n-79.98793841165693\n89.85933761798253\n-59.56615985926206\n28.018728501007523\n4.842477667351959\n-88.72441197535376\n2.2810286684567584\n-64.7280248205746\n90.29573163660544\n33.70111827448386\n-64.2857951496387\n17.935681641172945\n24.47144057784943\n71.34757000899444\n-49.72801131635676\n-57.62197403144241\n-64.64193284691947\n114.46843639661012\n25.189682654828538\n-1.210976298277318\n29.917829757667086\n-25.180217083349614\n105.10262759628262\n13.610935592869085\n-110.43087557719753\n-81.18109224895916\n20.63311793054073\n18.539819901056717\n-71.49639560656101\n98.60391567500659\n-109.22074512726093\n-72.58618845025387\n44.418786382751804\n16.06791810785963\n-159.78679681618772\n154.39059492300004\n-83.63340003806532\n15.321580257748094\n-77.95216345490337\n-69.03453338997173\n32.97994680942456\n33.96327484954204\n15.512591981692708\n-5.692673938906793\n22.433579673677876\n9.260474062589893\n33.75968872848138\n42.496292089694684\n-61.345434712556894\n-70.12527861038691\n-78.28143049175695\n29.464138424000097\n-88.91182721845908\n10.473700997270438\n38.083834080325104\n25.493169966336133\n31.447852212760555\n38.96906518513181\n-6.788306838430438\n-58.61388627007456\n177.9857743717401\n27.41572814067535\n-139.0149287160565\n70.2245114686581\n2.187589111263552\n11.733800096774832\n-14.340472268841513\n43.63696267478848\n10.481226124629371\n-1.077205749669392\n-5.346275913136466\n21.95267610558723\n-40.33342360593008\n-61.677480845699094\n144.76055153291597\n-90.2868304692596\n-2.5684653396292636\n-9.675994339015546\n-14.35413482940563\n-58.956256135627406\n-72.28342338838975\n73.52286911750389\n-87.2304544066036\n114.05599750594664\n19.119192289394935\n-18.46764827264562\n80.2265066120594\n105.64973539977214\n113.32522975833626\n54.07557963013381\n42.49210705194626\n-7.958241972373972\n-4.509970617310316\n34.66271931433034\n12.692034589438354\n-77.17582601888913\n143.3376546590435\n-2.122384300684492\n36.29970486933047\n66.32589922993681\n37.44792128384599\n-155.8946222922936\n20.89630090797798\n47.41774213931983\n75.06974736111012\n104.68352242341693\n24.383287890141787\n35.90693488661094\n28.164362679073385\n-9.685195635859714\n17.23161442025011\n9.535102854074388\n24.146872869298555\n6.0651099967775846\n113.55943363587699\n46.728566758426965\n33.73626569800993\n102.11153133544167\n73.53386351755016\n-0.7540599773650434\n14.438141309500068\n166.86686264418358\n-11.48264830117821\n57.58300305380429\n-102.25814951864535\n158.2474631389338\n28.82301042277575\n7.402929288656744\n105.4084256652674\n19.289448884507905\n-62.188130927251976\n-9.90629658184228\n34.67106170272021\n95.90827772555866\n33.81511855621858\n145.21334253858376\n17.233769414966503\n166.9325181520186\n83.10310653068723\n5.5164067455820485\n165.24243222858826\n171.2343512602775\n-85.55804296674714\n9.883110821183887\n7.932629166883327\n-169.86431404738164\n167.95694583886905\n126.74440281836073\n21.73102113910222\n22.696975966612783\n56.9646495795195\n70.08668451867175\n134.58089156838236\n35.275629309695475\n-81.46730691536595\n144.36178692522117\n-58.47196395355526\n-75.7676500549991\n125.24432776280042\n-128.3168882759552\n19.156272106756546\n-8.291572554048631\n-66.40148949362649\n51.137942225788606\n24.24782496175107\n88.3874712890128\n29.98074693651025\n-36.492154228721546\n29.117792957310872\n-12.265178693001992\n-60.97770079175078\n-172.43057104187722\n12.43819486581894\n44.662977330923255\n117.75383076700004\n-14.657244664139437\n20.997240659009243\n-78.63778809417349\n46.34959858311478\n77.2712763806428\n-11.890191469164126\n103.83054143996654\n-63.06954008400763\n19.64503936036953\n14.615937513284802\n160.14815207501093\n46.75712810601149\n46.08280623187001\n26.12089165407147\n128.01105070332005\n-73.31497829538348\n-3.476525438180909\n115.82321086232072\n80.6673312903979\n-62.829163060551835\n-63.05869987109074\n-62.74947264704154\n-56.19375478337921\n-61.1970480760872\n29.77731872509782\n-56.11870050032598\n14.905117514485955\n8.427000513045153\n38.56182381124654\n6.601187028326013\n120.82791786090533\n70.9280424859689\n34.20886378960233\n101.69302334735606\n125.76397844261078\n1.0151236955528673\n-175.28329156719738\n-61.25956020265515\n8.862725378794753\n35.478535707628204\n59.015315961440116\n-71.75743699435418\n178.68437081228168\n-162.0710026892994\n-64.75742161300087\n32.68410357683846\n31.061414922712466\n55.13711463566297\n-1.9116522003551153\n-99.6984278025896\n-55.81865573863259\n-75.2036641865308\n63.38958017939959\n168.35423375448966\n12.453376649639557\n-65.41033057136809\n107.85285441102994\n-12.592972810803229\n-178.1522138730152\n47.485854502637956\n25.415240122954742\n29.328271790517974\n19.93175268602444").props(label="Prop: geo_lon")
        string_7 = g.String("0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0\n0.0").props(label="Prop: geo_lonlat")
        string_8 = g.String("004\n\n008\n012\n016\n020\n024\n660\n010\n028\n032\n051\n533\n\n036\n040\n031\n044\n048\n\n\n050\n052\n112\n056\n084\n204\n060\n064\n\n068\n070\n072\n086\n076\n\n092\n096\n100\n854\n108\n132\n116\n120\n124\n136\n140\n148\n152\n156\n\n170\n174\n178\n184\n\n188\n191\n192\n531\n196\n\n203\n384\n180\n208\n\n262\n212\n214\n218\n818\n222\n226\n232\n233\n748\n231\n234\n238\n242\n246\n258\n260\n\n266\n270\n268\n276\n288\n292\n300\n304\n308\n316\n320\n831\n324\n624\n328\n332\n334\n340\n344\n348\n352\n356\n\n360\n364\n368\n372\n833\n376\n380\n388\n392\n832\n400\n398\n404\n296\n\n414\n417\n418\n428\n422\n426\n430\n434\n438\n440\n442\n446\n450\n454\n458\n462\n466\n470\n584\n478\n480\n484\n583\n498\n492\n496\n499\n500\n504\n508\n104\n\n580\n516\n520\n524\n528\n540\n554\n558\n562\n566\n570\n574\n408\n807\n\n512\n586\n585\n275\n591\n598\n600\n604\n608\n612\n616\n620\n630\n634\n642\n643\n646\n239\n728\n654\n662\n882\n674\n682\n\n686\n688\n\n690\n\n694\n702\n534\n703\n705\n090\n706\n\n710\n410\n\n724\n\n144\n652\n663\n659\n666\n670\n729\n740\n752\n756\n760\n678\n158\n762\n834\n764\n626\n768\n776\n780\n788\n792\n795\n796\n798\n581\n850\n800\n804\n784\n826\n840\n858\n\n860\n548\n336\n862\n704\n732\n876\n887\n894\n716\n248").props(label="Prop: geo_m49")
        string_9 = g.String("Afghanistan\nAkrotiri\nAlbania\nAlgeria\nAmerican Samoa\nAndorra\nAngola\nAnguilla\nAntarctica\nAntigua and Barb.\nArgentina\nArmenia\nAruba\nAshmore and Cartier Is.\nAustralia\nAustria\nAzerbaijan\nBahamas\nBahrain\nBaikonur\nBajo Nuevo Bank\nBangladesh\nBarbados\nBelarus\nBelgium\nBelize\nBenin\nBermuda\nBhutan\nBir Tawil\nBolivia\nBosnia and Herz.\nBotswana\nBr. Indian Ocean Ter.\nBrazil\nBrazilian I.\nBritish Virgin Is.\nBrunei\nBulgaria\nBurkina Faso\nBurundi\nCabo Verde\nCambodia\nCameroon\nCanada\nCayman Is.\nCentral African Rep.\nChad\nChile\nChina\nClipperton I.\nColombia\nComoros\nCongo\nCook Is.\nCoral Sea Is.\nCosta Rica\nCroatia\nCuba\nCuraçao\nCyprus\nCyprus U.N. Buffer Zone\nCzechia\nCôte d'Ivoire\nDem. Rep. Congo\nDenmark\nDhekelia\nDjibouti\nDominica\nDominican Rep.\nEcuador\nEgypt\nEl Salvador\nEq. Guinea\nEritrea\nEstonia\neSwatini\nEthiopia\nFaeroe Is.\nFalkland Is.\nFiji\nFinland\nFr. Polynesia\nFr. S. Antarctic Lands\nFrance\nGabon\nGambia\nGeorgia\nGermany\nGhana\nGibraltar\nGreece\nGreenland\nGrenada\nGuam\nGuatemala\nGuernsey\nGuinea\nGuinea-Bissau\nGuyana\nHaiti\nHeard I. and McDonald Is.\nHonduras\nHong Kong\nHungary\nIceland\nIndia\nIndian Ocean Ter.\nIndonesia\nIran\nIraq\nIreland\nIsle of Man\nIsrael\nItaly\nJamaica\nJapan\nJersey\nJordan\nKazakhstan\nKenya\nKiribati\nKosovo\nKuwait\nKyrgyzstan\nLaos\nLatvia\nLebanon\nLesotho\nLiberia\nLibya\nLiechtenstein\nLithuania\nLuxembourg\nMacao\nMadagascar\nMalawi\nMalaysia\nMaldives\nMali\nMalta\nMarshall Is.\nMauritania\nMauritius\nMexico\nMicronesia\nMoldova\nMonaco\nMongolia\nMontenegro\nMontserrat\nMorocco\nMozambique\nMyanmar\nN. Cyprus\nN. Mariana Is.\nNamibia\nNauru\nNepal\nNetherlands\nNew Caledonia\nNew Zealand\nNicaragua\nNiger\nNigeria\nNiue\nNorfolk Island\nNorth Korea\nNorth Macedonia\nNorway\nOman\nPakistan\nPalau\nPalestine\nPanama\nPapua New Guinea\nParaguay\nPeru\nPhilippines\nPitcairn Is.\nPoland\nPortugal\nPuerto Rico\nQatar\nRomania\nRussia\nRwanda\nS. Geo. and the Is.\nS. Sudan\nSaint Helena\nSaint Lucia\nSamoa\nSan Marino\nSaudi Arabia\nScarborough Reef\nSenegal\nSerbia\nSerranilla Bank\nSeychelles\nSiachen Glacier\nSierra Leone\nSingapore\nSint Maarten\nSlovakia\nSlovenia\nSolomon Is.\nSomalia\nSomaliland\nSouth Africa\nSouth Korea\nSouthern Patagonian Ice Field\nSpain\nSpratly Is.\nSri Lanka\nSt-Barthélemy\nSt-Martin\nSt. Kitts and Nevis\nSt. Pierre and Miquelon\nSt. Vin. and Gren.\nSudan\nSuriname\nSweden\nSwitzerland\nSyria\nSão Tomé and Principe\nTaiwan\nTajikistan\nTanzania\nThailand\nTimor-Leste\nTogo\nTonga\nTrinidad and Tobago\nTunisia\nTurkey\nTurkmenistan\nTurks and Caicos Is.\nTuvalu\nU.S. Minor Outlying Is.\nU.S. Virgin Is.\nUganda\nUkraine\nUnited Arab Emirates\nUnited Kingdom\nUnited States of America\nUruguay\nUSNB Guantanamo Bay\nUzbekistan\nVanuatu\nVatican\nVenezuela\nVietnam\nW. Sahara\nWallis and Futuna Is.\nYemen\nZambia\nZimbabwe\nÅland").props(label="Prop: geo_name")
        string_10 = g.String("Afghanistan\n\nAlbania\nAlgeria\n\n\nAngola\n\n\nAntigua and Barbuda\nArgentina\nArmenia\n\n\nAustralia\nAustria\nAzerbaijan\nBahamas\nBahrain\n\n\nBangladesh\nBarbados\nBelarus\nBelgium\nBelize\nBenin\n\nBhutan\n\nBolivia (Plurinational State of)\nBosnia and Herzegovina\nBotswana\n\nBrazil\n\n\nBrunei Darussalam\nBulgaria\nBurkina Faso\nBurundi\nCabo Verde\nCambodia\nCameroon\nCanada\n\nCentral African Republic\nChad\nChile\nChina; mainland\n\nColombia\nComoros\nCongo\nCook Islands\n\nCosta Rica\nCroatia\nCuba\n\nCyprus\n\nCzechia\nCôte d'Ivoire\nDemocratic Republic of the Congo\nDenmark\n\nDjibouti\nDominica\nDominican Republic\nEcuador\nEgypt\nEl Salvador\nEquatorial Guinea\nEritrea\nEstonia\nEswatini\nEthiopia\nFaroe Islands\n\nFiji\nFinland\nFrench Polynesia\n\n\nGabon\nGambia\nGeorgia\nGermany\nGhana\n\nGreece\n\nGrenada\n\nGuatemala\n\nGuinea\nGuinea-Bissau\nGuyana\nHaiti\nHeard Island and McDonald Islands\nHonduras\nChina; Hong Kong SAR\nHungary\nIceland\nIndia\n\nIndonesia\nIran (Islamic Republic of)\nIraq\nIreland\n\nIsrael\nItaly\nJamaica\nJapan\n\nJordan\nKazakhstan\nKenya\nKiribati\n\nKuwait\nKyrgyzstan\nLao People's Democratic Republic\nLatvia\nLebanon\nLesotho\nLiberia\nLibya\n\nLithuania\nLuxembourg\nChina; Macao SAR\nMadagascar\nMalawi\nMalaysia\nMaldives\nMali\nMalta\nMarshall Islands\nMauritania\nMauritius\nMexico\nMicronesia (Federated States of)\nRepublic of Moldova\nMonaco\nMongolia\nMontenegro\n\nMorocco\nMozambique\nMyanmar\n\n\nNamibia\nNauru\nNepal\nNetherlands (Kingdom of the)\nNew Caledonia\nNew Zealand\nNicaragua\nNiger\nNigeria\nNiue\n\nDemocratic People's Republic of Korea\nNorth Macedonia\n\nOman\nPakistan\nPalau\nPalestine\nPanama\nPapua New Guinea\nParaguay\nPeru\nPhilippines\n\nPoland\nPortugal\nPuerto Rico\nQatar\nRomania\nRussian Federation\nRwanda\nSouth Georgia and the South Sandwich Islands\nSouth Sudan\n\nSaint Lucia\nSamoa\n\nSaudi Arabia\n\nSenegal\nSerbia\n\nSeychelles\n\nSierra Leone\nSingapore\n\nSlovakia\nSlovenia\nSolomon Islands\nSomalia\n\nSouth Africa\nRepublic of Korea\n\nSpain\n\nSri Lanka\n\n\nSaint Kitts and Nevis\n\nSaint Vincent and the Grenadines\nSudan\nSuriname\nSweden\nSwitzerland\nSyrian Arab Republic\nSao Tome and Principe\nChina; Taiwan Province of\nTajikistan\nUnited Republic of Tanzania\nThailand\nTimor-Leste\nTogo\nTonga\nTrinidad and Tobago\nTunisia\nTürkiye\nTurkmenistan\n\nTuvalu\nUnited States Minor Outlying Islands\n\nUganda\nUkraine\nUnited Arab Emirates\nUnited Kingdom of Great Britain and Northern Ireland\nUnited States of America\nUruguay\n\nUzbekistan\nVanuatu\n\nVenezuela (Bolivarian Republic of)\nViet Nam\n\n\nYemen\nZambia\nZimbabwe\n").props(label="Prop: partner_co")
        string_11 = g.String("2\n\n3\n4\n\n\n7\n\n\n8\n9\n1\n\n\n10\n11\n52\n12\n13\n\n\n16\n14\n57\n255\n23\n53\n\n18\n\n19\n80\n20\n\n21\n\n\n26\n27\n233\n29\n35\n115\n32\n33\n\n37\n39\n40\n41\n\n44\n45\n46\n47\n\n48\n98\n49\n\n50\n\n167\n107\n250\n54\n\n72\n55\n56\n58\n59\n60\n61\n178\n63\n209\n238\n64\n\n66\n67\n70\n\n\n74\n75\n73\n79\n81\n\n84\n\n86\n\n89\n\n90\n175\n91\n93\n92\n95\n96\n97\n99\n100\n\n101\n102\n103\n104\n\n105\n106\n109\n110\n\n112\n108\n114\n83\n\n118\n113\n120\n119\n121\n122\n123\n124\n\n126\n256\n128\n129\n130\n131\n132\n133\n134\n127\n136\n137\n138\n145\n146\n140\n141\n273\n\n143\n144\n28\n\n\n147\n148\n149\n150\n153\n156\n157\n158\n159\n160\n\n116\n154\n\n221\n165\n180\n299\n166\n168\n169\n170\n171\n\n173\n174\n177\n179\n183\n185\n184\n271\n277\n\n189\n244\n\n194\n\n195\n272\n\n196\n\n197\n200\n\n199\n198\n25\n201\n\n202\n117\n\n203\n\n38\n\n\n188\n\n191\n276\n207\n210\n211\n212\n193\n214\n208\n215\n216\n176\n217\n219\n220\n222\n223\n213\n\n227\n232\n\n226\n230\n225\n229\n231\n234\n\n235\n155\n\n236\n237\n\n\n249\n251\n181\n").props(label="Prop: partner_co")
        string.o.string.split(g.SpecialCharacters().o.line_break) >> d3_key
        string_1.o.string.split(g.SpecialCharacters().o.line_break) >> geo_continent
        string_2.o.string.split(g.SpecialCharacters().o.line_break) >> geo_iso2
        string_3.o.string.split(g.SpecialCharacters().o.line_break) >> geo_iso3
        string_4.o.string.split(g.SpecialCharacters().o.line_break) >> geo_kind
        string_5.o.string.split(g.SpecialCharacters().o.line_break) >> geo_lat
        string_6.o.string.split(g.SpecialCharacters().o.line_break) >> geo_lon
        string_7.o.string.split(g.SpecialCharacters().o.line_break) >> geo_lonlat_flat
        string_8.o.string.split(g.SpecialCharacters().o.line_break) >> geo_m49
        string_9.o.string.split(g.SpecialCharacters().o.line_break) >> geo_name
        string_10.o.string.split(g.SpecialCharacters().o.line_break) >> partner_countries
        string_11.o.string.split(g.SpecialCharacters().o.line_break) >> partner_country_code


class CountryList(CustomGeometryGroup):
    _name = "Country List"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geo_continent = tree.outputs.string("geo_continent")
        geo_iso2 = tree.outputs.string("geo_iso2")
        geo_iso3 = tree.outputs.string("geo_iso3")
        geo_kind = tree.outputs.string("geo_kind")
        geo_m49 = tree.outputs.string("geo_m49")
        geo_name = tree.outputs.string("geo_name")

        string = g.String("Asia\nAsia\nEurope\nAfrica\nOceania\nEurope\nAfrica\nNorth America\nAntarctica\nNorth America\nSouth America\nAsia\nNorth America\nOceania\nOceania\nEurope\nAsia\nNorth America\nAsia\nAsia\nNorth America\nAsia\nNorth America\nEurope\nEurope\nNorth America\nAfrica\nNorth America\nAsia\nAfrica\nSouth America\nEurope\nAfrica\nSeven seas (open ocean)\nSouth America\nSouth America\nNorth America\nAsia\nEurope\nAfrica\nAfrica\nAfrica\nAsia\nAfrica\nNorth America\nNorth America\nAfrica\nAfrica\nSouth America\nAsia\nSeven seas (open ocean)\nSouth America\nAfrica\nAfrica\nOceania\nOceania\nNorth America\nEurope\nNorth America\nNorth America\nAsia\nAsia\nEurope\nAfrica\nAfrica\nEurope\nAsia\nAfrica\nNorth America\nNorth America\nSouth America\nAfrica\nNorth America\nAfrica\nAfrica\nEurope\nAfrica\nAfrica\nEurope\nSouth America\nOceania\nEurope\nOceania\nSeven seas (open ocean)\nEurope\nAfrica\nAfrica\nAsia\nEurope\nAfrica\nEurope\nEurope\nNorth America\nNorth America\nOceania\nNorth America\nEurope\nAfrica\nAfrica\nSouth America\nNorth America\nSeven seas (open ocean)\nNorth America\nAsia\nEurope\nEurope\nAsia\nAsia\nAsia\nAsia\nAsia\nEurope\nEurope\nAsia\nEurope\nNorth America\nAsia\nEurope\nAsia\nAsia\nAfrica\nOceania\nEurope\nAsia\nAsia\nAsia\nEurope\nAsia\nAfrica\nAfrica\nAfrica\nEurope\nEurope\nEurope\nAsia\nAfrica\nAfrica\nAsia\nSeven seas (open ocean)\nAfrica\nEurope\nOceania\nAfrica\nSeven seas (open ocean)\nNorth America\nOceania\nEurope\nEurope\nAsia\nEurope\nNorth America\nAfrica\nAfrica\nAsia\nAsia\nOceania\nAfrica\nOceania\nAsia\nEurope\nOceania\nOceania\nNorth America\nAfrica\nAfrica\nOceania\nOceania\nAsia\nEurope\nEurope\nAsia\nAsia\nOceania\nAsia\nNorth America\nOceania\nSouth America\nSouth America\nAsia\nOceania\nEurope\nEurope\nNorth America\nAsia\nEurope\nEurope\nAfrica\nSeven seas (open ocean)\nAfrica\nSeven seas (open ocean)\nNorth America\nOceania\nEurope\nAsia\nAsia\nAfrica\nEurope\nNorth America\nSeven seas (open ocean)\nAsia\nAfrica\nAsia\nNorth America\nEurope\nEurope\nOceania\nAfrica\nAfrica\nAfrica\nAsia\nSouth America\nEurope\nAsia\nAsia\nNorth America\nNorth America\nNorth America\nNorth America\nNorth America\nAfrica\nSouth America\nEurope\nEurope\nAsia\nAfrica\nAsia\nAsia\nAfrica\nAsia\nAsia\nAfrica\nOceania\nNorth America\nAfrica\nAsia\nAsia\nNorth America\nOceania\nNorth America\nNorth America\nAfrica\nEurope\nAsia\nEurope\nNorth America\nSouth America\nNorth America\nAsia\nOceania\nEurope\nSouth America\nAsia\nAfrica\nOceania\nAsia\nAfrica\nAfrica\nEurope").props(label="Prop: geo_contin")
        string_1 = g.String("AF\n-99\nAL\nDZ\nAS\nAD\nAO\nAI\nAQ\nAG\nAR\nAM\nAW\n-99\nAU\nAT\nAZ\nBS\nBH\n-99\n-99\nBD\nBB\nBY\nBE\nBZ\nBJ\nBM\nBT\n-99\nBO\nBA\nBW\nIO\nBR\n-99\nVG\nBN\nBG\nBF\nBI\nCV\nKH\nCM\nCA\nKY\nCF\nTD\nCL\nCN\n-99\nCO\nKM\nCG\nCK\n-99\nCR\nHR\nCU\nCW\nCY\n-99\nCZ\nCI\nCD\nDK\n-99\nDJ\nDM\nDO\nEC\nEG\nSV\nGQ\nER\nEE\nSZ\nET\nFO\nFK\nFJ\nFI\nPF\nTF\n-99\nGA\nGM\nGE\nDE\nGH\nGI\nGR\nGL\nGD\nGU\nGT\nGG\nGN\nGW\nGY\nHT\nHM\nHN\nHK\nHU\nIS\nIN\n-99\nID\nIR\nIQ\nIE\nIM\nIL\nIT\nJM\nJP\nJE\nJO\nKZ\nKE\nKI\n-99\nKW\nKG\nLA\nLV\nLB\nLS\nLR\nLY\nLI\nLT\nLU\nMO\nMG\nMW\nMY\nMV\nML\nMT\nMH\nMR\nMU\nMX\nFM\nMD\nMC\nMN\nME\nMS\nMA\nMZ\nMM\n-99\nMP\nNA\nNR\nNP\nNL\nNC\nNZ\nNI\nNE\nNG\nNU\nNF\nKP\nMK\n-99\nOM\nPK\nPW\nPS\nPA\nPG\nPY\nPE\nPH\nPN\nPL\nPT\nPR\nQA\nRO\nRU\nRW\nGS\nSS\nSH\nLC\nWS\nSM\nSA\n-99\nSN\nRS\n-99\nSC\n-99\nSL\nSG\nSX\nSK\nSI\nSB\nSO\n-99\nZA\nKR\n-99\nES\n-99\nLK\nBL\nMF\nKN\nPM\nVC\nSD\nSR\nSE\nCH\nSY\nST\nCN-TW\nTJ\nTZ\nTH\nTL\nTG\nTO\nTT\nTN\nTR\nTM\nTC\nTV\nUM\nVI\nUG\nUA\nAE\nGB\nUS\nUY\n-99\nUZ\nVU\nVA\nVE\nVN\nEH\nWF\nYE\nZM\nZW\nAX").props(label="Prop: geo_iso2")
        string_2 = g.String("AFG\n-99\nALB\nDZA\nASM\nAND\nAGO\nAIA\nATA\nATG\nARG\nARM\nABW\n-99\nAUS\nAUT\nAZE\nBHS\nBHR\n-99\n-99\nBGD\nBRB\nBLR\nBEL\nBLZ\nBEN\nBMU\nBTN\n-99\nBOL\nBIH\nBWA\nIOT\nBRA\n-99\nVGB\nBRN\nBGR\nBFA\nBDI\nCPV\nKHM\nCMR\nCAN\nCYM\nCAF\nTCD\nCHL\nCHN\n-99\nCOL\nCOM\nCOG\nCOK\n-99\nCRI\nHRV\nCUB\nCUW\nCYP\n-99\nCZE\nCIV\nCOD\nDNK\n-99\nDJI\nDMA\nDOM\nECU\nEGY\nSLV\nGNQ\nERI\nEST\nSWZ\nETH\nFRO\nFLK\nFJI\nFIN\nPYF\nATF\n-99\nGAB\nGMB\nGEO\nDEU\nGHA\nGIB\nGRC\nGRL\nGRD\nGUM\nGTM\nGGY\nGIN\nGNB\nGUY\nHTI\nHMD\nHND\nHKG\nHUN\nISL\nIND\n-99\nIDN\nIRN\nIRQ\nIRL\nIMN\nISR\nITA\nJAM\nJPN\nJEY\nJOR\nKAZ\nKEN\nKIR\n-99\nKWT\nKGZ\nLAO\nLVA\nLBN\nLSO\nLBR\nLBY\nLIE\nLTU\nLUX\nMAC\nMDG\nMWI\nMYS\nMDV\nMLI\nMLT\nMHL\nMRT\nMUS\nMEX\nFSM\nMDA\nMCO\nMNG\nMNE\nMSR\nMAR\nMOZ\nMMR\n-99\nMNP\nNAM\nNRU\nNPL\nNLD\nNCL\nNZL\nNIC\nNER\nNGA\nNIU\nNFK\nPRK\nMKD\n-99\nOMN\nPAK\nPLW\nPSE\nPAN\nPNG\nPRY\nPER\nPHL\nPCN\nPOL\nPRT\nPRI\nQAT\nROU\nRUS\nRWA\nSGS\nSSD\nSHN\nLCA\nWSM\nSMR\nSAU\n-99\nSEN\nSRB\n-99\nSYC\n-99\nSLE\nSGP\nSXM\nSVK\nSVN\nSLB\nSOM\n-99\nZAF\nKOR\n-99\nESP\n-99\nLKA\nBLM\nMAF\nKNA\nSPM\nVCT\nSDN\nSUR\nSWE\nCHE\nSYR\nSTP\nTWN\nTJK\nTZA\nTHA\nTLS\nTGO\nTON\nTTO\nTUN\nTUR\nTKM\nTCA\nTUV\nUMI\nVIR\nUGA\nUKR\nARE\nGBR\nUSA\nURY\n-99\nUZB\nVUT\nVAT\nVEN\nVNM\nESH\nWLF\nYEM\nZMB\nZWE\nALA").props(label="Prop: geo_iso3")
        string_3 = g.String("country\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry\ncountry").props(label="Prop: geo_kind")
        string_4 = g.String("004\n\n008\n012\n016\n020\n024\n660\n010\n028\n032\n051\n533\n\n036\n040\n031\n044\n048\n\n\n050\n052\n112\n056\n084\n204\n060\n064\n\n068\n070\n072\n086\n076\n\n092\n096\n100\n854\n108\n132\n116\n120\n124\n136\n140\n148\n152\n156\n\n170\n174\n178\n184\n\n188\n191\n192\n531\n196\n\n203\n384\n180\n208\n\n262\n212\n214\n218\n818\n222\n226\n232\n233\n748\n231\n234\n238\n242\n246\n258\n260\n\n266\n270\n268\n276\n288\n292\n300\n304\n308\n316\n320\n831\n324\n624\n328\n332\n334\n340\n344\n348\n352\n356\n\n360\n364\n368\n372\n833\n376\n380\n388\n392\n832\n400\n398\n404\n296\n\n414\n417\n418\n428\n422\n426\n430\n434\n438\n440\n442\n446\n450\n454\n458\n462\n466\n470\n584\n478\n480\n484\n583\n498\n492\n496\n499\n500\n504\n508\n104\n\n580\n516\n520\n524\n528\n540\n554\n558\n562\n566\n570\n574\n408\n807\n\n512\n586\n585\n275\n591\n598\n600\n604\n608\n612\n616\n620\n630\n634\n642\n643\n646\n239\n728\n654\n662\n882\n674\n682\n\n686\n688\n\n690\n\n694\n702\n534\n703\n705\n090\n706\n\n710\n410\n\n724\n\n144\n652\n663\n659\n666\n670\n729\n740\n752\n756\n760\n678\n158\n762\n834\n764\n626\n768\n776\n780\n788\n792\n795\n796\n798\n581\n850\n800\n804\n784\n826\n840\n858\n\n860\n548\n336\n862\n704\n732\n876\n887\n894\n716\n248").props(label="Prop: geo_m49")
        string_5 = g.String("Afghanistan\nAkrotiri\nAlbania\nAlgeria\nAmerican Samoa\nAndorra\nAngola\nAnguilla\nAntarctica\nAntigua and Barb.\nArgentina\nArmenia\nAruba\nAshmore and Cartier Is.\nAustralia\nAustria\nAzerbaijan\nBahamas\nBahrain\nBaikonur\nBajo Nuevo Bank\nBangladesh\nBarbados\nBelarus\nBelgium\nBelize\nBenin\nBermuda\nBhutan\nBir Tawil\nBolivia\nBosnia and Herz.\nBotswana\nBr. Indian Ocean Ter.\nBrazil\nBrazilian I.\nBritish Virgin Is.\nBrunei\nBulgaria\nBurkina Faso\nBurundi\nCabo Verde\nCambodia\nCameroon\nCanada\nCayman Is.\nCentral African Rep.\nChad\nChile\nChina\nClipperton I.\nColombia\nComoros\nCongo\nCook Is.\nCoral Sea Is.\nCosta Rica\nCroatia\nCuba\nCuraçao\nCyprus\nCyprus U.N. Buffer Zone\nCzechia\nCôte d'Ivoire\nDem. Rep. Congo\nDenmark\nDhekelia\nDjibouti\nDominica\nDominican Rep.\nEcuador\nEgypt\nEl Salvador\nEq. Guinea\nEritrea\nEstonia\neSwatini\nEthiopia\nFaeroe Is.\nFalkland Is.\nFiji\nFinland\nFr. Polynesia\nFr. S. Antarctic Lands\nFrance\nGabon\nGambia\nGeorgia\nGermany\nGhana\nGibraltar\nGreece\nGreenland\nGrenada\nGuam\nGuatemala\nGuernsey\nGuinea\nGuinea-Bissau\nGuyana\nHaiti\nHeard I. and McDonald Is.\nHonduras\nHong Kong\nHungary\nIceland\nIndia\nIndian Ocean Ter.\nIndonesia\nIran\nIraq\nIreland\nIsle of Man\nIsrael\nItaly\nJamaica\nJapan\nJersey\nJordan\nKazakhstan\nKenya\nKiribati\nKosovo\nKuwait\nKyrgyzstan\nLaos\nLatvia\nLebanon\nLesotho\nLiberia\nLibya\nLiechtenstein\nLithuania\nLuxembourg\nMacao\nMadagascar\nMalawi\nMalaysia\nMaldives\nMali\nMalta\nMarshall Is.\nMauritania\nMauritius\nMexico\nMicronesia\nMoldova\nMonaco\nMongolia\nMontenegro\nMontserrat\nMorocco\nMozambique\nMyanmar\nN. Cyprus\nN. Mariana Is.\nNamibia\nNauru\nNepal\nNetherlands\nNew Caledonia\nNew Zealand\nNicaragua\nNiger\nNigeria\nNiue\nNorfolk Island\nNorth Korea\nNorth Macedonia\nNorway\nOman\nPakistan\nPalau\nPalestine\nPanama\nPapua New Guinea\nParaguay\nPeru\nPhilippines\nPitcairn Is.\nPoland\nPortugal\nPuerto Rico\nQatar\nRomania\nRussia\nRwanda\nS. Geo. and the Is.\nS. Sudan\nSaint Helena\nSaint Lucia\nSamoa\nSan Marino\nSaudi Arabia\nScarborough Reef\nSenegal\nSerbia\nSerranilla Bank\nSeychelles\nSiachen Glacier\nSierra Leone\nSingapore\nSint Maarten\nSlovakia\nSlovenia\nSolomon Is.\nSomalia\nSomaliland\nSouth Africa\nSouth Korea\nSouthern Patagonian Ice Field\nSpain\nSpratly Is.\nSri Lanka\nSt-Barthélemy\nSt-Martin\nSt. Kitts and Nevis\nSt. Pierre and Miquelon\nSt. Vin. and Gren.\nSudan\nSuriname\nSweden\nSwitzerland\nSyria\nSão Tomé and Principe\nTaiwan\nTajikistan\nTanzania\nThailand\nTimor-Leste\nTogo\nTonga\nTrinidad and Tobago\nTunisia\nTurkey\nTurkmenistan\nTurks and Caicos Is.\nTuvalu\nU.S. Minor Outlying Is.\nU.S. Virgin Is.\nUganda\nUkraine\nUnited Arab Emirates\nUnited Kingdom\nUnited States of America\nUruguay\nUSNB Guantanamo Bay\nUzbekistan\nVanuatu\nVatican\nVenezuela\nVietnam\nW. Sahara\nWallis and Futuna Is.\nYemen\nZambia\nZimbabwe\nÅland").props(label="Prop: geo_name")
        string.o.string.split(g.SpecialCharacters().o.line_break) >> geo_continent
        string_1.o.string.split(g.SpecialCharacters().o.line_break) >> geo_iso2
        string_2.o.string.split(g.SpecialCharacters().o.line_break) >> geo_iso3
        string_3.o.string.split(g.SpecialCharacters().o.line_break) >> geo_kind
        string_4.o.string.split(g.SpecialCharacters().o.line_break) >> geo_m49
        string_5.o.string.split(g.SpecialCharacters().o.line_break) >> geo_name


class Range(CustomGeometryGroup):
    _name = "Range"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        count = tree.inputs.integer("Count", 10, description="The number of elements in the list", min_value=0)
        offset = tree.inputs.integer("Offset", 0)
        index = tree.outputs.integer("Index")

        closure_zone = g.ClosureZone()
        index_1 = closure_zone.inputs.integer("Index", structure_type="SINGLE")
        index_2 = closure_zone.outputs.integer("Index", structure_type="SINGLE")
        index_1.output + offset >> index_2.input
        closure_to_list = g.ClosureToList(count=count, closure=closure_zone.closure)
        index_3 = closure_to_list.items.integer("Index", structure_type="SINGLE")

        index_3.output >> index


class FindFirstMatch(CustomGeometryGroup):
    _name = "Find First Match"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        values = tree.inputs.string("Values", "", hide_value=True)
        to_find = tree.inputs.string("To Find", "", optional_label=True)
        index_values = tree.inputs.integer("Index Values", 0, description="Optional List of Values to Look Up From", hide_value=True)
        value = tree.outputs.integer("Value")

        closure_zone = g.ClosureZone()
        index_list = closure_zone.outputs.integer("Index List")
        closure_zone_1 = g.ClosureZone()
        index_list_1 = closure_zone_1.outputs.integer("Index List")
        index_values >> index_list_1.input
        Range(Count=g.ListLength.string(values)) >> index_list.input
        switch = g.Compare.integer.equal(g.ListLength.integer(index_values), 0).o.result.switch.closure(closure_zone_1.closure, closure_zone.closure)
        evaluate_closure = g.EvaluateClosure(switch)
        index_list_2 = evaluate_closure.outputs.integer("Index List")
        # The closure's "Index List" is a list, but nodebpy 530.0.3 types the
        # evaluated output as a plain IntegerSocket (no .filter/.list_length),
        # so the list nodes are spelled out explicitly here.
        filter_list = g.FilterList.integer(index_list_2.output, g.Compare.string.equal(g.GetListItem.string(values, g.Index()), to_find)).o.selection
        (g.ListLength.integer(filter_list) > 0).switch.integer(-1, g.GetListItem.integer(filter_list, 0)) >> value


class BiggestIsland(CustomGeometryGroup):
    _name = "Biggest Island"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry", description="Geometry to split into instances")
        geometry_1 = tree.outputs.geometry("Geometry")

        split_to_instances = g.SplitToInstances.point(geometry, group_id=g.MeshIsland().o.island_index)
        sample_index = g.SampleIndex.instance.integer(split_to_instances, g.DomainSize().o.point_count, split_to_instances.o.group_id)
        (
            g.SortElements.instance(split_to_instances, sort_weight=sample_index)
            >> g.RealizeInstances(selection=g.Compare.integer.equal(g.Index(), 0))
            >> geometry_1
        )


class AssignSphericalCoordinateAttributes(CustomGeometryGroup):
    _name = "Assign Spherical Coordinate Attributes"
    _tree_properties = {"node_tool_idname": "geometry.assign_spherical_coordinate_attributes", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        position = g.Position()
        vector_math = position.o.position.distance()
        store_named_attribute = (((geometry >> g.StoreNamedAttribute.point.float(name="coord_r", value=vector_math)).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="coord_phi", value=position.o.position.y.atan2(position.o.position.x))).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="coord_theta", value=(position.o.position.z / vector_math).acos())).props(width=140.0)
        attribute_statistic = g.AttributeStatistic.point.float(store_named_attribute, attribute=g.NamedAttribute.float("coord_phi").o.attribute)
        viewer = g.Viewer()
        viewer.items.geometry(store_named_attribute, "Geometry")
        viewer.items.float(attribute_statistic.o.min, "Value")

        store_named_attribute >> geometry_1


class ComputeXyzFromRthetaphi(CustomGeometryGroup):
    _name = "Compute xyz from rthetaphi"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        r = tree.inputs.float("r", 0.5, min_value=-10_000.0, max_value=10_000.0, structure_type="FIELD")
        theta = tree.inputs.float("theta", 0.5, min_value=-10_000.0, max_value=10_000.0, structure_type="FIELD")
        phi = tree.inputs.float("phi", 0.0, structure_type="FIELD")
        x = tree.outputs.float("x")
        y = tree.outputs.float("y")
        z = tree.outputs.float("z")

        math_1 = r * theta.sin()
        math_1 * phi.cos() >> x
        math_1 * phi.sin() >> y
        r * theta.cos() >> z


class MeanPositionOnSphere(CustomGeometryGroup):
    _name = "Mean Position on Sphere"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry")
        vector = tree.outputs.vector("Vector")

        assign_spherical_coordinate_attributes = AssignSphericalCoordinateAttributes(Geometry=geometry)
        combine_xyz = g.CombineXYZ(x=g.NamedAttribute.float("coord_r").o.attribute, y=g.NamedAttribute.float("coord_theta").o.attribute, z=g.NamedAttribute.float("coord_phi").o.attribute)
        attribute_statistic = g.AttributeStatistic.point.vector(assign_spherical_coordinate_attributes, attribute=combine_xyz)
        compute_xyz_from_rthetaphi = ComputeXyzFromRthetaphi(r=attribute_statistic.o.mean.x, theta=attribute_statistic.o.mean.y, phi=attribute_statistic.o.mean.z)
        combine_xyz_1 = g.CombineXYZ(x=compute_xyz_from_rthetaphi.o.x, y=compute_xyz_from_rthetaphi.o.y, z=compute_xyz_from_rthetaphi.o.z)
        sample_index = g.SampleIndex.point.vector(assign_spherical_coordinate_attributes, combine_xyz_1)

        sample_index >> vector


class FindCountryCentroids(CustomGeometryGroup):
    _name = "Find Country Centroids"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        value = tree.inputs.object("Value")
        object = tree.inputs.object("Object", optional_label=True)
        position_1 = tree.outputs.vector("Position 1")
        position_2 = tree.outputs.vector("Position 2")

        (
            MeanPositionOnSphere(Geometry=BiggestIsland(Geometry=g.ObjectInfo(value).o.geometry))
            >> position_1
        )
        (
            MeanPositionOnSphere(Geometry=BiggestIsland(Geometry=g.ObjectInfo(object).o.geometry))
            >> position_2
        )


class GreatCircle(CustomGeometryGroup):
    _name = "Great Circle"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        position_1 = tree.inputs.vector("Position 1", (0.0, 0.0, 0.0))
        position_2 = tree.inputs.vector("Position 2", (0.0, 0.0, 0.0))
        resolution = tree.inputs.integer("Resolution", 256, description="The number of points on the arc", min_value=2, max_value=256)
        safety_expansion_factor = tree.inputs.float("Safety Expansion Factor", 0.1, min_value=-10_000.0, max_value=10_000.0)
        curve = tree.outputs.geometry("Curve")

        vector_math = position_1.normalize()
        vector_math_1 = position_2.normalize()
        vector_math_2 = (position_1 + position_2).normalize() * (1.0 + safety_expansion_factor)
        arc = g.Arc.points(resolution, vector_math, vector_math_2, vector_math_1)
        curve_length = g.CurveLength(arc)
        arc_1 = g.Arc.points(resolution, vector_math, vector_math_2 * -1.0, vector_math_1)
        curve_length_1 = g.CurveLength(arc_1)
        switch = g.Switch.geometry(g.Math.greater_than(curve_length, curve_length_1), arc, arc_1)
        (
            g.StoreNamedAttribute.spline.float(switch, name="length_final", value=g.CurveLength(switch))
            >> g.StoreNamedAttribute.spline.float(name="length_1", value=curve_length)
            >> g.StoreNamedAttribute.spline.float(name="length_2", value=curve_length_1)
            >> g.SetPosition(position=g.Position().o.position * 10.0)
            >> curve
        )


class MakeCurves(CustomGeometryGroup):
    _name = "Make Curves"
    _tree_properties = {"is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        geometry = tree.inputs.geometry("Geometry")
        safety_expansion_factor = tree.inputs.float("Safety Expansion Factor", 0.1, min_value=-10_000.0, max_value=10_000.0)
        final_frame = tree.inputs.integer("Final Frame", 0)
        emission_duration = tree.inputs.integer("Emission Duration", 0)
        first_year = tree.inputs.float("First Year", 1983.0, min_value=-10_000.0, max_value=10_000.0)
        final_year = tree.inputs.float("Final Year", 2023.0, min_value=-10_000.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        collection_children = g.CollectionChildren(bpy.data.collections.get("Geo Countries"))
        for_each = g.ForEachGeometryElementZone.curve(geometry=geometry)
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        float_to_integer = g.FloatToInteger(float=g.MapRange.float(1186.0, 1.0, final_frame, first_year, final_year).o.result, rounding_mode="FLOOR")
        map_range = g.NamedAttribute.float("emission_time").o.attribute.map_range(first_year, final_year, 1.0, g.Math.subtract(final_frame, emission_duration))
        map_range_1 = g.MapRange.float(1186.0, map_range, map_range + emission_duration, clamp=False)
        boolean_math = g.Math.less_than(map_range_1.o.result, 0.0).o.value | g.Math.greater_than(map_range_1.o.result, 1.0)
        sample_index = g.SampleIndex.spline.integer(geometry, g.NamedAttribute.integer("reporter_code").o.attribute, for_each.index)
        sample_index_1 = g.SampleIndex.spline.integer(geometry, g.NamedAttribute.integer("partner_code").o.attribute, for_each.index)
        fill_curve = (
            g.StringToCurves(string=g.FormatString("{i}", items={"i": float_to_integer}), size=3.0, align_x="Center")
            >> g.RotateInstances(rotation=(math.pi / 2, 0.0, 0.0))
            >> g.TranslateInstances(translation=(0.0, 12.0, 0.0))
            >> g.FillCurve()
        )
        find_first_match = FindFirstMatch(Values=CountryCodeList().o.partner_country_code, **{"To Find": sample_index_1.o.value.to_string()})
        find_first_match_1 = FindFirstMatch(Values=CountryList().o.geo_m49, **{"To Find": sample_index.o.value.to_string(padding=3)})
        find_country_centroids = FindCountryCentroids(Value=collection_children.o.objects[find_first_match_1], Object=collection_children.o.objects[find_first_match])
        great_circle = GreatCircle(**{"Position 1": find_country_centroids.o.position_1, "Position 2": find_country_centroids.o.position_2}, Resolution=255, **{"Safety Expansion Factor": safety_expansion_factor})
        great_circle >> geometry_2.input
        bake = g.Bake()
        geometry_3 = bake.items.geometry(geometry_2.output, "Geometry")
        sample_curve = (
            geometry_3.output
            >> g.SampleCurve(factor=map_range_1.o.result, curve_index=g.NamedAttribute.integer("spline_index").o.attribute)
        )
        instance_on_points = (
            geometry
            >> g.StoreNamedAttribute.point.integer(name="spline_index", value=g.EvaluateOnDomain.spline.float(g.Index()))
            >> g.DeleteGeometry.point(selection=boolean_math)
            >> g.SetPosition(position=sample_curve.o.position)
            >> g.InstanceOnPoints(instance=g.UVSphere(radius=0.1))
        )
        join_geometry = g.JoinGeometry((fill_curve, instance_on_points))

        join_geometry >> geometry_1
