# Merge public XMLTV sources, remap channel ids to the playlist tvg-ids.
import re, urllib.request, xml.etree.ElementTree as ET
SOURCES=[('karenda','https://raw.githubusercontent.com/karenda-jp/etc/refs/heads/main/guides.xml'),
         ('japanterebi','https://animenosekai.github.io/japanterebi-xmltv/guide.xml'),
         ('jcom','https://raw.githubusercontent.com/dbghelp/JCOM-TV-EPG/refs/heads/main/jcom.xml')]
# playlist tvg-id -> (display name, [candidate source channel ids in priority order])
MAP={
'nhk_g_tokyo':('NHK総合',['NHK東京・総合_jp','jcom_2_1024_32736']),'nhk_e_tokyo':('NHKEテレ',['NHK東京・教育_jp','jcom_2_1032_32737']),
'ntv':('日本テレビ',['日本テレビ_jp','jcom_2_1040_32738']),'tbs':('TBS',['TBS_jp','jcom_2_1048_32739']),'fuji_tv':('フジテレビ',['フジテレビ_jp','jcom_2_1056_32740']),
'tv_asahi':('テレビ朝日',['テレビ朝日_jp','jcom_2_1064_32741']),'tv_tokyo':('テレビ東京',['テレ東_jp','jcom_2_1072_32742']),
'tokyo_mx_1':('TOKYO MX1',['TOKYO・MX_jp','TokyoMX1.jp','jcom_2_23608_32391']),
'nhk_g_osaka':('NHK総合・大阪',['NHK大阪・総合_jp','jcom_2_40960_32112']),'mbs':('MBS',['毎日テレビ_jp','jcom_2_2064_32722']),
'abc':('ABCテレビ',['ABCテレビ_jp','jcom_2_2072_32723']),'kansai_tv':('関西テレビ',['関西テレビ_jp','jcom_2_2080_32724']),
'yomiuri_tv':('読売テレビ',['読売テレビ_jp','jcom_2_2088_32725']),'tv_osaka':('テレビ大阪',['テレビ大阪_jp','jcom_2_41008_32118']),
'sun_tv':('サンテレビ',['サンテレビ_jp','jcom_2_43056_32086']),
'nhk_bs':('NHK BS',['NHK・BS_jp','NHKBS.jp','jcom_3_101_4']),'bs_ntv':('BS日テレ',['BS日テレ_jp','BSNipponTV.jp','jcom_3_141_4']),
'bs_asahi':('BS朝日',['BS朝日_jp','BSAsahi.jp','jcom_3_151_4']),'bs_tbs':('BS-TBS',['BS-TBS_jp','BSTBS.jp','jcom_3_161_4']),
'bs_tv_tokyo':('BSテレ東',['BSテレ東_jp','BSTVTokyo.jp','jcom_3_171_4']),'bs_fuji':('BSフジ',['BSフジ_jp','BSFuji.jp','jcom_3_181_4']),
'nhk_bsp_4k':('NHK BS4K',['NHKBSP4K.jp','jcom_3_101_11']),'wowow_prime':('WOWOWプライム',['WOWOWPrime.jp','jcom_3_191_4']),
'wowow_cinema':('WOWOWシネマ',['WOWOWCinema.jp','jcom_3_193_4']),'wowow_live':('WOWOWライブ',['WOWOWLive.jp','jcom_3_192_4']),
'bs10_star_channel':('BS10',['StarBS10.jp','jcom_3_200_4']),
'js1':('J SPORTS 1',['J-SPORTS-1_jp','JSPORTS1.jp','jcom_120_168_65406']),'js2':('J SPORTS 2',['J-SPORTS-2_jp','JSPORTS2.jp','jcom_120_169_65406']),
'js3':('J SPORTS 3',['J-SPORTS-3_jp','JSPORTS3.jp','jcom_120_158_65406']),'js4':('J SPORTS 4',['J-SPORTS-4_jp','JSPORTS4.jp','jcom_120_132_65534']),
'green_channel':('グリーンチャンネル',['グリーンチャンネル_jp','GreenChannel.jp','jcom_120_164_65406']),
'animax':('アニマックス',['Animax.in','jcom_120_149_65406']),'nihon_eiga':('日本映画専門チャンネル',['日本映画専門チャンネル_jp','NihonEigaSenmonChannel.jp','jcom_120_125_65534']),
'sky_a':('スカイA',['スカイA_jp','SkyA.jp','jcom_120_147_65406']),'fishing_vision':('釣りビジョン',['FishingVision.jp','jcom_120_145_65406']),
'disney_channel':('ディズニー・チャンネル',['DisneyChannel.jp','jcom_120_183_65406']),'jcom_bs':('J:COM BS',['BSShochikuTokyu.jp','jcom_3_260_4']),
'jidaigeki':('時代劇専門チャンネル',['時代劇専門チャンネル_jp','JidaigekiSenmonChannel.jp','jcom_120_159_65406']),
'toei_channel':('東映チャンネル',['東映チャンネル_jp','ToeiChannel.jp','jcom_120_173_65406']),
'eigeki':('衛星劇場',['衛星劇場_jp','EiseiGekijo.jp','jcom_120_127_65406']),'family_geki':('ファミリー劇場',['FamilyGekijyo.jp','jcom_120_157_65406']),
'movie_plus':('ムービープラス',['ムービープラス_jp','MoviePlus.jp','jcom_120_122_65534']),
'home_drama':('ホームドラマチャンネル',['HomeDramaChannel.jp','jcom_120_141_65406']),'tabi_channel':('旅チャンネル',['TABIChannel.jp','jcom_120_143_65406']),
'fuji_tv_next':('フジテレビNEXT',['FujiTVNEXT.jp','jcom_120_137_65406']),'gaora':('GAORA SPORTS',['GAORA-SPORTS_jp','GAORASPORTS.jp','jcom_120_146_65406']),
'golf_network':('ゴルフネットワーク',['ゴルフネットワーク_jp','GolfNetwork.jp','jcom_120_167_65406']),
'ntv_plus':('日テレジータス',['日テレジータス_jp','NitteleGPlus.jp','jcom_120_166_65406']),'mondo_tv':('MONDO TV',['MONDOTV.jp','jcom_120_160_65406']),
'channel_ginga':('チャンネル銀河',['ChannelGinga.jp','jcom_120_135_65534']),'space_shower':('スペースシャワーTV',['スペースシャワーTV_jp','SpaceShowerTV.jp','jcom_120_156_65406']),
'music_japan_tv':('ミュージック・ジャパンTV',['MusicJapanTV.jp']),'kayo_pops':('歌謡ポップスチャンネル',['歌謡ポップスチャンネル_jp','KayoPops.jp','jcom_120_175_65406']),
'mtv':('MTV',['MTV_jp','MTV.jp','jcom_120_150_65406']),'lala_tv':('LaLa TV',['LaLaTV.jp','jcom_120_123_65534']),
'sky_stage':('タカラヅカ・スカイ・ステージ',['TAKARAZUKASKYSTAGE.jp','jcom_120_154_65406']),
'kids_station':('キッズステーション',['KidsStation.jp','jcom_120_163_65406']),'cartoon_network':('カートゥーン ネットワーク',['CartoonNetwork.jp','jcom_120_171_65406']),
'natgeo':('ナショナル ジオグラフィック',['NationalGeographic.jp','jcom_120_142_65406']),'disney_junior':('ディズニージュニア',['DisneyJunior.jp','jcom_120_130_65406']),
'discovery_channel':('ディスカバリーチャンネル',['DiscoveryChannelSoutheastAsia.sg@Japan','jcom_120_121_65534']),
'animal_planet':('アニマルプラネット',['AnimalPlanet.jp','jcom_120_186_65406']),'history_channel':('ヒストリーチャンネル',['History.jp','jcom_120_134_65534']),
'cnn_j':('CNNj',['CNNj.jp','jcom_120_180_65406']),'bbc_news':('BBCニュース',['BBCNews.uk@AsiaPacific','jcom_120_257_65534']),
'tbs_news':('TBS NEWS',['TBSNewsCS.jp','jcom_120_152_65406']),
'bs_yoshimoto':('BSよしもと',['BSYoshimoto.jp','jcom_3_265_4']),
}

