# Merge public XMLTV sources, remap channel ids to the playlist tvg-ids.
import re, urllib.request, xml.etree.ElementTree as ET
SOURCES=[('karenda','https://raw.githubusercontent.com/karenda-jp/etc/refs/heads/main/guides.xml'),
         ('japanterebi','https://animenosekai.github.io/japanterebi-xmltv/guide.xml')]
# playlist tvg-id -> (display name, [candidate source channel ids in priority order])
MAP={
'nhk_g_tokyo':('NHK総合',['NHK東京・総合_jp']),'nhk_e_tokyo':('NHKEテレ',['NHK東京・教育_jp']),
'ntv':('日本テレビ',['日本テレビ_jp']),'tbs':('TBS',['TBS_jp']),'fuji_tv':('フジテレビ',['フジテレビ_jp']),
'tv_asahi':('テレビ朝日',['テレビ朝日_jp']),'tv_tokyo':('テレビ東京',['テレ東_jp']),
'tokyo_mx_1':('TOKYO MX1',['TOKYO・MX_jp','TokyoMX1.jp']),
'nhk_g_osaka':('NHK総合・大阪',['NHK大阪・総合_jp']),'mbs':('MBS',['毎日テレビ_jp']),
'abc':('ABCテレビ',['ABCテレビ_jp']),'kansai_tv':('関西テレビ',['関西テレビ_jp']),
'yomiuri_tv':('読売テレビ',['読売テレビ_jp']),'tv_osaka':('テレビ大阪',['テレビ大阪_jp']),
'sun_tv':('サンテレビ',['サンテレビ_jp']),
'nhk_bs':('NHK BS',['NHK・BS_jp','NHKBS.jp']),'bs_ntv':('BS日テレ',['BS日テレ_jp','BSNipponTV.jp']),
'bs_asahi':('BS朝日',['BS朝日_jp','BSAsahi.jp']),'bs_tbs':('BS-TBS',['BS-TBS_jp','BSTBS.jp']),
'bs_tv_tokyo':('BSテレ東',['BSテレ東_jp','BSTVTokyo.jp']),'bs_fuji':('BSフジ',['BSフジ_jp','BSFuji.jp']),
'nhk_bsp_4k':('NHK BS4K',['NHKBSP4K.jp']),'wowow_prime':('WOWOWプライム',['WOWOWPrime.jp']),
'wowow_cinema':('WOWOWシネマ',['WOWOWCinema.jp']),'wowow_live':('WOWOWライブ',['WOWOWLive.jp']),
'bs10_star_channel':('BS10',['StarBS10.jp']),
'js1':('J SPORTS 1',['J-SPORTS-1_jp','JSPORTS1.jp']),'js2':('J SPORTS 2',['J-SPORTS-2_jp','JSPORTS2.jp']),
'js3':('J SPORTS 3',['J-SPORTS-3_jp','JSPORTS3.jp']),'js4':('J SPORTS 4',['J-SPORTS-4_jp','JSPORTS4.jp']),
'green_channel':('グリーンチャンネル',['グリーンチャンネル_jp','GreenChannel.jp']),
'animax':('アニマックス',['Animax.in']),'nihon_eiga':('日本映画専門チャンネル',['日本映画専門チャンネル_jp','NihonEigaSenmonChannel.jp']),
'sky_a':('スカイA',['スカイA_jp','SkyA.jp']),'fishing_vision':('釣りビジョン',['FishingVision.jp']),
'disney_channel':('ディズニー・チャンネル',['DisneyChannel.jp']),'jcom_bs':('J:COM BS',['BSShochikuTokyu.jp']),
'jidaigeki':('時代劇専門チャンネル',['時代劇専門チャンネル_jp','JidaigekiSenmonChannel.jp']),
'toei_channel':('東映チャンネル',['東映チャンネル_jp','ToeiChannel.jp']),
'eigeki':('衛星劇場',['衛星劇場_jp','EiseiGekijo.jp']),'family_geki':('ファミリー劇場',['FamilyGekijyo.jp']),
'movie_plus':('ムービープラス',['ムービープラス_jp','MoviePlus.jp']),
'home_drama':('ホームドラマチャンネル',['HomeDramaChannel.jp']),'tabi_channel':('旅チャンネル',['TABIChannel.jp']),
'fuji_tv_next':('フジテレビNEXT',['FujiTVNEXT.jp']),'gaora':('GAORA SPORTS',['GAORA-SPORTS_jp','GAORASPORTS.jp']),
'golf_network':('ゴルフネットワーク',['ゴルフネットワーク_jp','GolfNetwork.jp']),
'ntv_plus':('日テレジータス',['日テレジータス_jp','NitteleGPlus.jp']),'mondo_tv':('MONDO TV',['MONDOTV.jp']),
'channel_ginga':('チャンネル銀河',['ChannelGinga.jp']),'space_shower':('スペースシャワーTV',['スペースシャワーTV_jp','SpaceShowerTV.jp']),
'music_japan_tv':('ミュージック・ジャパンTV',['MusicJapanTV.jp']),'kayo_pops':('歌謡ポップスチャンネル',['歌謡ポップスチャンネル_jp','KayoPops.jp']),
'mtv':('MTV',['MTV_jp','MTV.jp']),'lala_tv':('LaLa TV',['LaLaTV.jp']),
'sky_stage':('タカラヅカ・スカイ・ステージ',['TAKARAZUKASKYSTAGE.jp']),
'kids_station':('キッズステーション',['KidsStation.jp']),'cartoon_network':('カートゥーン ネットワーク',['CartoonNetwork.jp']),
'natgeo':('ナショナル ジオグラフィック',['NationalGeographic.jp']),'disney_junior':('ディズニージュニア',['DisneyJunior.jp']),
'discovery_channel':('ディスカバリーチャンネル',['DiscoveryChannelSoutheastAsia.sg@Japan']),
'animal_planet':('アニマルプラネット',['AnimalPlanet.jp']),'history_channel':('ヒストリーチャンネル',['History.jp']),
'cnn_j':('CNNj',['CNNj.jp']),'bbc_news':('BBCニュース',['BBCNews.uk@AsiaPacific']),
'tbs_news':('TBS NEWS',['TBSNewsCS.jp']),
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
