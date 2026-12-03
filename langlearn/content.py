# -*- coding: utf-8 -*-
"""Static curriculum content for the LinguaGo language learning platform.

The content is intentionally data-driven so that lessons, exercises and placement
quizzes can be generated consistently for every target language.
"""

from __future__ import annotations

import random
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Language and level configuration
# ---------------------------------------------------------------------------

LANGUAGES: Dict[str, dict] = {
    "en": {
        "name": "英语",
        "native_name": "English",
        "speech": "en-US",
        "levels": [
            {"code": "A1", "name": "入门", "description": "零基础起步，掌握问候、数字与时间表达"},
            {"code": "A2", "name": "基础", "description": "覆盖饮食、购物、问路等日常场景"},
            {"code": "B1", "name": "进阶", "description": "谈论天气、工作、旅行与兴趣爱好"},
        ],
    },
    "ja": {
        "name": "日语",
        "native_name": "日本語",
        "speech": "ja-JP",
        "levels": [
            {"code": "N5", "name": "入门", "description": "五十音之后的第一步，掌握寒暄与基础句型"},
            {"code": "N4", "name": "基础", "description": "掌握日常会话所需的常用语法与词汇"},
            {"code": "N3", "name": "进阶", "description": "表达推测、经历与并列动作"},
        ],
    },
    "ko": {
        "name": "韩语",
        "native_name": "한국어",
        "speech": "ko-KR",
        "levels": [
            {"code": "TOPIK 1", "name": "入门", "description": "学会韩文字母后的基础会话表达"},
            {"code": "TOPIK 2", "name": "基础", "description": "点餐、购物、问路等生活场景"},
            {"code": "TOPIK 3", "name": "进阶", "description": "表达计划、经历与同时进行的动作"},
        ],
    },
}

# ---------------------------------------------------------------------------
# Themes (shared across languages)
# ---------------------------------------------------------------------------

THEMES: Dict[str, dict] = {
    "greetings": {"title": "问候与礼貌", "description": "学会打招呼、道谢与礼貌用语"},
    "introductions": {"title": "自我介绍", "description": "介绍姓名、来历与身边的朋友"},
    "numbers": {"title": "数字与量词", "description": "掌握基础数字与常用量词"},
    "time": {"title": "时间表达", "description": "谈论日期、时刻与日程安排"},
    "food": {"title": "饮食点单", "description": "点餐、描述口味与表达偏好"},
    "shopping": {"title": "购物与价格", "description": "询价、比较商品与付款"},
    "directions": {"title": "问路出行", "description": "方向、地点与交通出行"},
    "home": {"title": "居家生活", "description": "房间、家务与居住环境"},
    "weather": {"title": "天气与计划", "description": "谈论天气变化与未来安排"},
    "work": {"title": "职场沟通", "description": "会议、汇报与同事协作"},
    "travel": {"title": "旅行见闻", "description": "机场、酒店与观光体验"},
    "hobbies": {"title": "兴趣爱好", "description": "表达喜好与休闲活动"},
}

# Level -> themes mapping per language (12 lessons per language, 4 per level).
LEVEL_PLAN: Dict[str, List[Tuple[str, List[str]]]] = {
    "en": [
        ("A1", ["greetings", "introductions", "numbers", "time"]),
        ("A2", ["food", "shopping", "directions", "home"]),
        ("B1", ["weather", "work", "travel", "hobbies"]),
    ],
    "ja": [
        ("N5", ["greetings", "introductions", "numbers", "time"]),
        ("N4", ["food", "shopping", "directions", "home"]),
        ("N3", ["weather", "work", "travel", "hobbies"]),
    ],
    "ko": [
        ("TOPIK 1", ["greetings", "introductions", "numbers", "time"]),
        ("TOPIK 2", ["food", "shopping", "directions", "home"]),
        ("TOPIK 3", ["weather", "work", "travel", "hobbies"]),
    ],
}

NATIVE_TITLES: Dict[str, Dict[str, str]] = {
    "en": {
        "greetings": "Greetings & Politeness",
        "introductions": "Introducing Yourself",
        "numbers": "Numbers & Counters",
        "time": "Time & Dates",
        "food": "Food & Ordering",
        "shopping": "Shopping & Prices",
        "directions": "Directions & Transport",
        "home": "Home & Daily Life",
        "weather": "Weather & Plans",
        "work": "Work & Meetings",
        "travel": "Travel & Sightseeing",
        "hobbies": "Hobbies & Free Time",
    },
    "ja": {
        "greetings": "あいさつと礼儀",
        "introductions": "自己紹介",
        "numbers": "数字と助数詞",
        "time": "時間と予定",
        "food": "食べ物と注文",
        "shopping": "買い物と値段",
        "directions": "道案内と交通",
        "home": "家と日常生活",
        "weather": "天気と予定",
        "work": "仕事と会議",
        "travel": "旅行と観光",
        "hobbies": "趣味と余暇",
    },
    "ko": {
        "greetings": "인사와 예절",
        "introductions": "자기소개",
        "numbers": "숫자와 단위",
        "time": "시간과 약속",
        "food": "음식과 주문",
        "shopping": "쇼핑과 가격",
        "directions": "길 찾기와 교통",
        "home": "집과 일상",
        "weather": "날씨와 계획",
        "work": "업무와 회의",
        "travel": "여행과 관광",
        "hobbies": "취미와 여가",
    },
}

