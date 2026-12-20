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
}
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
missing=[]
for tvg,(disp,cands) in MAP.items():
    ch=ET.SubElement(out,'channel',{'id':tvg}); dn=ET.SubElement(ch,'display-name'); dn.text=disp
    chosen=next((c for c in cands if progs.get(c)),None)
    if not chosen: missing.append(tvg); continue
    for p in progs[chosen]:
        p.set('channel',tvg); out.append(p)
    print(tvg,'<-',chosen,len(progs[chosen]))
ET.ElementTree(out).write('guides.xml',encoding='utf-8',xml_declaration=True)
print('missing',missing)
