# Material kits for the three interior styles.
from lib import *


def common():
    M = {}
    M['ceil'] = plain('ceil', hexc('#F3F1EC'), 0.92, spec=0.3)
    M['black'] = plain('black', hexc('#161616'), 0.45)
    M['matblack'] = plain('matblack', hexc('#202020'), 0.7)
    M['steel'] = brushed('steel', hexc('#C9CBCC'), 0.3)
    M['chrome'] = plain('chrome', hexc('#E8EAEC'), 0.06, metal=1.0)
    M['ceramic'] = plain('ceramic', hexc('#FBFBF9'), 0.06, coat=0.6)
    M['mirror'] = plain('mirror', (0.92, 0.92, 0.92, 1), 0.015, metal=1.0)
    M['glass'] = winglass()
    M['cglass'] = realglass('cglass', (0.95, 0.98, 0.98, 1), 0.0)
    M['frost'] = realglass('frost', (0.97, 0.98, 0.98, 1), 0.35)
    M['screen'] = plain('screen', hexc('#0A0B0D'), 0.05, spec=0.9, coat=1.0)
    M['soil'] = plain('soil', hexc('#3A2A1E'), 1.0, bump=0.4, bscale=200)
    M['leaf'] = leafmat('leaf', hexc('#3E6B35'))
    M['leaf2'] = leafmat('leaf2', hexc('#4C6B3A'))
    M['stem'] = plain('stem', hexc('#5B4A32'), 0.7)
    M['appl'] = plain('appl', hexc('#F4F4F2'), 0.25, coat=0.3)
    M['led'] = emit('led', (1, 0.78, 0.52, 1), 25)
    M['ledcool'] = emit('ledcool', (1, 0.93, 0.85, 1), 18)
    M['glow'] = emit('glow', (1, 0.72, 0.42, 1), 3)
    M['bulb'] = emit('bulb', (1, 0.82, 0.6, 1), 40)
    M['blue'] = emit('blueled', (0.2, 0.5, 1, 1), 6)
    M['redled'] = emit('redled', (1, 0.1, 0.05, 1), 6)
    M['white'] = plain('white', hexc('#F1EFEA'), 0.4)
    M['linen'] = fabric('linen', hexc('#F6F3EE'), 0.95, 0.4, 1200, 0.2)
    M['towel'] = fabric('towel', hexc('#EDE6DA'), 1.0, 0.8, 500, 0.8)
    M['paper'] = shade('paper', (0.95, 0.92, 0.86, 1))
    M['book1'] = plain('book1', hexc('#7C4A3A'), 0.7)
    M['book2'] = plain('book2', hexc('#33475B'), 0.7)
    M['book3'] = plain('book3', hexc('#D8CDB8'), 0.7)
    M['fruit'] = plain('fruit', hexc('#D8862F'), 0.35, sss=0.2)
    M['fruit2'] = plain('fruit2', hexc('#B53B2A'), 0.3, sss=0.2)
    M['rubber'] = plain('rubber', hexc('#2A2A2A'), 0.8)
    M['plastic'] = plain('plastic', hexc('#E9E9E6'), 0.35)
    M['lobbywall'] = plain('lobbywall', hexc('#E7E2DA'), 0.9, bump=0.03, bscale=80)
    M['lobbyfloor'] = tiles('lobbyfloor', hexc('#D9D3C8'), hexc('#BDB5A7'), 2, 2, '#A8A196', 0.25, kind='stone', scale=4)
    return M