# ---------------------------------------------------------------------------
# Vocabulary: (word, reading, meaning)
# ---------------------------------------------------------------------------

WORDS: Dict[str, Dict[str, List[Tuple[str, str, str]]]] = {
    "en": {
        "greetings": [
            ("hello", "", "你好"),
            ("good morning", "", "早上好"),
            ("thank you", "", "谢谢"),
            ("goodbye", "", "再见"),
            ("please", "", "请"),
        ],
        "introductions": [
            ("my name is", "", "我叫……"),
            ("I am from", "", "我来自……"),
            ("nice to meet you", "", "很高兴认识你"),
            ("this is", "", "这是……"),
            ("I study", "", "我学习……"),
        ],
        "numbers": [
            ("one", "", "一"),
            ("two", "", "二"),
            ("three", "", "三"),
            ("ten", "", "十"),
            ("hundred", "", "百"),
        ],
        "time": [
            ("today", "", "今天"),
            ("tomorrow", "", "明天"),
            ("yesterday", "", "昨天"),
            ("morning", "", "早上"),
            ("night", "", "夜晚"),
        ],
        "food": [
            ("rice", "", "米饭"),
            ("water", "", "水"),
            ("coffee", "", "咖啡"),
            ("delicious", "", "美味的"),
            ("menu", "", "菜单"),
        ],
        "shopping": [
            ("price", "", "价格"),
            ("cheap", "", "便宜的"),
            ("expensive", "", "昂贵的"),
            ("buy", "", "购买"),
            ("card", "", "银行卡"),
        ],
        "directions": [
            ("left", "", "左边"),
            ("right", "", "右边"),
            ("go straight", "", "直走"),
            ("station", "", "车站"),
            ("near", "", "附近的"),
        ],
        "home": [
            ("house", "", "房子"),
            ("room", "", "房间"),
            ("kitchen", "", "厨房"),
            ("clean", "", "干净的"),
            ("window", "", "窗户"),
        ],
        "weather": [
            ("sunny", "", "晴朗的"),
            ("rain", "", "雨"),
            ("cloudy", "", "多云的"),
            ("hot", "", "炎热的"),
            ("cold", "", "寒冷的"),
        ],
        "work": [
            ("office", "", "办公室"),
            ("meeting", "", "会议"),
            ("deadline", "", "截止日期"),
            ("colleague", "", "同事"),
            ("report", "", "报告"),
        ],
        "travel": [
            ("airport", "", "机场"),
            ("ticket", "", "票"),
            ("passport", "", "护照"),
            ("hotel", "", "酒店"),
            ("sightseeing", "", "观光"),
        ],
        "hobbies": [
            ("hobby", "", "爱好"),
            ("music", "", "音乐"),
            ("movie", "", "电影"),
            ("reading", "", "阅读"),
            ("sport", "", "运动"),
        ],
    },
    "ja": {
        "greetings": [
            ("こんにちは", "konnichiwa", "你好"),
            ("おはようございます", "ohayou gozaimasu", "早上好"),
            ("ありがとうございます", "arigatou gozaimasu", "谢谢"),
            ("さようなら", "sayounara", "再见"),
            ("お願いします", "onegaishimasu", "请／拜托"),
        ],
        "introductions": [
            ("私の名前は", "わたしのなまえは", "我叫……"),
            ("出身は", "しゅっしんは", "来自……"),
            ("はじめまして", "hajimemashite", "初次见面"),
            ("こちらは", "kochira wa", "这位是……"),
            ("勉強しています", "べんきょうしています", "正在学习"),
        ],
        "numbers": [
            ("一", "いち", "一"),
            ("二", "に", "二"),
            ("三", "さん", "三"),
            ("十", "じゅう", "十"),
            ("百", "ひゃく", "百"),
        ],
        "time": [
            ("今日", "きょう", "今天"),
            ("明日", "あした", "明天"),
            ("昨日", "きのう", "昨天"),
            ("朝", "あさ", "早上"),
            ("夜", "よる", "夜晚"),
        ],
        "food": [
            ("ご飯", "ごはん", "米饭"),
            ("水", "みず", "水"),
            ("コーヒー", "こーひー", "咖啡"),
            ("おいしい", "おいしい", "好吃的"),
            ("メニュー", "めにゅー", "菜单"),
        ],
        "shopping": [
            ("値段", "ねだん", "价格"),
            ("安い", "やすい", "便宜的"),
            ("高い", "たかい", "贵的"),
            ("買う", "かう", "购买"),
            ("カード", "かーど", "银行卡"),
        ],
        "directions": [
            ("左", "ひだり", "左边"),
            ("右", "みぎ", "右边"),
            ("まっすぐ", "まっすぐ", "直走"),
            ("駅", "えき", "车站"),
            ("近い", "ちかい", "近的"),
        ],
        "home": [
            ("家", "いえ", "房子"),
            ("部屋", "へや", "房间"),
            ("台所", "だいどころ", "厨房"),
            ("きれい", "きれい", "干净的"),
            ("窓", "まど", "窗户"),
        ],
        "weather": [
            ("晴れ", "はれ", "晴天"),
            ("雨", "あめ", "雨"),
            ("曇り", "くもり", "多云"),
            ("暑い", "あつい", "炎热的"),
            ("寒い", "さむい", "寒冷的"),
        ],
        "work": [
            ("会社", "かいしゃ", "公司"),
            ("会議", "かいぎ", "会议"),
            ("締め切り", "しめきり", "截止日期"),
            ("同僚", "どうりょう", "同事"),
            ("報告", "ほうこく", "报告"),
        ],
        "travel": [
            ("空港", "くうこう", "机场"),
            ("切符", "きっぷ", "票"),
            ("パスポート", "ぱすぽーと", "护照"),
            ("ホテル", "ほてる", "酒店"),
            ("観光", "かんこう", "观光"),
        ],
        "hobbies": [
            ("趣味", "しゅみ", "爱好"),
            ("音楽", "おんがく", "音乐"),
            ("映画", "えいが", "电影"),
            ("読書", "どくしょ", "阅读"),
            ("運動", "うんどう", "运动"),
        ],
    },
    "ko": {
        "greetings": [
            ("안녕하세요", "annyeonghaseyo", "你好"),
            ("좋은 아침입니다", "joeun achimimnida", "早上好"),
            ("감사합니다", "gamsahamnida", "谢谢"),
            ("안녕히 가세요", "annyeonghi gaseyo", "再见"),
            ("부탁합니다", "butakhamnida", "请／拜托"),
        ],
        "introductions": [
            ("제 이름은", "je ireumeun", "我叫……"),
            ("출신은", "chulsineun", "来自……"),
            ("만나서 반갑습니다", "mannaseo bangapseumnida", "很高兴见到你"),
            ("이쪽은", "ijjogeun", "这位是……"),
            ("공부하고 있어요", "gongbuhago isseoyo", "正在学习"),
        ],
        "numbers": [
            ("하나", "hana", "一"),
            ("둘", "dul", "二"),
            ("셋", "set", "三"),
            ("열", "yeol", "十"),
            ("백", "baek", "百"),
        ],
        "time": [
            ("오늘", "oneul", "今天"),
            ("내일", "naeil", "明天"),
            ("어제", "eoje", "昨天"),
            ("아침", "achim", "早上"),
            ("밤", "bam", "夜晚"),
        ],
        "food": [
            ("밥", "bap", "米饭"),
            ("물", "mul", "水"),
            ("커피", "keopi", "咖啡"),
            ("맛있다", "masitda", "好吃的"),
            ("메뉴", "menyu", "菜单"),
        ],
        "shopping": [
            ("가격", "gagyeok", "价格"),
            ("싸다", "ssada", "便宜的"),
            ("비싸다", "bissada", "贵的"),
            ("사다", "sada", "购买"),
            ("카드", "kadeu", "银行卡"),
        ],
        "directions": [
            ("왼쪽", "oenjjok", "左边"),
            ("오른쪽", "oreunjjok", "右边"),
            ("직진", "jikjin", "直走"),
            ("역", "yeok", "车站"),
            ("가깝다", "gakkapda", "近的"),
        ],
        "home": [
            ("집", "jip", "房子"),
            ("방", "bang", "房间"),
            ("부엌", "bueok", "厨房"),
            ("깨끗하다", "kkaekkeutada", "干净的"),
            ("창문", "changmun", "窗户"),
        ],
        "weather": [
            ("맑다", "makda", "晴朗的"),
            ("비", "bi", "雨"),
            ("흐리다", "heurida", "多云的"),
            ("덥다", "deopda", "炎热的"),
            ("춥다", "chupda", "寒冷的"),
        ],
        "work": [
            ("회사", "hoesa", "公司"),
            ("회의", "hoeui", "会议"),
            ("마감", "magam", "截止日期"),
            ("동료", "dongnyo", "同事"),
            ("보고서", "bogoseo", "报告"),
        ],
        "travel": [
            ("공항", "gonghang", "机场"),
            ("표", "pyo", "票"),
            ("여권", "yeogwon", "护照"),
            ("호텔", "hotel", "酒店"),
            ("관광", "gwangwang", "观光"),
        ],
        "hobbies": [
            ("취미", "chwimi", "爱好"),
            ("음악", "eumak", "音乐"),
            ("영화", "yeonghwa", "电影"),
            ("독서", "dokseo", "阅读"),
            ("운동", "undong", "运动"),
        ],
    },
}

