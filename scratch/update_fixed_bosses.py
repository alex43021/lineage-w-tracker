import json
import re
import sys
import os

# Fix console encoding
sys.stdout.reconfigure(encoding='utf-8')

# 66 New Fixed Bosses specified by user
new_fixed_bosses = [
    # 精靈王 每日12:00 23:00
    {
        "name": "精靈王",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["12:00", "23:00"],
        "spawn_keywords": ["精靈王", "出現"],
        "death_keywords": ["精靈王", "擊敗"],
        "cooldown_mins": 1440
    },
    # 克特 阿勒尼亞 每日 18:00
    {
        "name": "克特",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["18:00"],
        "spawn_keywords": ["克特", "出現"],
        "death_keywords": ["克特", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "阿勒尼亞",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["18:00"],
        "spawn_keywords": ["阿勒尼亞", "出現"],
        "death_keywords": ["阿勒尼亞", "擊敗"],
        "cooldown_mins": 1440
    },
    # 古代巨人 週五~周六 18:00
    {
        "name": "古代巨人",
        "type": "fixed",
        "days": [5, 6],
        "fixed_times": ["18:00"],
        "spawn_keywords": ["古代巨人", "出現"],
        "death_keywords": ["古代巨人", "擊敗"],
        "cooldown_mins": 1440
    },
    # 巫師 被遺忘者阿爾斯卡利亞 每日 18:15
    {
        "name": "巫師",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["18:15"],
        "spawn_keywords": ["巫師", "出現"],
        "death_keywords": ["巫師", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "被遺忘者阿爾斯卡利亞",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["18:15"],
        "spawn_keywords": ["被遺忘者阿爾斯卡利亞", "阿爾斯卡利亞", "出現"],
        "death_keywords": ["被遺忘者阿爾斯卡利亞", "阿爾斯卡利亞", "擊敗"],
        "cooldown_mins": 1440
    },
    # 死亡 周一、週三 18:30
    {
        "name": "死亡",
        "type": "fixed",
        "days": [1, 3],
        "fixed_times": ["18:30"],
        "spawn_keywords": ["死亡", "出現"],
        "death_keywords": ["死亡", "擊敗"],
        "cooldown_mins": 1440
    },
    # 古拉 週二、周四 18:30
    {
        "name": "古拉",
        "type": "fixed",
        "days": [2, 4],
        "fixed_times": ["18:30"],
        "spawn_keywords": ["古拉", "出現"],
        "death_keywords": ["古拉", "擊敗"],
        "cooldown_mins": 1440
    },
    # 巨蟻女皇 周一~周五 18:30
    {
        "name": "巨蟻女皇",
        "type": "fixed",
        "days": [1, 2, 3, 4, 5],
        "fixed_times": ["18:30"],
        "spawn_keywords": ["巨蟻女皇", "出現"],
        "death_keywords": ["巨蟻女皇", "擊敗"],
        "cooldown_mins": 1440
    },
    # 墮落 週五 18:30
    {
        "name": "墮落",
        "type": "fixed",
        "days": [5],
        "fixed_times": ["18:30"],
        "spawn_keywords": ["墮落", "出現"],
        "death_keywords": ["墮落", "擊敗"],
        "cooldown_mins": 1440
    },
    # 惡魔 哈汀 週六 18:30
    {
        "name": "惡魔",
        "type": "fixed",
        "days": [6],
        "fixed_times": ["18:30"],
        "spawn_keywords": ["惡魔", "出現"],
        "death_keywords": ["惡魔", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "哈汀",
        "type": "fixed",
        "days": [6],
        "fixed_times": ["18:30"],
        "spawn_keywords": ["哈汀", "出現"],
        "death_keywords": ["哈汀", "擊敗"],
        "cooldown_mins": 1440
    },
    # 卡爾圖藍 週日 18:30
    {
        "name": "卡爾圖藍",
        "type": "fixed",
        "days": [0],
        "fixed_times": ["18:30"],
        "spawn_keywords": ["卡爾圖藍", "卡爾圖蘭", "出現"],
        "death_keywords": ["卡爾圖藍", "卡爾圖蘭", "擊敗"],
        "cooldown_mins": 1440
    },
    # 扭曲的傑尼斯女王 死亡的殭屍王 殘酷的艾莉絲 每日 19:00
    {
        "name": "扭曲的傑尼斯女王",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["19:00"],
        "spawn_keywords": ["扭曲的傑尼斯女王", "扭曲傑尼斯女王", "出現"],
        "death_keywords": ["扭曲的傑尼斯女王", "扭曲傑尼斯女王", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "死亡的殭屍王",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["19:00"],
        "spawn_keywords": ["死亡的殭屍王", "出現"],
        "death_keywords": ["死亡的殭屍王", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "殘酷的艾莉絲",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["19:00"],
        "spawn_keywords": ["殘酷的艾莉絲", "出現"],
        "death_keywords": ["殘酷的艾莉絲", "擊敗"],
        "cooldown_mins": 1440
    },
    # 不信的幻象眼魔 地獄的黑豹 黑暗的騎士范德 每日 19:15
    {
        "name": "不信的幻象眼魔",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["19:15"],
        "spawn_keywords": ["不信的幻象眼魔", "不幸的幻象眼魔", "出現"],
        "death_keywords": ["不信的幻象眼魔", "不幸的幻象眼魔", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "地獄的黑豹",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["19:15"],
        "spawn_keywords": ["地獄的黑豹", "出現"],
        "death_keywords": ["地獄的黑豹", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "黑暗的騎士范德",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["19:15"],
        "spawn_keywords": ["黑暗的騎士范德", "出現"],
        "death_keywords": ["黑暗的騎士范德", "擊敗"],
        "cooldown_mins": 1440
    },
    # 恐怖的吸血鬼 不死的木乃伊王 不滅的巫妖 每日 19:30
    {
        "name": "恐怖的吸血鬼",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["19:30"],
        "spawn_keywords": ["恐怖的吸血鬼", "恐怖吸血鬼", "出現"],
        "death_keywords": ["恐怖的吸血鬼", "恐怖吸血鬼", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "不死的木乃伊王",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["19:30"],
        "spawn_keywords": ["不死的木乃伊王", "出現"],
        "death_keywords": ["不死的木乃伊王", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "不滅的巫妖",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["19:30"],
        "spawn_keywords": ["不滅的巫妖", "出現"],
        "death_keywords": ["不滅的巫妖", "擊敗"],
        "cooldown_mins": 1440
    },
    # 傲慢的烏格奴斯 黑色亡靈萊奧斯 每日 19:45
    {
        "name": "傲慢的烏格奴斯",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["19:45"],
        "spawn_keywords": ["傲慢的烏格奴斯", "出現"],
        "death_keywords": ["傲慢的烏格奴斯", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "黑色亡靈萊奧斯",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["19:45"],
        "spawn_keywords": ["黑色亡靈萊奧斯", "出現"],
        "death_keywords": ["黑色亡靈萊奧斯", "擊敗"],
        "cooldown_mins": 1440
    },
    # 死亡騎士 周一~周六 19:45
    {
        "name": "死亡騎士",
        "type": "fixed",
        "days": [1, 2, 3, 4, 5, 6],
        "fixed_times": ["19:45"],
        "spawn_keywords": ["死亡騎士", "出現"],
        "death_keywords": ["死亡騎士", "擊敗"],
        "cooldown_mins": 1440
    },
    # 漆黑的死亡騎士 週日 19:45
    {
        "name": "漆黑的死亡騎士",
        "type": "fixed",
        "days": [0],
        "fixed_times": ["19:45"],
        "spawn_keywords": ["漆黑的死亡騎士", "出現"],
        "death_keywords": ["漆黑的死亡騎士", "擊敗"],
        "cooldown_mins": 1440
    },
    # 鑽石高崙 周一 19:45
    {
        "name": "鑽石高崙",
        "type": "fixed",
        "days": [1],
        "fixed_times": ["19:45"],
        "spawn_keywords": ["鑽石高崙", "出現"],
        "death_keywords": ["鑽石高崙", "擊敗"],
        "cooldown_mins": 1440
    },
    # 船長卡利索 週二 19:45
    {
        "name": "船長卡利索",
        "type": "fixed",
        "days": [2],
        "fixed_times": ["19:45"],
        "spawn_keywords": ["船長卡利索", "出現"],
        "death_keywords": ["船長卡利索", "擊敗"],
        "cooldown_mins": 1440
    },
    # 疾風的巨大飛龍 週三 19:45
    {
        "name": "疾風的巨大飛龍",
        "type": "fixed",
        "days": [3],
        "fixed_times": ["19:45"],
        "spawn_keywords": ["疾風的巨大飛龍", "出現"],
        "death_keywords": ["疾風的巨大飛龍", "擊敗"],
        "cooldown_mins": 1440
    },
    # 巨大蜈蚣 週四 19:45
    {
        "name": "巨大蜈蚣",
        "type": "fixed",
        "days": [4],
        "fixed_times": ["19:45"],
        "spawn_keywords": ["巨大蜈蚣", "出現"],
        "death_keywords": ["巨大蜈蚣", "擊敗"],
        "cooldown_mins": 1440
    },
    # 大黑長者 週五 19:45
    {
        "name": "大黑長者",
        "type": "fixed",
        "days": [5],
        "fixed_times": ["19:45"],
        "spawn_keywords": ["大黑長者", "出現"],
        "death_keywords": ["大黑長者", "擊敗"],
        "cooldown_mins": 1440
    },
    # 狂風的夏斯奇 週六 19:45
    {
        "name": "狂風的夏斯奇",
        "type": "fixed",
        "days": [6],
        "fixed_times": ["19:45"],
        "spawn_keywords": ["狂風的夏斯奇", "出現"],
        "death_keywords": ["狂風的夏斯奇", "擊敗"],
        "cooldown_mins": 1440
    },
    # 憤怒的/兇惡的飛龍王 週三、周五 20:00
    {
        "name": "憤怒的/兇惡的飛龍王",
        "type": "fixed",
        "days": [3, 5],
        "fixed_times": ["20:00"],
        "spawn_keywords": ["飛龍王", "出現"],
        "death_keywords": ["飛龍王", "擊敗"],
        "cooldown_mins": 1440
    },
    # 古代守護者 週四 20:00
    {
        "name": "古代守護者",
        "type": "fixed",
        "days": [4],
        "fixed_times": ["20:00"],
        "spawn_keywords": ["古代守護者", "出現"],
        "death_keywords": ["古代守護者", "擊敗"],
        "cooldown_mins": 1440
    },
    # 亞力安王 週六 20:00
    {
        "name": "亞力安王",
        "type": "fixed",
        "days": [6],
        "fixed_times": ["20:00"],
        "spawn_keywords": ["亞力安王", "出現"],
        "death_keywords": ["亞力安王", "擊敗"],
        "cooldown_mins": 1440
    },
    # 巨大牛人 週日 20:00
    {
        "name": "巨大牛人",
        "type": "fixed",
        "days": [0],
        "fixed_times": ["20:00"],
        "spawn_keywords": ["巨大牛人", "出現"],
        "death_keywords": ["巨大牛人", "擊敗"],
        "cooldown_mins": 1440
    },
    # 自警團長馬托爾 每日 20:30
    {
        "name": "自警團長馬托爾",
        "type": "fixed",
        "days": [0, 1, 2, 3, 4, 5, 6],
        "fixed_times": ["20:30"],
        "spawn_keywords": ["自警團長馬托爾", "出現"],
        "death_keywords": ["自警團長馬托爾", "擊敗"],
        "cooldown_mins": 1440
    },
    # 不死鳥 周一、周三、週五、週日 20:30
    {
        "name": "不死鳥",
        "type": "fixed",
        "days": [0, 1, 3, 5],
        "fixed_times": ["20:30"],
        "spawn_keywords": ["不死鳥", "出現"],
        "death_keywords": ["不死鳥", "擊敗"],
        "cooldown_mins": 1440
    },
    # 塔坤 週二、周四、周六 20:30
    {
        "name": "塔坤",
        "type": "fixed",
        "days": [2, 4, 6],
        "fixed_times": ["20:30"],
        "spawn_keywords": ["塔坤", "出現"],
        "death_keywords": ["塔坤", "擊敗"],
        "cooldown_mins": 1440
    },
    # 歐西里斯 週三 20:30
    {
        "name": "歐西里斯",
        "type": "fixed",
        "days": [3],
        "fixed_times": ["20:30"],
        "spawn_keywords": ["歐西里斯", "出現"],
        "death_keywords": ["歐西里斯", "擊敗"],
        "cooldown_mins": 1440
    },
    # 傑弗雷庫 週四 20:30
    {
        "name": "傑弗雷庫",
        "type": "fixed",
        "days": [4],
        "fixed_times": ["20:30"],
        "spawn_keywords": ["傑弗雷庫", "出現"],
        "death_keywords": ["傑弗雷庫", "擊敗"],
        "cooldown_mins": 1440
    },
    # 暗殺軍王史雷佛 冥法軍王海露拜 魔獸軍王巴蘭卡 法令軍王蕾雅 亡靈可利波斯 周一~周二 21:00
    {
        "name": "暗殺軍王史雷佛",
        "type": "fixed",
        "days": [1, 2],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["暗殺軍王史雷佛", "出現"],
        "death_keywords": ["暗殺軍王史雷佛", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "冥法軍王海露拜",
        "type": "fixed",
        "days": [1, 2],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["冥法軍王海露拜", "出現"],
        "death_keywords": ["冥法軍王海露拜", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "魔獸軍王巴蘭卡",
        "type": "fixed",
        "days": [1, 2],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["魔獸軍王巴蘭卡", "出現"],
        "death_keywords": ["魔獸軍王巴蘭卡", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "法令軍王蕾雅",
        "type": "fixed",
        "days": [1, 2],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["法令軍王蕾雅", "出現"],
        "death_keywords": ["法令軍王蕾雅", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "亡靈可利波斯",
        "type": "fixed",
        "days": [1, 2],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["亡靈可利波斯", "出現"],
        "death_keywords": ["亡靈可利波斯", "擊敗"],
        "cooldown_mins": 1440
    },
    # 狂神夜 霧華 週三 21:00
    {
        "name": "狂神夜",
        "type": "fixed",
        "days": [3],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["狂神夜", "出現"],
        "death_keywords": ["狂神夜", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "霧華",
        "type": "fixed",
        "days": [3],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["霧華", "出現"],
        "death_keywords": ["霧華", "擊敗"],
        "cooldown_mins": 1440
    },
    # 前哨基地隊長巴爾加勒 暴走的貝格拉斯 血腥龍 週四 21:00
    {
        "name": "前哨基地隊長巴爾加勒",
        "type": "fixed",
        "days": [4],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["前哨基地隊長巴爾加勒", "巴爾加勒", "出現"],
        "death_keywords": ["前哨基地隊長巴爾加勒", "巴爾加勒", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "暴走的貝格拉斯",
        "type": "fixed",
        "days": [4],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["暴走的貝格拉斯", "貝格拉斯", "出現"],
        "death_keywords": ["暴走的貝格拉斯", "貝格拉斯", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "血腥龍",
        "type": "fixed",
        "days": [4],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["血腥龍", "出現"],
        "death_keywords": ["血腥龍", "擊敗"],
        "cooldown_mins": 1440
    },
    # 法利昂 週五 21:00
    {
        "name": "法利昂",
        "type": "fixed",
        "days": [5],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["法利昂", "出現"],
        "death_keywords": ["法利昂", "擊敗"],
        "cooldown_mins": 1440
    },
    # 艾奇德娜 鐮刀死神 支配的先知 週六 21:00
    {
        "name": "艾奇德娜",
        "type": "fixed",
        "days": [6],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["艾奇德娜", "出現"],
        "death_keywords": ["艾奇德娜", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "鐮刀死神",
        "type": "fixed",
        "days": [6],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["鐮刀死神", "出現"],
        "death_keywords": ["鐮刀死神", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "支配的先知",
        "type": "fixed",
        "days": [6],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["支配的先知", "出現"],
        "death_keywords": ["支配的先知", "擊敗"],
        "cooldown_mins": 1440
    },
    # [傳統] 克特 [傳統] 巴風特 週日 21:00
    {
        "name": "[傳統] 克特",
        "type": "fixed",
        "days": [0],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["[傳統] 克特", "[傳統]克特", "克特", "出現"],
        "death_keywords": ["[傳統] 克特", "[傳統]克特", "克特", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "[傳統] 巴風特",
        "type": "fixed",
        "days": [0],
        "fixed_times": ["21:00"],
        "spawn_keywords": ["[傳統] 巴風特", "[傳統]巴風特", "巴風特", "出現"],
        "death_keywords": ["[傳統] 巴風特", "[傳統]巴風特", "巴風特", "擊敗"],
        "cooldown_mins": 1440
    },
    # 冰之女王 週二 22:00
    {
        "name": "冰之女王",
        "type": "fixed",
        "days": [2],
        "fixed_times": ["22:00"],
        "spawn_keywords": ["冰之女王", "出現"],
        "death_keywords": ["冰之女王", "擊敗"],
        "cooldown_mins": 1440
    },
    # 守門人拉克沙爾 週三 22:00
    {
        "name": "守門人拉克沙爾",
        "type": "fixed",
        "days": [3],
        "fixed_times": ["22:00"],
        "spawn_keywords": ["守門人拉克沙爾", "出現"],
        "death_keywords": ["守門人拉克沙爾", "擊敗"],
        "cooldown_mins": 1440
    },
    # 菈特莫爾 週四 22:00
    {
        "name": "菈特莫爾",
        "type": "fixed",
        "days": [4],
        "fixed_times": ["22:00"],
        "spawn_keywords": ["菈特莫爾", "出現"],
        "death_keywords": ["菈特莫爾", "擊敗"],
        "cooldown_mins": 1440
    },
    # 地龍守護騎士 安塔瑞斯 週五 22:00
    {
        "name": "地龍守護騎士",
        "type": "fixed",
        "days": [5],
        "fixed_times": ["22:00"],
        "spawn_keywords": ["地龍守護騎士", "出現"],
        "death_keywords": ["地龍守護騎士", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "安塔瑞斯",
        "type": "fixed",
        "days": [5],
        "fixed_times": ["22:00"],
        "spawn_keywords": ["安塔瑞斯", "出現"],
        "death_keywords": ["安塔瑞斯", "擊敗"],
        "cooldown_mins": 1440
    },
    # 梅塔特隆 週六 22:00
    {
        "name": "梅塔特隆",
        "type": "fixed",
        "days": [6],
        "fixed_times": ["22:00"],
        "spawn_keywords": ["梅塔特隆", "出現"],
        "death_keywords": ["梅塔特隆", "擊敗"],
        "cooldown_mins": 1440
    },
    # 墮落者迪亞勒 林德拜爾 扭曲的席琳 週日 22:00
    {
        "name": "墮落者迪亞勒",
        "type": "fixed",
        "days": [0],
        "fixed_times": ["22:00"],
        "spawn_keywords": ["墮落者迪亞勒", "出現"],
        "death_keywords": ["墮落者迪亞勒", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "林德拜爾",
        "type": "fixed",
        "days": [0],
        "fixed_times": ["22:00"],
        "spawn_keywords": ["林德拜爾", "出現"],
        "death_keywords": ["林德拜爾", "擊敗"],
        "cooldown_mins": 1440
    },
    {
        "name": "扭曲的席琳",
        "type": "fixed",
        "days": [0],
        "fixed_times": ["22:00"],
        "spawn_keywords": ["扭曲的席琳", "席琳", "出現"],
        "death_keywords": ["扭曲的席琳", "席琳", "擊敗"],
        "cooldown_mins": 1440
    }
]

print(f"Total new fixed bosses: {len(new_fixed_bosses)}")

# Load existing settings.json to get CD bosses
settings_path = "lineage-w-chat-capture/config/settings.json"
with open(settings_path, "r", encoding="utf-8") as f:
    settings = json.load(f)

# Keep all non-fixed (CD) bosses untouched
cd_rules = [r for r in settings.get("boss_rules", []) if r.get("type") != "fixed"]
print(f"Preserving existing CD bosses: {len(cd_rules)}")

combined_rules = new_fixed_bosses + cd_rules
print(f"Total combined rules: {len(combined_rules)}")

# 1. Update config/settings.json
settings["boss_rules"] = combined_rules
with open(settings_path, "w", encoding="utf-8") as f:
    json.dump(settings, f, indent=2, ensure_ascii=False)
print("Updated config/settings.json successfully.")

# 2. Update defaultBossRules in app.js and web/app.js
formatted_js = "const defaultBossRules = " + json.dumps(combined_rules, indent=2, ensure_ascii=False) + ";"

def replace_default_boss_rules(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    pattern = r"const defaultBossRules = \[[\s\S]*?\];"
    updated_content = re.sub(pattern, formatted_js, content)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(updated_content)
    print(f"Updated {filepath} successfully.")

replace_default_boss_rules("lineage-w-chat-capture/app.js")
replace_default_boss_rules("lineage-w-chat-capture/web/app.js")

# 3. Update Firebase RTDB
sys.path.insert(0, "lineage-w-chat-capture")
from core.firebase_client import FirebaseClient

api_key = settings.get("firebase_api_key", "AIzaSyCICtzptbLc7mpqAkf4Vt7mBoNxSax9zMg")
db_url = settings.get("firebase_url", "https://wchat-6ea90-default-rtdb.asia-southeast1.firebasedatabase.app/")
passcode = settings.get("firebase_passcode", "123456789")

fb = FirebaseClient(db_url, passcode, api_key=api_key)
ok = fb.update_boss_rules(combined_rules)
print(f"Uploaded new boss rules to Firebase RTDB: {ok}")

# Purge any stale boss states in Firebase RTDB
fb.purge_stale_boss_states(combined_rules)
print("Purged stale boss states in Firebase RTDB.")

# 4. Bump version in index.html and web/index.html
new_version = "v=20261109a"
for p in ["lineage-w-chat-capture/index.html", "lineage-w-chat-capture/web/index.html"]:
    with open(p, "r", encoding="utf-8") as f:
        c = f.read()
    c = re.sub(r"app\.js\?v=[^\"]+", f"app.js?{new_version}", c)
    with open(p, "w", encoding="utf-8") as f:
        f.write(c)
    print(f"Bumped version in {p} to {new_version}")

print("ALL UPDATES COMPLETED SUCCESSFULLY!")