def minimal():
    M = common()
    M['name'] = 'minimal'
    M['wall'] = plain('wall', hexc('#EDE9E2'), 0.9, spec=0.3, bump=0.02, bscale=60)
    M['accent'] = plain('accent', hexc('#C9C1B4'), 0.92, bump=0.05, bscale=40)        # limewash greige
    M['floor'] = tiles('floor', hexc('#C8A27A'), hexc('#A47B54'), 6, 0.62, '#6E5640', 0.35,
                       kind='wood', offset=0.5, mortar=0.0012, bump=0.25, scale=1.0, var=0.1)
    M['kfloor'] = tiles('kfloor', hexc('#D8D3CB'), hexc('#C9C3B9'), 2, 2, '#B3ADA3', 0.3, kind='stone', scale=5)
    M['bathfloor'] = tiles('bathfloor', hexc('#C9C4BB'), hexc('#B7B1A6'), 1, 1, '#9E978C', 0.4, kind='stone', scale=6)
    M['bathwall'] = tiles('bathwall', hexc('#EEEBE5'), hexc('#E1DDD6'), 1, 2, '#CFC9BF', 0.12, kind='stone', scale=4)
    M['skirt'] = plain('skirt', hexc('#EDE9E2'), 0.5)
    M['oak'] = wood('oak', hexc('#D6B38A'), hexc('#B48A5E'), 0.48, 30, 0.05, 'X')
    M['oakv'] = wood('oakv', hexc('#D6B38A'), hexc('#B48A5E'), 0.48, 30, 0.05, 'Z')
    M['oakd'] = wood('oakd', hexc('#B8916A'), hexc('#94704C'), 0.5, 30, 0.05, 'Z')
    M['frame'] = plain('frame', hexc('#2B2B2B'), 0.45, 0.3)                            # black aluminium
    M['door'] = plain('door', hexc('#EFECE6'), 0.45)                                     # white laminate interior doors
    M['doorframe'] = M['oakv']
    M['maindoor'] = wood('maindoor', hexc('#CFA87C'), hexc('#A97E52'), 0.42, 30, 0.12, 'Z')
    M['handle'] = M['matblack']
    M['sofa'] = fabric('sofa', hexc('#D2C8B6'), 0.95, 0.5, 700, 0.35)
    M['cush1'] = fabric('cush1', hexc('#9EA88E'), 0.95, 0.5, 900, 0.3)
    M['cush2'] = fabric('cush2', hexc('#ECE5D8'), 0.95, 0.5, 900, 0.3)
    M['cush3'] = fabric('cush3', hexc('#B98E6A'), 0.95, 0.5, 900, 0.3)
    M['throw'] = fabric('throw', hexc('#A7AF98'), 1.0, 0.7, 300, 0.6)
    M['rug'] = fabric('rug', hexc('#C9B48F'), 1.0, 0.3, 160, 0.9, hexc('#B09A72'))      # jute
    M['rug2'] = fabric('rug2', hexc('#E4DCCD'), 1.0, 0.6, 250, 0.7)
    M['bedfab'] = fabric('bedfab', hexc('#D9CFBF'), 0.95, 0.5, 700, 0.3)
    M['drape'] = fabric('drape', hexc('#DCD3C3'), 0.95, 0.5, 900, 0.2)
    M['sheer'] = sheer('sheer', (0.97, 0.95, 0.92, 1), 0.45)
    M['metal'] = M['matblack']
    M['k_base'] = plain('k_base', hexc('#A9B0A0'), 0.55, coat=0.05)                      # matte sage
    M['k_top'] = wood('k_top', hexc('#D6B38A'), hexc('#B48A5E'), 0.45, 30, 0.1, 'Z')
    M['counter'] = marble('counter', hexc('#F1EEE9'), hexc('#CFC8BE'), 0.18, 1.0, 0.1, 0.03)
    M['splash'] = tiles('splash', hexc('#F4F2EE'), hexc('#ECE9E3'), 0.25, 0.6, '#D8D3CA', 0.08,
                        kind='stone', offset=0.5, mortar=0.002, scale=8)
    M['wardrobe'] = M['oakv']
    M['tvwall'] = wood('tvwall', hexc('#D1AC80'), hexc('#AE8358'), 0.5, 30, 0.0, 'Z')
    M['art1'] = art('art1', [hexc('#E9E2D4'), hexc('#C9B08A'), hexc('#7E8C6E'), hexc('#2F2F2B')], 1.4, 'wave')
    M['art2'] = art('art2', [hexc('#EFEAE0'), hexc('#D7C4A5'), hexc('#9AA58A')], 1.0)
    M['pot'] = plain('pot', hexc('#E7E1D6'), 0.7, bump=0.1, bscale=60)                  # stoneware
    M['pot2'] = plain('pot2', hexc('#3B3A37'), 0.6)
    M['lampshade'] = shade('lampshade', (0.96, 0.93, 0.86, 1))
    M['vase'] = plain('vase', hexc('#D9D2C4'), 0.6, bump=0.1, bscale=40)
    M['accentmetal'] = M['matblack']
    return M


