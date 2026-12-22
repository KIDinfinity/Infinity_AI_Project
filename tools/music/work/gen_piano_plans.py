"""Generate plan_piano: 18-week x 5-day piano plan for 诀别书 (3-week fundamentals + 15-week piece).

Reads tools/music/work/structure.json (106 measures, right_hand/left_hand notes) and emits:
  plan/plan_piano/{README.md,TARGET.md,GENERATED_WITH.md,
    phase_00..03/{README.md, week_NN/{README.md,TASKS.md, dayNN_DATE/PLAN.md}}}
Each 曲目日 PLAN.md embeds the day's measure note list and a
「本段运用的基本功」 block linking back to the fundamental day it reuses.
"""
import json
import os
from datetime import date, timedelta

# ---------------------------------------------------------------- constants
WORK = "/Users/infinity/Documents/a_future/tools/music/work"
OUT = "/Users/infinity/Documents/a_future/plan/plan_piano"
STRUCT_FILE = os.path.join(WORK, "structure.json")
MAP_FILE = os.path.join(WORK, "piano_day_measure_map.json")  # 新文件名，勿与旧 day_measure_map.json 混

START = date(2026, 12, 23)
N_WEEKS = 18


# ---------------------------------------------------------------- calendar
def build_calendar():
    """18 weeks x 5 consecutive days, starting 2026-12-23 (周三)."""
    cal = []
    for w in range(1, N_WEEKS + 1):
        days = [(START + timedelta(days=(w - 1) * 5 + i)).isoformat()
                for i in range(5)]
        cal.append(dict(week=w, days=days))
    return cal


CAL = build_calendar()


def week_of(dayno):
    return (dayno - 1) // 5 + 1


# 阶段映射：W1-3 基本功(0)、W4-8 右手(1)、W9-13 双手(2)、W14-18 提速表现(3)。
PHASE_OF = {w: (0 if w <= 3 else 1 if w <= 8 else 2 if w <= 13 else 3)
            for w in range(1, N_WEEKS + 1)}


PHASE_TITLE = {
    0: 'Phase 0 · 基本功（W1-3）',
    1: 'Phase 1 · 右手旋律（W4-8）',
    2: 'Phase 2 · 双手合奏（W9-13）',
    3: 'Phase 3 · 提速与表现（W14-18）',
}

# 里程碑（4 个关键节点，week -> (id, text)）
MILESTONE = {
    8:  ('M1', '右手完整演奏全曲'),
    13: ('M2', '双手慢速合奏全曲'),
    16: ('M3', '原速完整演奏全曲'),
    18: ('M4', '最终成品录制 + 复盘'),
}


def milestone_for(week):
    """任意周 -> 其正在奔赴的最近里程碑 (id, text)。"""
    for w in sorted(MILESTONE):
        if week <= w:
            return MILESTONE[w]
    return MILESTONE[max(MILESTONE)]


META = dict(title='诀别书', composer='未命名', kind='钢琴独奏',
            source='tools/music/work/structure.json')


# ---------------------------------------------------------------- fundamentals
# Phase 0 基本功 15 天（W1-3），按顺序；slug 用于曲目日反查跳转。
STRUCT = json.load(open(STRUCT_FILE))['measures']  # 106 小节，1-based index


def measure(m):
    """1-based 小节号 -> 该小节 dict（含 right_hand/left_hand），越界返回 None。"""
    if 1 <= m <= len(STRUCT):
        return STRUCT[m - 1]
    return None


FUNDAMENTALS = [
    dict(slug='fund-posture', title='坐姿与手型', tag='posture'),
    dict(slug='fund-keyboard', title='键盘定位与中央C', tag='keyboard'),
    dict(slug='fund-staff', title='五线谱识谱', tag='staff'),
    dict(slug='fund-notevalue', title='音符时值与节拍器', tag='notevalue'),
    dict(slug='fund-fivefinger', title='五指位与指法', tag='fivefinger'),
    dict(slug='fund-scale', title='C大调音阶', tag='scale'),
    dict(slug='fund-hanon', title='哈农基础', tag='hanon'),
    dict(slug='fund-triad', title='三和弦', tag='triad'),
    dict(slug='fund-broken', title='分解和弦', tag='broken'),
    dict(slug='fund-arpeggio', title='琶音', tag='arpeggio'),
    dict(slug='fund-dotted', title='附点节奏', tag='dotted'),
    dict(slug='fund-pedal', title='延音踏板', tag='pedal'),
    dict(slug='fund-handstogether', title='双手协调', tag='handstogether'),
    dict(slug='fund-dynamics', title='力度控制', tag='dynamics'),
    dict(slug='fund-phrasing', title='乐句与呼吸', tag='phrasing'),
]