# aliases for the second playlist's tvg-ids
MAP['bs01']=MAP['nhk_bsp_4k']
MAP['bs02']=MAP['bs_ntv']
MAP['bs03']=MAP['bs_asahi']
MAP['bs04']=MAP['bs_tbs']
MAP['bs05']=MAP['bs_tv_tokyo']
MAP['bs06']=MAP['bs_fuji']
MAP['bs07']=MAP['wowow_cinema']
MAP['bs10']=MAP['bs10_star_channel']
MAP['bs11']=MAP['nhk_bs']
MAP['bs12']=MAP['wowow_prime']
MAP['bs14']=MAP['green_channel']
MAP['bs15']=MAP['animax']
MAP['bs18']=MAP['js1']
MAP['bs19']=MAP['js2']
MAP['bs20']=MAP['wowow_live']
MAP['bs21']=MAP['js3']
MAP['bs22']=MAP['js4']
MAP['bs23']=MAP['nihon_eiga']
MAP['bs24']=MAP['disney_channel']
MAP['bs25']=MAP['fishing_vision']
MAP['bs26']=MAP['space_shower']
MAP['bs31']=MAP['jcom_bs']
MAP['cs01']=MAP['sky_a']
MAP['cs02']=MAP['ntv_plus']
MAP['cs03']=MAP['golf_network']
MAP['cs04']=MAP['jidaigeki']
MAP['cs05']=MAP['home_drama']
MAP['cs06']=MAP['music_japan_tv']
MAP['cs07']=MAP['kids_station']
MAP['cs08']=MAP['discovery_channel']
MAP['cs09']=MAP['history_channel']
MAP['cs10']=MAP['natgeo']
MAP['cs11']=MAP['tbs_news']
MAP['cs12']=MAP['tabi_channel']
MAP['cs13']=MAP['kayo_pops']
MAP['cs15']=MAP['bbc_news']
MAP['cs16']=MAP['cnn_j']
MAP['cs17']=MAP['gaora']
MAP['cs18']=MAP['mtv']
MAP['cs19']=MAP['lala_tv']
MAP['cs20']=MAP['family_geki']
MAP['cs21']=MAP['mondo_tv']
MAP['cs22']=MAP['eigeki']
MAP['cs23']=MAP['disney_junior']
MAP['cs24']=MAP['animal_planet']
MAP['cs25']=MAP['cartoon_network']
MAP['cs26']=MAP['fuji_tv_next']
MAP['cs27']=MAP['toei_channel']
MAP['cs28']=MAP['sky_stage']
MAP['cs29']=MAP['channel_ginga']
MAP['gd02']=MAP['nhk_e_tokyo']
MAP['gd03']=MAP['ntv']
MAP['gd04']=MAP['tbs']
MAP['gd05']=MAP['fuji_tv']
MAP['gd06']=MAP['tv_asahi']
MAP['gd07']=MAP['tv_tokyo']
MAP['gd08']=MAP['tokyo_mx_1']
MAP['gx01']=MAP['mbs']
MAP['gx02']=MAP['abc']
MAP['gx03']=MAP['kansai_tv']
MAP['gx04']=MAP['yomiuri_tv']
MAP['gx05']=MAP['tv_osaka']
MAP['gx06']=MAP['nhk_g_osaka']
MAP['gx07']=MAP['sun_tv']
MAP['nhk_g_tky']=MAP['nhk_g_tokyo']
MAP['kbs']=('KBS京都',['KBS京都_jp','jcom_2_42032_32102'])
MAP['kbs_kyoto']=MAP['kbs']
MAP.update({
'action_channel':('アクションチャンネル',['AXN.jp', 'ActionChannel.jp', 'jcom_120_148_65406']),
'at-x':('AT-X',['ATX.jp']),
'bs08':('BS10プレミアム',['jcom_3_201_4']),
'bs_11':('BS11',['BS11.jp', 'jcom_3_211_4']),
'bs_12':('BS12',['BS12.jp', 'jcom_3_222_4']),
'dlife':('Dlife',['Dlife.jp']),
'fighting_tv_samurai':('FIGHTING TV サムライ',['FIGHTINGTVSamurai.jp']),
'fuji_tv_one':('フジテレビONE',['FujiTVONE.jp']),
'fuji_tv_two':('フジテレビTWO',['FujiTVTWO.jp']),
'kbs-world_jp':('KBS WORLD',['KBSWorldJapan.jp']),
'kntv':('KNTV',['KNTV.jp']),
'mnet_jp':('Mnet',['MnetJapan.jp']),
'music_on_tv':('MUSIC ON! TV',['MUSICONTV.jp']),
'mystery_channel':('ミステリーチャンネル',['MysteryChannel.jp', 'jcom_120_153_65406']),
'neco_ch':('映画・チャンネルNECO',['ChannelNECO.jp', 'jcom_120_151_65406']),
'nittele_plus':('日テレプラス',['NittelePlus.jp', 'NipponTVPlus.jp']),
'ntv_news24':('日テレNEWS24',['NTVNEWS24.jp']),
'shogi_channel':('囲碁・将棋チャンネル',['IgoShogiChannel.jp']),
'sport_live_plus':('スポーツライブ＋',['SportsLivePlus.jp']),
'tbs_channel_1':('TBSチャンネル1',['TBSChannel1.jp']),
'tbs_channel_2':('TBSチャンネル2',['TBSChannel2.jp']),
'tetsu':('鉄道チャンネル',['TetsudoChannel.jp']),
'the_cinema':('ザ・シネマ',['TheCinema.jp', 'jcom_120_133_65534']),
'tokyo_mx2':('TOKYO MX2',['TOKYO・MX2_jp', 'TokyoMX2.jp']),
'tv_asahi_channel_1':('テレ朝チャンネル1',['TVAsahiChannel1.jp']),
'tv_asahi_channel_2':('テレ朝チャンネル2',['TVAsahiChannel2.jp']),
'wowow_plus':('WOWOWプラス',['WOWOWPlus.jp', 'jcom_120_155_65406']),
'weather_news':('ウェザーニュース',['SORAWeatherChannel.jp']),
'pigoo_nsfw':('Pigoo',['Pigoo.jp']),
'v_paradise_nsfw':('V☆パラダイス',['VParadise.jp']),
'nouve_para':('ヌーヴェルパラダイス',['ParadiseTV.jp']),
})