def trad():
    M = common()
    M['name'] = 'trad'
    M['wall'] = plain('wall', hexc('#EFE4CF'), 0.92, spec=0.3, bump=0.04, bscale=50)       # warm lime cream
    M['accent'] = plain('accent', hexc('#B8643F'), 0.95, bump=0.08, bscale=30)             # terracotta lime plaster
    M['accent2'] = plain('accent2', hexc('#C9973E'), 0.95, bump=0.08, bscale=30)           # haldi mustard
    M['floor'] = tiles('floor', hexc('#EFE6D6'), hexc('#C9B79A'), 2, 2, '#B9A98F', 0.12, kind='marble', scale=1.4)
    M['border'] = marble('border', hexc('#6B3A2A'), hexc('#3E2219'), 0.12, 2.0)
    M['kfloor'] = tiles('kfloor', hexc('#A6513A'), hexc('#8E4330'), 1, 1, '#6E3526', 0.35, kind='stone', scale=6)  # red oxide
    M['bathfloor'] = tiles('bathfloor', hexc('#B9A58A'), hexc('#A8937A'), 1, 1, '#8E7D66', 0.4, kind='stone', scale=6)
    M['bathwall'] = tiles('bathwall', hexc('#E9E0CF'), hexc('#DCD1BD'), 1, 1, '#C3B79F', 0.12, kind='stone', scale=4,
                          tint2=hexc('#5E7FA0'), var=0.5)
    M['skirt'] = wood('skirt', hexc('#7A4B26'), hexc('#5A3418'), 0.4, 30, 0.2, 'X')
    M['oak'] = wood('teak', hexc('#9A6534'), hexc('#6E4220'), 0.38, 30, 0.25, 'X')          # teak
    M['oakv'] = wood('teakv', hexc('#9A6534'), hexc('#6E4220'), 0.38, 30, 0.25, 'Z')
    M['oakd'] = wood('sheesham', hexc('#6A3E22'), hexc('#45261296'[:7]), 0.36, 30, 0.3, 'Z')
    M['frame'] = wood('wframe', hexc('#6E4422'), hexc('#4E2E16'), 0.4, 30, 0.2, 'Z')       # wooden window frames
    M['door'] = wood('door', hexc('#8A5A2E'), hexc('#5E3818'), 0.38, 30, 0.25, 'Z')
    M['doorframe'] = M['door']
    M['maindoor'] = wood('maindoor', hexc('#7A4A22'), hexc('#4C2A10'), 0.35, 30, 0.35, 'Z')
    M['handle'] = brushed('brass', hexc('#C9A055'), 0.22)
    M['brass'] = M['handle']
    M['copper'] = plain('copper', hexc('#B8734A'), 0.25, metal=1.0)
    M['sofa'] = fabric('sofa', hexc('#E8DCC4'), 0.95, 0.5, 700, 0.35)                     # ivory cotton
    M['cush1'] = velvet('cush1', hexc('#7A1E22'))                                           # maroon
    M['cush2'] = fabric('cush2', hexc('#C9952B'), 0.9, 0.6, 900, 0.3)                       # mustard silk
    M['cush3'] = pattern_rug('cush3', hexc('#2E3A6B'), hexc('#E8DCC4'), hexc('#7A1E22'), 18, 45, 0.8)  # ikat
    M['throw'] = pattern_rug('throw', hexc('#C9952B'), hexc('#B5832A'), hexc('#7A1E22'), 16, 45, 0.9)
    M['rug'] = pattern_rug('rug', hexc('#8E2A22'), hexc('#2F3D6E'), hexc('#E6D6B4'), 3.0, 45, 1.0)  # kilim
    M['rug2'] = pattern_rug('rug2', hexc('#B4672E'), hexc('#EAD9B8'), hexc('#5A2A1C'), 4.0, 45, 1.0)
    M['bedfab'] = fabric('bedfab', hexc('#7A1E22'), 0.9, 0.6, 700, 0.3)
    M['drape'] = fabric('drape', hexc('#C9952B'), 0.9, 0.6, 900, 0.2)
    M['sheer'] = sheer('sheer', (0.98, 0.94, 0.86, 1), 0.5)
    M['metal'] = M['brass']
    M['k_base'] = wood('k_base', hexc('#8A5A2E'), hexc('#5E3818'), 0.4, 30, 0.2, 'Z')
    M['k_top'] = plain('k_top', hexc('#EFE4CF'), 0.5)
    M['counter'] = marble('counter', hexc('#1E1C1B'), hexc('#4A4642'), 0.12, 3.0, 0.2, 0.08, hexc('#2B2826'))  # black granite
    M['splash'] = tiles('splash', hexc('#F1E9DA'), hexc('#E6DCC8'), 0.5, 0.5, '#CDBFA3', 0.1, kind='stone',
                        scale=6, tint2=hexc('#2F5D8A'), var=0.55)   # blue/white patterned
    M['wardrobe'] = M['oakv']
    M['tvwall'] = M['oakv']
    M['jaali'] = M['oakd']
    M['art1'] = art('art1', [hexc('#7A1E22'), hexc('#C9952B'), hexc('#2E3A6B'), hexc('#E8DCC4')], 3.0, 'voronoi')
    M['art2'] = art('art2', [hexc('#2E5A3A'), hexc('#C9952B'), hexc('#7A1E22')], 2.0, 'wave')
    M['pot'] = plain('pot', hexc('#A85A36'), 0.8, bump=0.15, bscale=50)                   # terracotta
    M['pot2'] = M['brass']
    M['lampshade'] = shade('lampshade', (0.95, 0.75, 0.4, 1))
    M['vase'] = M['brass']
    M['marigold'] = plain('marigold', hexc('#F09A1A'), 0.8, sss=0.2)
    M['marigold2'] = plain('marigold2', hexc('#F4C21A'), 0.8, sss=0.2)
    M['rangoli1'] = art('rangoli1', [hexc('#E23D28'), hexc('#F4C21A'), hexc('#2E7D32'), hexc('#F5F0E6'), hexc('#7B1FA2')], 6, 'voronoi')
    M['cane'] = pattern_rug('cane', hexc('#C9A46A'), hexc('#5A3A1E'), hexc('#C9A46A'), 120, 45, 0.6)
    M['accentmetal'] = M['brass']
    return M