FUND_INDEX = {}
for _i, _f in enumerate(FUNDAMENTALS):
    _f['week'] = _i // 5 + 1
    _f['dayno'] = _i + 1
    _f['dayidx'] = _i % 5 + 1
    FUND_INDEX[_f['slug']] = _f

TAG_TO_SLUG = {_f['tag']: _f['slug'] for _f in FUNDAMENTALS}


# ---------------------------------------------------------------- technique lib
# 15 基本功 tag + 7 曲目 tag = 22 项
TECH = {
    'posture': dict(
        title='坐姿与手型',
        check=['坐椅高度使前臂与键盘基本平行、手腕不下塌不上翘',
               '手指自然弯曲呈拱形，指尖触键，掌关节支撑',
               '坐姿 3 分钟不疲劳、不耸肩'],
        tips=['坐琴凳前半，背挺直不贴靠背', '手腕放松、手指独立起落', '指尖立住，不用指腹塌着弹'],
        steps=['调好琴凳高度，检查前臂/手腕/手型', '单指慢速下键（每指各 4 遍），感受掌关节支撑', '五指齐放 C-D-E-F-G，逐指抬起落下'],
        traps=['手腕塌陷/过高', '指尖不立、指腹触键', '耸肩、身体前倾贴键盘'],
        keep='每天 5 分钟温手型 + 单指下键各 4 遍'),
    'keyboard': dict(
        title='键盘定位与中央C',
        check=['不看键盘，手能直接摸到中央 C 与各组 C',
               '能说出中央 C 左右各键名', '盲找 C/D/E/F/G 各 3 遍无错'],
        tips=['中央 C 在键盘正中间偏左一点', '黑键成组：两黑一组左边是 C', '用黑键定位白键'],
        steps=['找到中央 C，认识两黑/三黑键组', '逐个认 C-D-E-F-G 在键盘上的位置', '闭眼盲找 C/D/E/F/G'],
        traps=['依赖看手找键', '混淆两黑与三黑组', '不知道中央 C 位置'],
        keep='盲找 C-G 各 3 遍'),
    'staff': dict(
        title='五线谱识谱',
        check=['高音谱/低音谱各音名 3 秒内说出',
               '能认出谱上 5 个连续音并对应到键盘', '不看提示唱出音名'],
        tips=['高音谱：下加一线是 C5（中央 C）', '低音谱：上加一线是 C4（中央 C）', '记线间规律（FACE/EGBDF）'],
        steps=['复习高音谱线间音', '复习低音谱线间音', '随机认谱卡，逐音说出音名并找到键位'],
        traps=['高低音谱记混', '只认线不认间', '认音慢导致弹奏卡顿'],
        keep='认谱卡 10 张，每个 3 秒内'),
    'notevalue': dict(
        title='音符时值与节拍器',
        check=['4/4 拍下，全/二分/四分/八分/十六分各打准',
               '挂节拍器 60bpm 稳定数拍', '能边数拍边弹简单节奏'],
        tips=['四分=1 拍，八分=半拍，十六分=1/4 拍', '先唱拍再弹', '节拍器音对准每个正拍'],
        steps=['认识各时值符号', '用节拍器 60bpm 数拍', '单手弹 C 音按不同时值（全/二/四/八/十六分）'],
        traps=['时值算错（附点/连音）', '抢拍或拖拍', '不挂节拍器凭感觉'],
        keep='60bpm 各时值各 4 拍'),
    'fivefinger': dict(
        title='五指位与指法',
        check=['C-D-E-F-G 上下行各 3 遍无错（60bpm）',
               '指法固定、不随意换指', '每个音清晰不糊'],
        tips=['慢就是快：先极慢把指法定死', '每个音听清、不糊', '1 指到 5 指各管一个音'],
        steps=['右手 1-5 指放 C-D-E-F-G，逐音弹上下行', '节拍器 60bpm，上下行各 3 遍', '闭眼/不看键盘默弹一遍'],
        traps=['手腕塌陷', '求快导致音糊', '指法每次不固定'],
        keep='每天 5 分钟五指位上下行'),
    'scale': dict(
        title='C大调音阶',
        check=['C 大调一个八度上下行各 3 遍无错',
               '穿指/跨指（1-3-1）顺滑', '左右手分别弹稳'],
        tips=['穿指用 1 指从 3 指下方穿过', '先分手再合手', '音阶是曲目跑动的底子'],
        steps=['右手 C 大调上行（1-2-3-1-2-3-4-5）', '右手下行（5-4-3-2-1-3-2-1）', '左手同法，再合手'],
        traps=['穿指僵硬卡顿', '下行跨指错', '只练上行不练下行'],
        keep='C 大调上下行各 3 遍'),
    'hanon': dict(
        title='哈农基础',
        check=['哈农第 1 条慢速（60bpm）连续 4 小节无错',
               '手指独立、力度均匀', '手腕放松'],
        tips=['哈农是手指独立性训练', '逐指均匀，不追求速度', '每个音颗粒清晰'],
        steps=['认识哈农第 1 条（1-2-3-4-5 指型）', '右手慢速逐音弹 4 小节', '左手同法再合手'],
        traps=['追求速度牺牲均匀', '手腕僵硬', '只看右手忽略左手'],
        keep='哈农第 1 条 60bpm 各 2 遍'),
    'triad': dict(
        title='三和弦',
        check=['C/F/G 大三和弦原位柱式各 3 遍无错',
               '和弦音齐、不散', '能说出根三五花音'],
        tips=['大三和弦=根音+大三度+纯五度', '柱式和弦三音同时下键', '先认音再弹'],
        steps=['认 C 大三和弦（C-E-G）', '认 F、G 大三和弦', '柱式弹 C-F-G 各 3 遍'],
        traps=['和弦音不齐（先后下键）', '按错音（大三度算成小三度）', '手腕压死'],
        keep='C/F/G 柱式和弦各 3 遍'),
    'broken': dict(
        title='分解和弦',
        check=['C/F/G 分解和弦（根-三-五-三）各 3 遍无错',
               '每个音清晰、力度均匀', '按满时值不提前松'],
        tips=['分解=和弦音逐个弹', '先弹根音再逐音上', '保持指型'],
        steps=['认 C 分解和弦（C-E-G-E）', '认 F、G 分解和弦', '慢速弹各 3 遍'],
        traps=['碰响邻键', '漏弹/抢拍', '按松太早断音'],
        keep='C/F/G 分解各 3 遍'),
    'arpeggio': dict(
        title='琶音',
        check=['C 大调琶音（C-E-G-C）上下行各 3 遍无错',
               '跨指/穿指顺滑', '力度均匀'],
        tips=['琶音=和弦音快速上行/下行', '慢练把指法定死', '手腕带动不僵硬'],
        steps=['右手 C 琶音上行（1-2-3-5）', '右手琶音下行', '左手同法再合手'],
        traps=['跨指僵硬', '音糊', '只求快不准确'],
        keep='C 琶音上下行各 3 遍'),
    'dotted': dict(
        title='附点节奏',
        check=['附点四分+八分、附点八分+十六分各打准',
               '挂节拍器 60bpm 稳定', '长短对比清晰'],
        tips=['附点=原时值×1.5', '先唱「长-短」再弹', '短音紧接着下一拍'],
        steps=['认附点四分（1.5 拍）+八分（0.5 拍）', '认附点八分（0.75 拍）+十六分（0.25 拍）', '拍手唱节奏再上琴'],
        traps=['附点算错时值', '短音抢拍', '长短不分'],
        keep='附点节奏型拍手 8 遍'),
    'pedal': dict(
        title='延音踏板',
        check=['踏板踩/放干净，换和弦处换踏板无粘连',
               '音不断不糊', '脚跟支地、脚掌控制'],
        tips=['脚跟贴地，用脚掌前端踩', '换和弦时「先放后踩」', '踏板是润色，不掩盖错音'],
        steps=['脚位固定，感受踩/放', '每小节踩一次踏板', '换和弦处练习「放-踩」'],
        traps=['踏板粘连导致音糊', '全程踩死', '用踏板掩盖指法问题'],
        keep='踏板换踩 4 小节循环'),
    'handstogether': dict(
        title='双手协调',
        check=['双手合慢速（40bpm）不断不错',
               '左右手节奏对齐', '单手分开都熟练后再合'],
        tips=['先分手各熟 3 遍再合', '合手时数拍对齐', '极慢速起步'],
        steps=['分手各慢练 3 遍', '两小节一合，对齐正拍', '整段极慢合'],
        traps=['没分手熟就硬合', '合手速度乱', '左右手抢拍'],
        keep='当天段落极慢合 3 遍'),
    'dynamics': dict(
        title='力度控制',
        check=['同一音能弹出 p/mp/mf/f 四种力度',
               '渐强渐弱自然', '力度变化不影响节奏'],
        tips=['力度来自手指/手腕下沉，不是砸键', '渐强逐音加力', '弱音也要清晰'],
        steps=['单音练 p→f 渐强', '单音练 f→p 渐弱', '段落里按标记弹强弱'],
        traps=['用力过猛砸键', '弱音虚掉', '强音节奏乱'],
        keep='渐强渐弱各 4 遍'),
    'phrasing': dict(
        title='乐句与呼吸',
        check=['能听出乐句起止，句尾自然收',
               '句与句之间有呼吸（抬手）', '旋律有起伏不机械'],
        tips=['把旋律当句子唱出来', '句尾弱收/抬手呼吸', '长句一口气、短句短促'],
        steps=['唱一遍旋律找乐句', '标出乐句起止', '带呼吸慢弹，句尾收好'],
        traps=['平铺直叙无起伏', '句尾收不住', '没有呼吸点'],
        keep='当天旋律带呼吸弹 2 遍'),

    # ---- 曲目 tag ----
    'rh-melody': dict(
        title='右手旋律',
        check=['本段右手慢速连续 3 遍无错音错拍',
               '指法已用铅笔标注并固定', '能默弹一遍（背谱）'],
        tips=['先读谱标音名指法再弹', '2 小节一循环，不贪多'],
        steps=['只读谱：标音名与指法', '右手慢练（50-60bpm），错就停', '连弹 3 遍无错', '关节拍器默弹一遍'],
        traps=['贪快上原速', '跳进音程弹错', '指法不固定'],
        keep='右手主线是全曲根基'),
    'lh-accomp': dict(
        title='左手伴奏',
        check=['本段左手慢速连续 3 遍无错',
               '和弦/分解型指法固定', '力度均匀不盖过旋律'],
        tips=['左手是伴奏底子，别抢右手的戏', '先认和弦再认分解型', '慢练对齐'],
        steps=['认左手和弦/分解型', '左手慢练（50-60bpm）', '连弹 3 遍无错'],
        traps=['左手用力过猛', '分解型指法乱', '只看右手忽略左手'],
        keep='左手伴奏型 3 遍无错'),
    'both-hands': dict(
        title='双手合奏',
        check=['本段双手极慢合（40bpm）不断不错',
               '左右手对齐正拍', '单手熟练后才合'],
        tips=['先分手熟再合', '极慢起步，对齐正拍', '卡点处单独练'],
        steps=['分手各慢练 3 遍', '两小节一合', '整段极慢合 3 遍'],
        traps=['没分手熟就硬合', '合手速度乱', '卡点处混过去'],
        keep='本段极慢合 3 遍无错'),
    'assemble': dict(
        title='全曲串联',
        check=['当日几段能不停顿串起来，节奏连续',
               '接缝处不断拍', '无明显错误'],
        tips=['先逐段弹熟再两段拼接', '接缝处单独练', '保持节拍器不变速'],
        steps=['逐段慢速各 2 遍', '接缝处单独 5 遍', '整段连续弹，记录卡点'],
        traps=['接缝断拍/犹豫', '前后速度不一', '只练各段不练拼接'],
        keep='最卡接缝 5 遍 + 整段 1 遍'),
    'speed': dict(
        title='提速',
        check=['目标速度下当日段落完整弹下、节奏稳',
               '音准干净', '记录稳定速度'],
        tips=['每次提速 5-8bpm，稳了再提', '节拍器锁死节奏', '快音仍要干净'],
        steps=['从上次稳定速度热身 1 遍', '+5bpm 弹 2 遍，无错再提', '记当日最高稳定速度'],
        traps=['一次提太快', '快了杂音/抢拍', '忘记记录'],
        keep='稳定速度 + 一次 +5bpm 尝试'),
    'record': dict(
        title='录音自检',
        check=['完整录音 1 遍，回放听出错点并列出清单',
               '错误点写进完成记录', '能客观自评'],
        tips=['录音前完整弹 1 遍热手', '回放逐段找错音/错节奏', '把错点写下来'],
        steps=['完整弹并录音', '回放逐段标记错误', '列明日 2-3 处重点'],
        traps=['只录不听', '录一次不满意就放弃', '错点不记录下次重犯'],
        keep='完整录音 1 遍 + 错误清单'),
    'express': dict(
        title='表现力',
        check=['力度/踏板/呼吸按标记处理',
               '旋律有起伏不机械', '能打动自己'],
        tips=['先练熟再谈表现', '强弱对比明显', '踏板润色不糊'],
        steps=['标出强弱与呼吸点', '分段带表现弹', '整段带表现慢弹'],
        traps=['只求快没感情', '力度对比不够', '踏板滥用'],
        keep='本段带表现力弹 2 遍'),
}