# ---------------------------------------------------------------------------
# Example sentences: (target sentence, Chinese translation)
# ---------------------------------------------------------------------------

SENTENCES: Dict[str, Dict[str, List[Tuple[str, str]]]] = {
    "en": {
        "greetings": [
            ("Hello, my name is Alex.", "你好，我叫 Alex。"),
            ("Good morning! How are you today?", "早上好！你今天怎么样？"),
        ],
        "introductions": [
            ("I am from Canada, and I study Chinese.", "我来自加拿大，我学习中文。"),
            ("This is my friend, Mina.", "这是我的朋友 Mina。"),
        ],
        "numbers": [
            ("There are three apples on the table.", "桌上有三个苹果。"),
            ("I have two tickets for the movie.", "我有两张电影票。"),
        ],
        "time": [
            ("I get up at seven in the morning.", "我早上七点起床。"),
            ("We will meet on Monday.", "我们周一见面。"),
        ],
        "food": [
            ("Would you like some coffee or tea?", "你想喝点咖啡还是茶？"),
            ("This soup is more delicious than that one.", "这个汤比那个更好喝。"),
        ],
        "shopping": [
            ("How much is this jacket?", "这件夹克多少钱？"),
            ("This bag is cheaper than that one.", "这个包比那个便宜。"),
        ],
        "directions": [
            ("Go straight and turn left at the station.", "直走，在车站左转。"),
            ("The hotel is near the station.", "酒店在车站附近。"),
        ],
        "home": [
            ("There is a small kitchen in my house.", "我家有一个小厨房。"),
            ("Please keep your room clean.", "请保持房间整洁。"),
        ],
        "weather": [
            ("It will rain tomorrow, so take an umbrella.", "明天会下雨，带上伞吧。"),
            ("It is going to be sunny this weekend.", "这个周末会是晴天。"),
        ],
        "work": [
            ("I have finished the report for the meeting.", "我已经完成了会议报告。"),
            ("My colleague has worked here for five years.", "我的同事在这里工作五年了。"),
        ],
        "travel": [
            ("I was waiting at the airport when you called.", "你打电话时我正在机场等候。"),
            ("We were taking photos near the hotel.", "我们当时正在酒店附近拍照。"),
        ],
        "hobbies": [
            ("Reading is my favorite hobby.", "阅读是我最喜欢的爱好。"),
            ("Listening to music helps me relax.", "听音乐帮助我放松。"),
        ],
    },
    "ja": {
        "greetings": [
            ("こんにちは。私はアレックスです。", "你好，我是 Alex。"),
            ("おはようございます。今日はいい天気ですね。", "早上好。今天天气真好呢。"),
        ],
        "introductions": [
            ("私はカナダから来ました。中国語を勉強しています。", "我来自加拿大，正在学习中文。"),
            ("こちらは私の友達のミナさんです。", "这位是我的朋友美奈。"),
        ],
        "numbers": [
            ("テーブルの上にりんごが三つあります。", "桌上有三个苹果。"),
            ("映画の切符を二枚買いました。", "我买了两张电影票。"),
        ],
        "time": [
            ("朝七時に起きます。", "早上七点起床。"),
            ("月曜日に会いましょう。", "周一见吧。"),
        ],
        "food": [
            ("コーヒーとお茶、どちらが飲みたいですか。", "咖啡和茶，你想喝哪个？"),
            ("このスープはあのスープよりおいしいです。", "这个汤比那个好喝。"),
        ],
        "shopping": [
            ("このジャケットはいくらですか。", "这件夹克多少钱？"),
            ("このかばんを見せてください。", "请给我看看这个包。"),
        ],
        "directions": [
            ("まっすぐ行って、駅で左に曲がってください。", "请直走，在车站左转。"),
            ("駅に着いてから、電話してください。", "到车站后请打电话。"),
        ],
        "home": [
            ("私の家には小さい台所があります。", "我家有一个小厨房。"),
            ("今、部屋を掃除しています。", "现在正在打扫房间。"),
        ],
        "weather": [
            ("明日は雨が降りそうです。傘を持って行ってください。", "明天好像要下雨，请带伞。"),
            ("週末は晴れそうです。", "周末看起来会放晴。"),
        ],
        "work": [
            ("会議の報告書を書き終わりました。", "会议报告已经写完了。"),
            ("毎日報告するようにしています。", "我尽量每天都汇报。"),
        ],
        "travel": [
            ("京都へ行ったことがありますか。", "你去过京都吗？"),
            ("空港で待っているとき、電話が来ました。", "在机场等待时，电话来了。"),
        ],
        "hobbies": [
            ("音楽を聞きながら勉強します。", "一边听音乐一边学习。"),
            ("私の趣味は映画を見ることです。", "我的爱好是看电影。"),
        ],
    },
    "ko": {
        "greetings": [
            ("안녕하세요. 저는 알렉스입니다.", "你好，我是 Alex。"),
            ("좋은 아침입니다. 오늘 날씨가 좋네요.", "早上好。今天天气真好。"),
        ],
        "introductions": [
            ("저는 캐나다에서 왔습니다. 중국어를 공부하고 있어요.", "我来自加拿大，正在学习中文。"),
            ("이쪽은 제 친구 미나예요.", "这位是我的朋友美娜。"),
        ],
        "numbers": [
            ("탁자 위에 사과가 세 개 있어요.", "桌上有三个苹果。"),
            ("영화표를 두 장 샀어요.", "我买了两张电影票。"),
        ],
        "time": [
            ("아침 일곱 시에 일어나요.", "早上七点起床。"),
            ("월요일에 만나요.", "周一见吧。"),
        ],
        "food": [
            ("커피와 차 중에 뭐가 마시고 싶어요?", "咖啡和茶，你想喝哪个？"),
            ("이 수프가 저 수프보다 더 맛있어요.", "这个汤比那个更好喝。"),
        ],
        "shopping": [
            ("이 재킷은 얼마예요?", "这件夹克多少钱？"),
            ("이 가방을 보여 주세요.", "请给我看看这个包。"),
        ],
        "directions": [
            ("직진하다가 역에서 왼쪽으로 가세요.", "直走，然后在车站左转。"),
            ("왼쪽으로 가면 역이 있어요.", "往左走就是车站。"),
        ],
        "home": [
            ("우리 집에는 작은 부엌이 있어요.", "我家有一个小厨房。"),
            ("지금 방을 청소하고 있어요.", "现在正在打扫房间。"),
        ],
        "weather": [
            ("내일 비가 오겠어요. 우산을 가져가세요.", "明天会下雨，请带伞。"),
            ("주말에는 맑겠어요.", "周末会放晴。"),
        ],
        "work": [
            ("회의 보고서를 다 썼어요.", "会议报告已经写完了。"),
            ("매일 보고하도록 하겠습니다.", "我会尽量每天汇报。"),
        ],
        "travel": [
            ("제주도에 간 적이 있어요?", "你去过济州岛吗？"),
            ("공항에서 기다리고 있을 때 전화가 왔어요.", "在机场等待时，电话来了。"),
        ],
        "hobbies": [
            ("음악을 들으면서 공부해요.", "一边听音乐一边学习。"),
            ("제 취미는 영화 보는 거예요.", "我的爱好是看电影。"),
        ],
    },
}

