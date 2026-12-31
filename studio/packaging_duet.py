from guide import out,tab
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED,ZIP_DEFLATED
import hashlib
readme="""Observatory  ·  Camellia（かめりあ）
小提琴与钢琴二重奏

根据所提供的录屏听写、精简。主旋律、切分、转调与段落按录音安排，密集的电子声部浓缩为两人可分担的线条。音频采用乐器采样演示，未使用录屏音轨作伴奏，尚未由真人合排。

先听或看谱
  Observatory-Duo.mp3             原速合奏，约 3 分 31 秒
  Observatory-Duo.flac            同一演奏的 48 kHz、24 位无损音频
  Observatory-Score.mp4           原速跟谱，195 BPM
  Practice/156-Score.mp4          慢速跟谱，156 BPM，带四拍预备
  Observatory-Book.pdf            合练索引、总谱和两份分谱，共 18 页
  Observatory-Score.pdf           8 页合奏总谱
  Observatory-Piano.pdf           6 页钢琴分谱
  Observatory-Violin.pdf          3 页小提琴分谱

乐谱册首页的段落可以点击。在支持章节的播放器中，两份跟谱视频都可以按 A 至 N 跳转。
原速合奏和原速视频保留开头约 1.3 秒的预备时间，不响节拍器。视频右上角的圆点提示拍子。

分声部练习
  Practice 里的音轨开头都有四拍预备，第一拍音高较高。
  练小提琴时播放 156-Piano.mp3 或 195-Piano.mp3，只听钢琴。
  练钢琴时播放 156-Violin.mp3 或 195-Violin.mp3，只听小提琴。
  156-Duo.mp3 是慢速合奏。按较慢速度重新演奏，音高与原速相同。
  建议先练第 28 至 36、95 至 96 和 153 至 160 小节，再接回全曲。

演奏要点
  全曲 4/4 拍，164 小节。每只手的最快连续起音为八分音符。
  钢琴从降 B2 到降 E5，共 30 个不同琴键。左手单音，右手最多同时按两个音，最宽纯五度。踏板余音可叠加。
  小提琴从 D4 到 C6，只拉单音。第 28 小节改拨弦，第 36 小节恢复弓奏。罗马数字 III 表示建议第三把位。
  指法与把位可按手型调整。第 164 小节末音有延长记号，两人听着琴声一起收尾。

编辑
  Observatory-Duo.musicxml        MusicXML 4.0，含两个乐器、三行谱表与演奏标记
  Observatory-Duo.mid             标准 MIDI 类型 1，小提琴、钢琴右手、钢琴左手独立分轨
  两份编辑文件都从第 1 小节第一拍开始，省去预备拍。MIDI 的钢琴包含踏板控制，小提琴第 28 小节切换拨弦音色。
  若要与原速 MP3 对齐，请将第 1 小节第一拍放在 1.305 秒。MIDI 与乐谱按拍计时，音频另含开头留白和结尾延音。
  载入其他软件后，音色和分页可能因软件设置改变。打印可直接使用 PDF。

排练位置
  时间从相应音频开头算起，已计入留白或预备拍。

  段落   原速       慢速       小节       乐句
"""
for key,name,span,t1,t2,hint in tab():
 readme+=f'   {key}    {t1}    {t2}    {span:9}  {name}\n'
readme+="""
乐器采样来源

Salamander Grand Piano V3 by Alexander Holm
FreePats SFZ + FLAC v3+20200602, assembled by Roberto for FreePats
https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html
Creative Commons Attribution 3.0
https://creativecommons.org/licenses/by/3.0/

Versilian Studios Chamber Orchestra 2, Community Edition, Solo Violin
Versilian Studios / Sam Gossner
https://github.com/sgossner/VSCO-2-CE
CC0 1.0
https://creativecommons.org/publicdomain/zero/1.0/

采样经音高、力度、起音与收音、声像、混响等处理。许可信息适用于相应音色素材，原作的权利归其权利人所有。
"""
(out/'README.txt').write_text(readme,encoding='utf-8-sig')
def pack():
 files=sorted(f for f in out.rglob('*') if f.is_file() and f.suffix in ['.mp3','.mp4','.flac','.musicxml','.mid','.pdf','.txt'])
 assert len(files)==16,(len(files),files)
 dest=out/'Observatory-Complete.zip'
 with ZipFile(dest,'w') as z:
  for f in files:
   z.write(f,'Observatory/'+f.relative_to(out).as_posix(),compress_type=(ZIP_STORED if f.suffix in ['.flac','.mp3','.mp4'] else ZIP_DEFLATED))
 with ZipFile(dest) as z:
  assert z.testzip() is None
  assert len(z.namelist())==len(files)
  for f in files:
   assert z.read('Observatory/'+f.relative_to(out).as_posix())==f.read_bytes()
   print(f.relative_to(out).as_posix(),f.stat().st_size)
 print('COMPLETE',dest,dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())
if __name__=='__main__':pack()