def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'epg-builder/1.0'})
    return urllib.request.urlopen(req,timeout=120).read()
progs={}  # source channel id -> [programme elements as strings]
for name,url in SOURCES:
    try: data=fetch(url)
    except Exception as e: print(name,'fetch failed',e); continue
    root=ET.fromstring(data)
    n=0
    for p in root.iter('programme'):
        progs.setdefault(p.get('channel'),[]).append(p); n+=1
    print(name,'programmes',n)
out=ET.Element('tv',{'generator-info-name':'epg-builder'})
missing=[]; chosen_map={}
for tvg,(disp,cands) in MAP.items():
    ch=ET.SubElement(out,'channel',{'id':tvg}); dn=ET.SubElement(ch,'display-name'); dn.text=disp
    chosen=next((c for c in cands if progs.get(c)),None)
    if not chosen: missing.append(tvg); continue
    chosen_map[tvg]=chosen
    print(tvg,'<-',chosen,len(progs[chosen]))
for tvg,chosen in chosen_map.items():
    for p in progs[chosen]:
        import copy; q=copy.deepcopy(p); q.set('channel',tvg)
        for tag in ('desc','category','icon','episode-num','credits','rating','star-rating','image','url','length','date','country','language','orig-language','premiere','new','subtitles','audio','video','previously-shown','last-chance'):
            for el in q.findall(tag): q.remove(el)
        out.append(q)
ET.ElementTree(out).write('guides.xml',encoding='utf-8',xml_declaration=True)
print('missing',missing)