# ---------------------------------------------------------------------------
# Grammar focus per lesson
# ---------------------------------------------------------------------------

GRAMMAR: Dict[str, Dict[str, dict]] = {
    "en": {
        "greetings": {
            "title": "一般现在时 be 动词",
            "explanation": "am / is / are 用来介绍身份、描述状态。I 搭配 am，he/she/it 搭配 is，"
            "you/we/they 搭配 are。",
            "pattern": "I am + 名词/形容词 · He is + 名词/形容词",
        },
        "introductions": {
            "title": "自我介绍句型",
            "explanation": "用 My name is... 介绍姓名，用 I am from... 介绍来自哪里，"
            "用 This is... 介绍身边的人。",
            "pattern": "My name is + 名字 · I am from + 地点",
        },
        "numbers": {
            "title": "可数名词复数",
            "explanation": "可数名词表示两个及以上时通常加 -s 或 -es，注意不规则变化。",
            "pattern": "one book → two books · one box → two boxes",
        },
        "time": {
            "title": "时间介词 at / on / in",
            "explanation": "at 用于具体时刻，on 用于星期与日期，in 用于月份、年份与较长时段。",
            "pattern": "at 7 o'clock · on Monday · in May",
        },
        "food": {
            "title": "some 与 any",
            "explanation": "肯定句通常用 some，否定句和疑问句通常用 any，表示“一些”。",
            "pattern": "I have some water. / Do you have any water?",
        },
        "shopping": {
            "title": "形容词比较级",
            "explanation": "短形容词加 -er，长形容词前加 more，用 than 引出比较对象。",
            "pattern": "cheaper than · more expensive than",
        },
        "directions": {
            "title": "祈使句",
            "explanation": "祈使句以动词原形开头，用来发出指令或给出方向。",
            "pattern": "Turn left. · Go straight.",
        },
        "home": {
            "title": "There be 句型",
            "explanation": "There is / There are 表示某处存在某物，be 动词与后面的名词保持一致。",
            "pattern": "There is a window in the room.",
        },
        "weather": {
            "title": "一般将来时",
            "explanation": "will 和 be going to 都可以表示将来，be going to 更强调计划或迹象。",
            "pattern": "It will rain tomorrow. · It is going to be sunny.",
        },
        "work": {
            "title": "现在完成时",
            "explanation": "have / has + 过去分词，表示已经完成的动作或持续到现在的状态。",
            "pattern": "I have finished the report.",
        },
        "travel": {
            "title": "过去进行时",
            "explanation": "was / were + 动词 -ing，表示过去某一时刻正在进行的动作。",
            "pattern": "I was waiting at the airport.",
        },
        "hobbies": {
            "title": "动名词作主语",
            "explanation": "动词的 -ing 形式可以像名词一样作主语，谓语动词用单数。",
            "pattern": "Reading is my hobby.",
        },
    },
    "ja": {
        "greetings": {
            "title": "です・ます体",
            "explanation": "です・ます体是日语礼貌体，适用于正式场合与初次见面。",
            "pattern": "名詞 + です · 動詞ます",
        },
        "introductions": {
            "title": "助词 は 与 の",
            "explanation": "は 提示句子的主题，の 连接名词表示所属关系。",
            "pattern": "私は〜です · 私の名前",
        },
        "numbers": {
            "title": "助数詞",
            "explanation": "数词后需要接量词，如 人、冊、枚，不同事物使用不同量词。",
            "pattern": "三人 · 二冊 · 三枚",
        },
        "time": {
            "title": "时间助词 に・から・まで",
            "explanation": "に 表示动作发生的时间点，から 表示起点，まで 表示终点。",
            "pattern": "七時に起きます · 九時から五時まで",
        },
        "food": {
            "title": "～たい",
            "explanation": "动词ます形去掉ます后接 たい，表示说话人的愿望。",
            "pattern": "水が飲みたいです",
        },
        "shopping": {
            "title": "～てください",
            "explanation": "动词て形后接 ください，礼貌地请求对方做某事。",
            "pattern": "これを見せてください",
        },
        "directions": {
            "title": "～てから",
            "explanation": "动词て形后接 から，表示做完前项动作之后再做后项动作。",
            "pattern": "駅に着いてから、電話します",
        },
        "home": {
            "title": "～ています",
            "explanation": "动词て形 + います，表示动作正在进行或状态持续。",
            "pattern": "今、掃除しています",
        },
        "weather": {
            "title": "～そうだ",
            "explanation": "接在词干后表示根据外观或迹象做出的推测，意为“看起来……”。",
            "pattern": "雨が降りそうです",
        },
        "work": {
            "title": "～ようにする",
            "explanation": "表示努力养成某种习惯或尽量做到某事。",
            "pattern": "毎日報告するようにしています",
        },
        "travel": {
            "title": "～たことがある",
            "explanation": "动词た形 + ことがある，表示曾经有过某种经历。",
            "pattern": "京都へ行ったことがあります",
        },
        "hobbies": {
            "title": "～ながら",
            "explanation": "动词ます形去掉ます后接 ながら，表示两个动作同时进行。",
            "pattern": "音楽を聞きながら勉強します",
        },
    },
    "ko": {
        "greetings": {
            "title": "입니다 / 이에요",
            "explanation": "礼貌体终结词尾，表示“是”。正式场合用 입니다，日常口语用 이에요/예요。",
            "pattern": "저는 학생입니다",
        },
        "introductions": {
            "title": "助词 은 / 는",
            "explanation": "은/는 表示句子的主题或对比，有收音时用 은，无收音时用 는。",
            "pattern": "저는 중국 사람입니다",
        },
        "numbers": {
            "title": "汉字数词与固有数词",
            "explanation": "汉字数词用于日期、价格等，固有数词用于计数人和物品。",
            "pattern": "삼백 원 · 세 개",
        },
        "time": {
            "title": "时间助词 에 / 부터 / 까지",
            "explanation": "에 表示时间点，부터 表示起点，까지 表示终点。",
            "pattern": "일곱 시에 일어나요",
        },
        "food": {
            "title": "-고 싶다",
            "explanation": "动词词干后接 -고 싶다，表示第一人称的愿望“想做某事”。",
            "pattern": "물을 마시고 싶어요",
        },
        "shopping": {
            "title": "-아/어 주세요",
            "explanation": "动词词干后接 -아/어 주세요，请求对方为自己做某事。",
            "pattern": "이것을 보여 주세요",
        },
        "directions": {
            "title": "-(으)면",
            "explanation": "连接词尾，表示条件“如果……的话”。",
            "pattern": "왼쪽으로 가면 역이 있어요",
        },
        "home": {
            "title": "-고 있다",
            "explanation": "动词词干后接 -고 있다，表示动作正在进行。",
            "pattern": "지금 청소하고 있어요",
        },
        "weather": {
            "title": "-겠-",
            "explanation": "先语末词尾，表示推测或说话人的意志，常用于天气与计划。",
            "pattern": "내일 비가 오겠어요",
        },
        "work": {
            "title": "-도록 하다",
            "explanation": "表示努力做到某事或让某种状态实现。",
            "pattern": "매일 보고하도록 하겠습니다",
        },
        "travel": {
            "title": "-(으)ㄴ 적이 있다",
            "explanation": "表示曾经有过某种经历，否定形式为 -(으)ㄴ 적이 없다。",
            "pattern": "제주도에 간 적이 있어요",
        },
        "hobbies": {
            "title": "-(으)면서",
            "explanation": "连接词尾，表示两个动作同时进行。",
            "pattern": "음악을 들으면서 공부해요",
        },
    },
}

