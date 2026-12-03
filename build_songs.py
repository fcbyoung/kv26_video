# -*- coding: utf-8 -*-
"""从 videos.json 的视频文件名提取歌名，写入 song 字段。

用法：python build_songs.py          # 只给缺失 song 的条目补歌名
      python build_songs.py --force  # 按文件名和 MANUAL 重新生成全部 song
对少数文件名不规范的条目使用 MANUAL 映射；新增视频时如提取结果不理想，
在 MANUAL 中补一条后加 --force 重新运行。默认不会覆盖手工修正过的歌名。
"""
import json
import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VIDEOS_JSON = ROOT / "videos.json"

# id -> 人工校对后的歌名（歌手 - 歌名）
MANUAL = {
    "001": "橙光音乐 - 月下蝶",
    "003": "Geoff Knorr - Russia (The Medieval Era)",
    "004": "谭咏麟 - 水中花（国语）",
    "005": "周华健 - 刀剑如梦",
    "006": "Coldplay - Paradise",
    "007": "徐梦圆 - China-Y",
    "008": "Shocking Blue - Venus",
    "009": "Groove Coverage - Far Away from Home",
    "012": "Christina Aguilera - Reflection",
    "014": "Vicetone - South Beach",
    "015": "Madonna - Lucky Star",
    "016": "Major Lazer,Nyla,Fuse ODG - Light It Up (Remix)",
    "017": "Yanni - With An Orchid",
    "018": "Little Big Town - Tornado",
    "024": "Danny Gokey - Second Hand Heart",
    "025": "周杰伦 - 圣诞星",
    "026": "Berliner Philharmoniker; Herbert von Karajan - Nutcracker Suite, Op.71a: Valse des fleurs",
    "028": "Owl City - Fireflies",
    "032": "Nightwish - While Your Lips Are Still Red (Theme from the Movie Lieksa!)",
    "038": "张超 - 上春山",
    "042": "Ne-yo - Miss Independent",
    "048": "Arctic Monkeys - Four Out Of Five",
    "050": "心上的花儿漫来 - 常雅琼",
    "053": "Darin - B What U Wanna B",
    "055": "Guy Sebastian - Before I Go",
    "056": "The Colourist - Little Games",
    "057": "Olympic Ayres - Magic",
    "067": "林宥嘉 - 残酷月光",
    "079": "巫启贤 - 团圆",
    "083": "SING女团 - 寄明月",
    "084": "小旭音乐 - 天墉城",
    "085": "厦门六中合唱团 - 鱼戏莲叶间",
    "087": "田丰 - 花蝴蝶",
    "094": "David Archuleta - Running",
    "100": "OneRepublic - Stop And Stare",
    "101": "U2 - Beautiful Day",
    "102": "Maroon 5 - Daylight",
    "103": "Lenka - Knock Knock",
    "106": "Nickelback - Someday",
    "108": "Hans Zimmer - F1",
    "111": "Duffy - Delayed Devotion",
    "120": "Bastille - Send Them Off!",
    "123": "Kygo,Imagine Dragons - Born to Be Yours",
    "133": "赵传 - 特别的想念",
}


def song_from_url(url: str) -> str:
    name = urllib.parse.unquote(url.rsplit("/", 1)[-1])
    name = re.sub(r"_\s*720p\s*\.mp4$", "", name, flags=re.I)
    name = re.sub(r"\.(mp4|mkv|mov|avi|flv)$", "", name, flags=re.I)
    name = re.sub(r"_+", " ", name).strip()
    name = re.sub(r"\s*-\s*$", "", name).strip()
    name = re.sub(r"\s*-\s*", " - ", name)
    name = re.sub(r"\s{2,}", " ", name).strip()
    return name


def main():
    videos = json.loads(VIDEOS_JSON.read_text(encoding="utf-8"))
    force = "--force" in sys.argv
    auto, manual_count, kept = 0, 0, 0
    for v in videos:
        if v.get("song") and not force:
            kept += 1
            continue
        vid = str(v["id"])
        if vid in MANUAL:
            proposed = MANUAL[vid]
            manual_count += 1
        else:
            proposed = song_from_url(v["video_url"])
            auto += 1
        v["song"] = proposed
    VIDEOS_JSON.write_text(
        json.dumps(videos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"共 {len(videos)} 期：自动提取 {auto} 条，人工映射 {manual_count} 条，保留已有手工修正 {kept} 条。")
    print("人工校对条目：")
    for v in videos:
        if str(v["id"]) in MANUAL:
            print(f"  {v['id']}  {v['song']}")


if __name__ == "__main__":
    main()