# 曲目 tag 默认映射（值 = FUNDAMENTALS 的 tag 字段）
TAG_FUNDS = {
    'rh-melody':   ['staff', 'notevalue', 'fivefinger', 'phrasing'],
    'lh-accomp':   ['triad', 'broken', 'handstogether'],
    'both-hands':  ['handstogether', 'fivefinger', 'pedal'],
    'assemble':    ['phrasing', 'handstogether'],
    'speed':       ['fivefinger', 'scale', 'dotted'],
    'record':      ['dynamics', 'phrasing', 'pedal'],
    'express':     ['dynamics', 'phrasing', 'pedal'],
}


def pitch_label(pitch):
    """'B-3' -> 'B♭3'，'#' -> '♯'，其余原样返回。"""
    return pitch.replace('-', '♭').replace('#', '♯')


def section_techs(hand, a, b, tag):
    """曲目日：TAG_FUNDS 默认映射 + 自动检测（附点/十六分/和弦），返回 [(中文标签, slug)]。"""
    slugs = []
    for t in TAG_FUNDS.get(tag, []):
        slugs.append(TAG_TO_SLUG.get(t, t))
    if hand != 0:
        for m in range(a, b + 1):
            meas = measure(m)
            if not meas:
                continue
            for n in meas.get('right_hand', []) + meas.get('left_hand', []):
                d = n['duration']
                if d in (0.75, 1.5):
                    slugs.append('fund-dotted')
                if d == 0.25:
                    slugs.append('fund-fivefinger')
            if len(meas.get('left_hand', [])) >= 3:
                slugs.append('fund-triad')
                slugs.append('fund-broken')
    seen = []
    for s in slugs:
        if s not in seen:
            seen.append(s)
    return [(FUND_INDEX[s]['title'], s) for s in seen]