def lux():
    M = common()
    M['name'] = 'lux'
    M['wall'] = plain('wall', hexc('#E2DCD3'), 0.85, spec=0.35, bump=0.015, bscale=60)     # warm greige
    M['accent'] = plain('accent', hexc('#3C3A37'), 0.85, bump=0.02, bscale=50)             # charcoal
    M['floor'] = tiles('floor', hexc('#F2F0EC'), hexc('#9C9790'), 4, 2, '#D9D5CE', 0.06, kind='marble',
                       scale=0.8, mortar=0.0012, bump=0.15)                                  # statuario
    M['kfloor'] = M['floor']
    M['bathfloor'] = tiles('bathfloor', hexc('#3A3836'), hexc('#5A5652'), 2, 2, '#2A2826', 0.2, kind='marble', scale=1.5)
    M['bathwall'] = tiles('bathwall', hexc('#EFEDE9'), hexc('#A7A29B'), 2, 4, '#D8D4CD', 0.08, kind='marble',
                          scale=0.8, mortar=0.001)
    M['skirt'] = brushed('skirtgold', hexc('#C9A45C'), 0.25)
    M['oak'] = wood('walnut', hexc('#6B4A33'), hexc('#3F2A1C'), 0.32, 30, 0.35, 'X')
    M['oakv'] = wood('walnutv', hexc('#6B4A33'), hexc('#3F2A1C'), 0.32, 30, 0.35, 'Z')
    M['oakd'] = M['oakv']
    M['frame'] = plain('frame', hexc('#3B3530'), 0.35, 0.6)                                # bronze aluminium
    M['door'] = plain('door', hexc('#CFC6BA'), 0.35, coat=0.2)                              # greige lacquer
    M['doorframe'] = M['oakv']
    M['maindoor'] = wood('maindoor', hexc('#4A3426'), hexc('#2A1C13'), 0.28, 30, 0.6, 'Z')
    M['handle'] = brushed('gold', hexc('#D2AE66'), 0.18)
    M['gold'] = M['handle']
    M['sofa'] = velvet('sofa', hexc('#1F4A44'))                                             # emerald-teal velvet
    M['cush1'] = velvet('cush1', hexc('#C9A98A'))                                           # blush
    M['cush2'] = fabric('cush2', hexc('#E8E0D2'), 0.6, 1.0, 900, 0.2, tint=hexc('#FFFFFF'))  # silk ivory
    M['cush3'] = velvet('cush3', hexc('#B8863B'))                                           # ochre velvet
    M['throw'] = fabric('throw', hexc('#8E8478'), 0.9, 0.7, 300, 0.4)
    M['rug'] = art('rugart', [hexc('#BEB7AD'), hexc('#8E877D'), hexc('#D9D3CA'), hexc('#5A554F')], 0.8, 'wave')
    M['rug2'] = fabric('rug2', hexc('#B9B2A8'), 0.8, 1.0, 300, 0.5)
    M['bedfab'] = velvet('bedfab', hexc('#BFB2A0'))
    M['drape'] = fabric('drape', hexc('#B6A58C'), 0.6, 1.0, 900, 0.15, tint=hexc('#FFF4DD'))  # champagne satin
    M['sheer'] = sheer('sheer', (0.96, 0.94, 0.9, 1), 0.5)
    M['metal'] = M['gold']
    M['k_base'] = plain('k_base', hexc('#2E2E30'), 0.12, coat=1.0)                          # high-gloss charcoal
    M['k_top'] = M['oakv']
    M['counter'] = marble('counter', hexc('#F3F1ED'), hexc('#8C8780'), 0.06, 0.9, 0.3, 0.05)  # calacatta quartz
    M['splash'] = M['counter']
    M['wardrobe'] = plain('wardrobe', hexc('#3A3633'), 0.2, coat=0.6)
    M['tvwall'] = marble('tvwall', hexc('#EDEAE5'), hexc('#6E6860'), 0.05, 0.7, 0.4, 0.06)
    M['fluted'] = M['oakv']
    M['art1'] = art('art1', [hexc('#1D1D1D'), hexc('#C9A45C'), hexc('#E8E2D8'), hexc('#3A3A3A')], 1.0, 'wave')
    M['art2'] = art('art2', [hexc('#E6E0D6'), hexc('#B8A27E'), hexc('#5B5047')], 1.2)
    M['pot'] = plain('pot', hexc('#1E1E1E'), 0.3, coat=0.5)
    M['pot2'] = M['gold']
    M['lampshade'] = shade('lampshade', (0.96, 0.92, 0.84, 1))
    M['vase'] = realglass('vase', (0.75, 0.6, 0.45, 1), 0.05)
    M['bronzeglass'] = realglass('bronzeglass', (0.55, 0.42, 0.3, 1), 0.02)
    M['flutedglass'] = realglass('flutedglass', (0.95, 0.95, 0.93, 1), 0.25)
    M['accentmetal'] = M['gold']
    return M


KITS = {'minimal': minimal, 'trad': trad, 'lux': lux}