SKILLS = [
    ("vocab", "词汇"),
    ("grammar", "语法"),
    ("listening", "听力"),
    ("speaking", "口语"),
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def lesson_id(language: str, theme: str) -> str:
    """Return the stable identifier of a lesson."""
    return f"{language}-{theme}"


def parse_lesson_id(value: str) -> Optional[Tuple[str, str]]:
    """Split a lesson id into (language, theme) or return None."""
    if not value or "-" not in value:
        return None
    language, theme = value.split("-", 1)
    if language not in LANGUAGES or theme not in THEMES:
        return None
    if theme not in WORDS.get(language, {}):
        return None
    return language, theme


def level_of(language: str, theme: str) -> str:
    for code, themes in LEVEL_PLAN[language]:
        if theme in themes:
            return code
    return LEVEL_PLAN[language][0][0]


def level_name(language: str, code: str) -> str:
    for item in LANGUAGES[language]["levels"]:
        if item["code"] == code:
            return f"{item['code']} {item['name']}"
    return code


def all_lesson_ids() -> List[str]:
    """Return every lesson id in curriculum order."""
    result = []
    for language, plan in LEVEL_PLAN.items():
        for _, themes in plan:
            for theme in themes:
                result.append(lesson_id(language, theme))
    return result


def ordered_themes(language: str) -> List[Tuple[str, str]]:
    """Return (level_code, theme) pairs in curriculum order for a language."""
    pairs: List[Tuple[str, str]] = []
    for code, themes in LEVEL_PLAN[language]:
        for theme in themes:
            pairs.append((code, theme))
    return pairs


def build_curriculum(language: str, progress: Optional[Dict[str, dict]] = None) -> dict:
    """Build the full curriculum tree for one language with attached progress."""
    progress = progress or {}
    levels = []
    overall_done = 0
    overall_total = 0
    unit_counter = 0
    for code, themes in LEVEL_PLAN[language]:
        level_meta = next(item for item in LANGUAGES[language]["levels"] if item["code"] == code)
        units = []
        for start in range(0, len(themes), 2):
            unit_counter += 1
            chunk = themes[start : start + 2]
            lessons = []
            for theme in chunk:
                lid = lesson_id(language, theme)
                item = progress.get(lid, {})
                lessons.append(
                    {
                        "id": lid,
                        "title": NATIVE_TITLES[language][theme],
                        "title_zh": THEMES[theme]["title"],
                        "theme": theme,
                        "level": code,
                        "level_name": level_meta["name"],
                        "vocab_count": len(WORDS[language][theme]),
                        "completed": bool(item.get("completed")),
                        "best_score": int(item.get("best_score") or 0),
                    }
                )
                overall_total += 1
                if item.get("completed"):
                    overall_done += 1
            titles = " · ".join(THEMES[t]["title"] for t in chunk)
            units.append(
                {
                    "id": f"{language}-{code.lower().replace(' ', '')}-u{unit_counter}",
                    "index": unit_counter,
                    "title": f"第 {unit_counter} 单元 · {titles}",
                    "lessons": lessons,
                }
            )
        level_done = sum(1 for unit in units for lesson in unit["lessons"] if lesson["completed"])
        level_total = sum(len(unit["lessons"]) for unit in units)
        levels.append(
            {
                "code": code,
                "name": level_meta["name"],
                "description": level_meta["description"],
                "units": units,
                "completed": level_done,
                "total": level_total,
                "percent": round(level_done * 100 / level_total) if level_total else 0,
            }
        )
    return {
        "language": language,
        "language_name": LANGUAGES[language]["name"],
        "native_name": LANGUAGES[language]["native_name"],
        "speech": LANGUAGES[language]["speech"],
        "levels": levels,
        "overall": {
            "completed": overall_done,
            "total": overall_total,
            "percent": round(overall_done * 100 / overall_total) if overall_total else 0,
        },
    }


def _sample(rng: random.Random, pool: List[str], count: int, exclude: str) -> List[str]:
    candidates = [item for item in pool if item and item != exclude]
    unique = list(dict.fromkeys(candidates))
    rng.shuffle(unique)
    return unique[:count]


def build_exercises(language: str, theme: str) -> dict:
    """Generate deterministic exercises for a lesson."""
    rng = random.Random(f"{language}:{theme}")
    words = WORDS[language][theme]
    lang_name = LANGUAGES[language]["name"]
    all_words = [word for t in THEMES for word in WORDS[language][t]]

    vocab_questions = []
    for text, _reading, meaning in words[:3]:
        distractors = _sample(rng, [item[0] for item in all_words], 3, text)
        options = [text] + distractors
        rng.shuffle(options)
        vocab_questions.append(
            {
                "type": "vocab",
                "prompt": f"「{meaning}」的{lang_name}说法是？",
                "options": options,
                "answer": options.index(text),
            }
        )

    all_sentences = [sentence for t in THEMES for sentence in SENTENCES[language][t]]
    grammar_questions = []
    for text, translation in SENTENCES[language][theme]:
        distractors = _sample(rng, [item[0] for item in all_sentences], 3, text)
        options = [text] + distractors
        rng.shuffle(options)
        grammar_questions.append(
            {
                "type": "grammar",
                "prompt": f"「{translation}」的{lang_name}表达是？",
                "options": options,
                "answer": options.index(text),
            }
        )

    listening_questions = []
    for text, translation in SENTENCES[language][theme]:
        distractors = _sample(rng, [item[1] for item in all_sentences], 3, translation)
        options = [translation] + distractors
        rng.shuffle(options)
        listening_questions.append(
            {
                "type": "listening",
                "prompt": "听录音，选出正确的中文意思",
                "audio": text,
                "options": options,
                "answer": options.index(translation),
            }
        )

    first_sentence = SENTENCES[language][theme][0]
    return {
        "vocab": vocab_questions,
        "grammar": grammar_questions,
        "listening": listening_questions,
        "speaking": {
            "sentence": first_sentence[0],
            "translation": first_sentence[1],
        },
    }


def get_lesson(language: str, theme: str) -> dict:
    """Return the full lesson payload."""
    if language not in LANGUAGES or theme not in THEMES:
        raise KeyError("lesson not found")
    code = level_of(language, theme)
    vocab = [
        {"text": text, "reading": reading, "meaning": meaning}
        for text, reading, meaning in WORDS[language][theme]
    ]
    return {
        "id": lesson_id(language, theme),
        "language": language,
        "language_name": LANGUAGES[language]["name"],
        "native_name": LANGUAGES[language]["native_name"],
        "speech": LANGUAGES[language]["speech"],
        "level": code,
        "level_name": level_name(language, code),
        "title": NATIVE_TITLES[language][theme],
        "title_zh": THEMES[theme]["title"],
        "theme": theme,
        "description": THEMES[theme]["description"],
        "vocab": vocab,
        "grammar": {
            **GRAMMAR[language][theme],
            "examples": [{"text": text, "translation": tr} for text, tr in SENTENCES[language][theme]],
        },
        "exercises": build_exercises(language, theme),
        "xp_reward": 30,
    }


def build_placement(language: str) -> List[dict]:
    """Create a 5-question placement quiz spanning all levels."""
    if language not in LANGUAGES:
        return []
    rng = random.Random(f"placement:{language}")
    pairs = ordered_themes(language)
    picks: List[Tuple[str, str]] = []
    per_level: Dict[str, List[Tuple[str, str]]] = {}
    for code, theme in pairs:
        per_level.setdefault(code, []).append((code, theme))
    for code in LEVEL_PLAN[language]:
        options = per_level[code[0]]
        picks.append(options[len(picks) % len(options)])
    while len(picks) < 5:
        picks.append(pairs[len(picks) % len(pairs)])

    questions = []
    all_words = [word for t in THEMES for word in WORDS[language][t]]
    lang_name = LANGUAGES[language]["name"]
    for _code, theme in picks[:5]:
        text, _reading, meaning = WORDS[language][theme][len(questions) % 5]
        distractors = _sample(rng, [item[0] for item in all_words], 3, text)
        options = [text] + distractors
        rng.shuffle(options)
        questions.append(
            {
                "prompt": f"「{meaning}」的{lang_name}说法是？",
                "options": options,
                "answer": options.index(text),
            }
        )
    return questions


def level_from_placement(language: str, correct: int) -> str:
    """Map a placement score to a starting level."""
    codes = [code for code, _ in LEVEL_PLAN[language]]
    if correct <= 1:
        return codes[0]
    if correct <= 3:
        return codes[min(1, len(codes) - 1)]
    return codes[min(2, len(codes) - 1)]