def slug_link(slug):
    """返回 slug 对应基本功天 PLAN.md 相对当前 day 目录的跳转路径。"""
    f = FUND_INDEX[slug]
    fund_date = CAL[f['week'] - 1]['days'][f['dayidx'] - 1]
    return (f'../../../phase_00/week_{f["week"]:02d}/'
            f'day{f["dayno"]:02d}_{fund_date}/PLAN.md')


# ---------------------------------------------------------------- day map
def seg(hand, a, b, title, tag):
    """片段：hand ∈ {0,'rh','lh','both'}；a/b 为 1-based 小节区间（基本功日 a=b=0）。"""
    return dict(hand=hand, a=a, b=b, title=title, tag=tag)


DAYMAP = {}
# Phase 0（W1-3）：15 个基本功日，程序化展开
for _w in (1, 2, 3):
    DAYMAP[_w] = [seg(0, 0, 0, _f['title'], _f['tag'])
                  for _f in FUNDAMENTALS[(_w - 1) * 5:_w * 5]]
# Phase 1（W4-8）：右手旋律
DAYMAP[4] = [
    seg('rh', 1, 8, '第1页 1-2行 右手慢练', 'rh-melody'),
    seg('rh', 9, 16, '第1页 3-4行 右手慢练', 'rh-melody'),
    seg('rh', 17, 24, '第1页 5-6行 右手慢练', 'rh-melody'),
    seg('rh', 25, 31, '第1页 7-8行 右手慢练', 'rh-melody'),
    seg('rh', 1, 31, '第1页 全页右手串联', 'assemble'),
]
DAYMAP[5] = [
    seg('rh', 32, 39, '第2页 1-2行 右手慢练', 'rh-melody'),
    seg('rh', 40, 47, '第2页 3-4行 右手慢练', 'rh-melody'),
    seg('rh', 48, 55, '第2页 全页右手串联', 'assemble'),
    seg('rh', 56, 63, '第3页 1-2行 右手慢练', 'rh-melody'),
    seg('rh', 64, 79, '第3页 3-4行 右手慢练', 'rh-melody'),
]
DAYMAP[6] = [
    seg('rh', 80, 91, '第4页 1-3行 右手慢练', 'rh-melody'),
    seg('rh', 92, 99, '第4页 全页右手串联', 'assemble'),
    seg('rh', 100, 106, '第5页 右手慢练', 'rh-melody'),
    seg('rh', 1, 79, '第1-3页 右手串联', 'assemble'),
    seg('rh', 80, 106, '第4-5页 右手串联', 'assemble'),
]
DAYMAP[7] = [
    seg('rh', 1, 55, '右手分段复习 1-2页', 'assemble'),
    seg('rh', 56, 106, '右手分段复习 3-5页', 'assemble'),
    seg('rh', 1, 106, '全曲右手慢速串联', 'assemble'),
    seg('rh', 1, 106, '卡点专项慢练', 'rh-melody'),
    seg('rh', 1, 106, '全曲右手完整串联', 'assemble'),
]
DAYMAP[8] = [
    seg('rh', 1, 106, '右手难点打磨', 'rh-melody'),
    seg('rh', 1, 106, '全曲右手慢速', 'assemble'),
    seg('rh', 1, 106, '全曲右手中速', 'speed'),
    seg('rh', 1, 106, 'M1验收：右手全曲演奏', 'assemble'),
    seg('rh', 1, 106, 'M1录音 + 复盘', 'record'),
]
# Phase 2（W9-13）：左手伴奏 + 双手合奏
DAYMAP[9] = [
    seg('lh', 1, 31, '左手伴奏型 第1页', 'lh-accomp'),
    seg('lh', 32, 55, '左手伴奏型 第2页', 'lh-accomp'),
    seg('both', 1, 16, '第1页 1-2行 双手极慢合', 'both-hands'),
    seg('both', 17, 31, '第1页 3-4行 双手极慢合', 'both-hands'),
    seg('both', 1, 31, '第1页 双手慢速串联', 'both-hands'),
]
DAYMAP[10] = [
    seg('both', 32, 39, '第2页 1-2行 双手极慢合', 'both-hands'),
    seg('both', 40, 47, '第2页 3-4行 双手极慢合', 'both-hands'),
    seg('both', 48, 55, '第2页 全页双手串联', 'both-hands'),
    seg('both', 56, 63, '第3页 1-2行 双手极慢合', 'both-hands'),
    seg('both', 64, 79, '第3页 3-4行 双手极慢合', 'both-hands'),
]
DAYMAP[11] = [
    seg('both', 80, 91, '第4页 1-3行 双手极慢合', 'both-hands'),
    seg('both', 92, 99, '第4页 全页双手串联', 'both-hands'),
    seg('both', 100, 106, '第5页 双手极慢合', 'both-hands'),
    seg('both', 1, 55, '第1-2页 双手串联', 'assemble'),
    seg('both', 56, 106, '第3-5页 双手串联', 'assemble'),
]
DAYMAP[12] = [
    seg('both', 1, 55, '双手慢速 前半', 'assemble'),
    seg('both', 56, 106, '双手慢速 后半', 'assemble'),
    seg('both', 1, 106, '全曲双手慢速串联', 'assemble'),
    seg('both', 1, 106, '卡点专项慢练', 'both-hands'),
    seg('both', 1, 106, '全曲双手完整串联', 'assemble'),
]
DAYMAP[13] = [
    seg('both', 1, 106, '双手难点打磨', 'both-hands'),
    seg('both', 1, 106, '全曲双手慢速', 'assemble'),
    seg('both', 1, 106, '全曲双手中速', 'speed'),
    seg('both', 1, 106, 'M2验收：双手慢速全曲', 'assemble'),
    seg('both', 1, 106, 'M2录音 + 复盘', 'record'),
]
# Phase 3（W14-18）：提速与表现
DAYMAP[14] = [
    seg('both', 1, 31, '第1页 提速', 'speed'),
    seg('both', 32, 55, '第2页 提速', 'speed'),
    seg('both', 56, 79, '第3页 提速', 'speed'),
    seg('both', 80, 99, '第4页 提速', 'speed'),
    seg('both', 100, 106, '第5页 提速', 'speed'),
]
DAYMAP[15] = [
    seg('both', 1, 55, '前半 原速', 'speed'),
    seg('both', 56, 106, '后半 原速', 'speed'),
    seg('both', 1, 106, '全曲 80% 原速串联', 'assemble'),
    seg('both', 1, 106, '难点段 原速打磨', 'speed'),
    seg('both', 1, 106, '全曲原速串联', 'assemble'),
]
DAYMAP[16] = [
    seg('both', 1, 106, '全曲原速慢校', 'speed'),
    seg('both', 1, 106, '全曲原速完整', 'assemble'),
    seg('both', 1, 106, '力度细节打磨', 'express'),
    seg('both', 1, 106, 'M3验收：原速全曲', 'assemble'),
    seg('both', 1, 106, 'M3录音 + 复盘', 'record'),
]
DAYMAP[17] = [
    seg('both', 1, 55, '强弱 前半', 'express'),
    seg('both', 56, 106, '强弱 后半', 'express'),
    seg('both', 1, 106, '踏板 全曲', 'express'),
    seg('both', 1, 106, '全曲带表现力演奏', 'express'),
    seg('both', 1, 106, '录音自评', 'record'),
]
DAYMAP[18] = [
    seg('both', 1, 106, '精练 + 细节打磨', 'express'),
    seg('both', 1, 106, '模拟演奏 ×3 遍', 'assemble'),
    seg('both', 1, 106, '薄弱环节专项补强', 'express'),
    seg('both', 1, 106, '试录 + 听回放调整', 'record'),
    seg('both', 1, 106, 'M4验收：正式录制 + 复盘', 'record'),
]

