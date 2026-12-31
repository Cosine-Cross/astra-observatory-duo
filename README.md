# astra-observatory-duo
A repository for the piano and violin arrangement of Camellia’s Observatory, managing editable scores, MIDI files, audio previews, and arrangement revisions, with a focus on melodic fidelity and practical playability.

## 小提琴与钢琴二重奏

[试听](Observatory/Observatory-Duo.mp3) · [乐谱册](Observatory/Observatory-Book.pdf) · [跟谱视频](Observatory/Observatory-Score.mp4) · [MIDI](Observatory/Observatory-Duo.mid) · [MusicXML](Observatory/Observatory-Duo.musicxml)

原速 195 BPM，共 164 小节。[练习目录](Observatory/Practice)包含 156 BPM 慢练版和分声部伴奏。详见[合练说明与音色署名](Observatory/README.txt)。

## 制作与验证

在 studio 目录中运行 Python 脚本。duo.py 保存编曲，notation.py 保存记谱和指法。安装 numpy、mido、music21 和 lxml 后，运行以下检查。

```sh
python check.py
python audit.py
```

edit_export.py 可重新生成 MIDI 与 MusicXML，需在 tools/xsd 下放置 W3C MusicXML 4.0 的 musicxml.xsd、xml.xsd 和 xlink.xsd。音视频与排版脚本作为制作参考保留，依赖本地采样库、字体、LilyPond、FFmpeg 和中间文件。仓库不包含原录屏、采样库或重复的成品压缩包。