# 扁平化 DAYS（真实内容）
DAYS = []
for _w in range(1, N_WEEKS + 1):
    for _i, _d in enumerate(DAYMAP[_w]):
        _dayno = (_w - 1) * 5 + _i + 1
        DAYS.append(dict(dayno=_dayno, week=_w, phase=PHASE_OF[_w],
                         date=CAL[_w - 1]['days'][_i], **_d))


# ---------------------------------------------------------------- render
def measure_label(day):
    if day['hand'] == 0:
        return '基本功'
    a, b = day['a'], day['b']
    return f'第 {a}-{b} 小节' if a != b else f'第 {a} 小节'


def practice_detail(a, b):
    """本日精练清单：逐小节音名（右手｜左手）。超 6 小节时只列首尾并提示其余见谱。"""
    lines = []
    span = b - a + 1
    show = list(range(a, b + 1)) if span <= 6 else [a, a + 1, a + 2, b]
    for m in show:
        meas = measure(m)
        if not meas:
            lines.append(f'- m{m}：(休止)')
            continue
        rh = '·'.join(pitch_label(n['pitch']) for n in meas.get('right_hand', []))
        lh = '·'.join(pitch_label(n['pitch']) for n in meas.get('left_hand', []))
        if rh and lh:
            lines.append(f'- m{m}：右手 {rh} ｜ 左手 {lh}')
        elif rh:
            lines.append(f'- m{m}：右手 {rh}')
        elif lh:
            lines.append(f'- m{m}：左手 {lh}')
        else:
            lines.append(f'- m{m}：(休止)')
    if span > 6:
        lines.append(f'- （其余 m{a + 3}-{b - 1} 见谱，逐小节同法认音）')
    return '\n'.join(lines)


def render_plan(day, prev_day, next_day):
    tech = TECH[day['tag']]
    mk_id, mk_text = milestone_for(day['week'])
    mk = f'{mk_id} — {mk_text}'

    if day['hand'] == 0:
        mlabel = '基本功'
        trname = '基本功'
        gain = f'「{day["title"]}」这项基本功被拿下，成为后续弹奏的底子'
        link = '为后续曲目打地基：姿势/手型/识谱/节奏/手指独立性是弹任何段落的前提'
        detail_block = ''
        tech_block = ''
        sheet_section = ''
    else:
        mlabel = measure_label(day)
        trname = {'rh': '右手', 'lh': '左手', 'both': '双手'}[day['hand']]
        gain = f'{trname} 的 {mlabel} 被拿下'
        link = '本段是全曲必须啃下的一块，不解决它后续合奏会在这里卡壳'
        detail_block = (f'### 本日精练清单（具体到音）\n\n'
                        f'{practice_detail(day["a"], day["b"])}\n\n')
        st = section_techs(day['hand'], day['a'], day['b'], day['tag'])
        if st:
            _lines = '\n'.join(f'- {_l} → [去复习：{_l}]({slug_link(_s)})'
                               for _l, _s in st)
            tech_block = f'### 本段运用的基本功（先回基本功复习再弹）\n\n{_lines}\n\n'
        sheet_section = (f'## 9. 本日谱子（{mlabel}）\n\n'
                         f'- sheet/sheet.musicxml（第 {day["a"]}-{day["b"]} 小节）\n'
                         f'- sheet/sheet.mid\n')

    prev_line = (f'- 已有：前一天的完成项（{prev_day["title"]}）'
                 if prev_day else '- 已有：计划开始日，无前置')
    next_line = (f'- 明日重点：{next_day["title"]}'
                 if next_day else '- 明日重点：复盘收尾')

    checks = '\n'.join(f'- [ ] {c}' for c in tech['check'])
    tips = '\n'.join(f'- {c}' for c in tech['tips'])
    steps = '\n'.join(f'- {c}' for c in tech['steps'])
    traps = '\n'.join(f'- {c}' for c in tech['traps'])

    return f'''# Day {day['dayno']:02d} · {day['date']} · Week {day['week']:02d} · {day['title']}

## 0. 今天只做一件事

聚焦「{day['title']}」：练 {mlabel}，达成下面的验收勾选项。

## 1. 资产锚点（今天与最终目标的关系）

- 里程碑：{mk}
- 今天练完，「最终目标（完整演奏《诀别书》并录制成品）」多了什么：{gain}。
- 练的东西 → 最终目标的关系：{link}。

## 2. 起点（前置确认）

{prev_line}
{next_line}
- 需确认：昨天的难点是否解决；今日 {mlabel} 的音名/指法是否已在谱上标好。

## 3. 验收对齐（今天做完要能勾掉）

{checks}

## 4. 时间块（≤ 60 分钟）

| 时间 | 优先级 | 内容 |
| --- | --- | --- |
| 0–5 min | P0 | 热身：手腕/手指放松 + 五指位慢弹 |
| 5–40 min | P0 | 主练：{day['title']}（{mlabel}） |
| 40–50 min | P0 | 复习：前一天/上一段已学内容，保持手感 |
| 50–60 min | P1 | 总结：写完成记录 + 标注明日重点 |

时间不足时最低保留：{tech['keep']}。

## 5. 今日练习要点（只练完成今天目标必须的）

{tips}

{detail_block}{tech_block}## 6. 执行步骤

### Step 1 · 热身（5 min）
{tech['steps'][0]}

### Step 2 · 主练（35 min）
{tech['steps'][1]}；{tech['steps'][2]}

### Step 3 · 复习 + 总结（20 min）
复习前一天/上一段已学内容各 1 遍，写完成记录。

## 7. 易错点 / 常见坑

{traps}

## 8. 时间不够时（最小保留）

{tech['keep']}。

{sheet_section}## 10. 完成记录

- 实际用时：___ min
- 完成度：___%
- 最高稳定速度：___ bpm（提速期填写）
- 难点记录：
- 明日重点：
'''


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        f.write(content)


def main():
    os.makedirs(OUT, exist_ok=True)
    measure_map = {}
    for i, day in enumerate(DAYS):
        prev_day = DAYS[i - 1] if i > 0 else None
        next_day = DAYS[i + 1] if i < len(DAYS) - 1 else None
        p = (f'{OUT}/phase_{day["phase"]:02d}/week_{day["week"]:02d}/'
             f'day{day["dayno"]:02d}_{day["date"]}/PLAN.md')
        write(p, render_plan(day, prev_day, next_day))
        if day['hand'] != 0:
            measure_map[str(day['dayno'])] = [day['a'], day['b']]

    write(MAP_FILE, json.dumps(measure_map, ensure_ascii=False, indent=2) + '\n')
    print(f'generated {len(DAYS)} PLAN.md -> {OUT}')
    print(f'wrote {len(measure_map)} measure-map entries -> {MAP_FILE}')


if __name__ == '__main__':
    main()
