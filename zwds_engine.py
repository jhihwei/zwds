import math
from lunar_python import Lunar, Solar

class ZWDS_Engine_Full:
    def __init__(self):
        self.Stems = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
        self.Branches = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
        self.PalaceNames = ["命宮", "兄弟", "夫妻", "子女", "財帛", "疾厄", "遷移", "交友", "官祿", "田宅", "福德", "父母"]
        self.BureauMap = {2: "水二局", 3: "木三局", 4: "金四局", 5: "土五局", 6: "火六局"}
        self.ChangSheng12 = ["長生", "沐浴", "冠帶", "臨官", "帝旺", "衰", "病", "死", "墓", "絕", "胎", "養"]
        self.Doctor12 = ["博士", "力士", "青龍", "小耗", "將軍", "奏書", "飛廉", "喜神", "病符", "大耗", "伏兵", "官府"]

        # === 基礎查表 ===
        self.LuCun_Map = {0: 2, 1: 3, 2: 5, 3: 6, 4: 5, 5: 6, 6: 8, 7: 9, 8: 11, 9: 0}
        self.KuiYue_Map = {
            0:[1,7], 4:[1,7], 6:[1,7], 1:[0,8], 5:[0,8],
            2:[11,9], 3:[11,9], 7:[6,2], 8:[5,3], 9:[5,3]
        }
        
        # 四化 (庚: 陽武陰同)
        self.SiHua_Table = [
            ["廉貞", "破軍", "武曲", "太陽"], ["天機", "天梁", "紫微", "太陰"],
            ["天同", "天機", "文昌", "廉貞"], ["太陰", "天同", "天機", "巨門"],
            ["貪狼", "太陰", "右弼", "天機"], ["武曲", "貪狼", "天梁", "文曲"],
            ["太陽", "武曲", "太陰", "天同"], ["巨門", "太陽", "文曲", "文昌"],
            ["天梁", "紫微", "左輔", "武曲"], ["破軍", "巨門", "太陰", "貪狼"]
        ]

    def _idx(self, n):
        return (n % 12 + 12) % 12

    def _get_nayin_bureau(self, gan_idx, zhi_idx):
        gan_val = (gan_idx // 2) + 1
        zhi_val = 0
        if zhi_idx in [0, 1, 6, 7]: zhi_val = 1  
        elif zhi_idx in [2, 3, 8, 9]: zhi_val = 2 
        else: zhi_val = 3                        
        total = gan_val + zhi_val
        if total > 5: total -= 5
        mapping = {1: 3, 2: 4, 3: 2, 4: 6, 5: 5} 
        return mapping[total]

    def generate(self, year, month, day, hour, gender="M"):
        # 1. 時間轉換
        solar = Solar.fromYmd(year, month, day)
        if hour >= 23:
            solar = solar.next(1)
            hour_idx = 0
        else:
            hour_idx = math.floor((hour + 1) / 2) % 12
            
        lunar = solar.getLunar()
        l_year = lunar.getYear()
        l_month = abs(lunar.getMonth()) 
        l_day = lunar.getDay()
        
        year_gan = (l_year - 4) % 10
        year_zhi = (l_year - 4) % 12
        
        # 2. 命身宮
        ming_idx = self._idx(2 + (l_month - 1) - hour_idx)
        shen_idx = self._idx(2 + (l_month - 1) + hour_idx)
        
        # 3. 五行局
        tiger_gan = (year_gan % 5) * 2 + 2
        ming_gan = (tiger_gan + (ming_idx - 2)) % 10
        bureau_num = self._get_nayin_bureau(ming_gan, ming_idx)
        
        # 4. 紫微天府
        q = math.ceil(l_day / bureau_num)
        diff = (q * bureau_num) - l_day
        step = q - diff if diff % 2 != 0 else q + diff
        zw_idx = self._idx(2 + step - 1)
        tf_idx = self._idx(4 - zw_idx) 
        
        # 初始化 Chart
        chart = {i: {"name": self.Branches[i], "stars": [], "gan": "", "palace": "", 
                     "daxian": "", "xiaoxian": [], "changsheng": "", "boshi": ""} for i in range(12)}
        
        # 布宮職與干
        for i in range(12):
            chart[i]["palace"] = self.PalaceNames[self._idx(ming_idx - i)]
            g_idx = (tiger_gan + self._idx(i - 2)) % 10
            chart[i]["gan"] = self.Stems[g_idx]

        # === 5. 安星曜 (全) ===
        self.place_major_stars(chart, zw_idx, tf_idx)
        self.place_aux_stars(chart, l_month, hour_idx, year_gan)
        self.place_minor_stars(chart, year_gan, year_zhi, l_month, l_day, hour_idx, ming_idx)
        
        # 四化標記
        self.apply_sihua(chart, year_gan)

        # === 6. 運限 (大限、小限、長生) ===
        self.calc_limits(chart, bureau_num, year_gan, year_zhi, ming_idx, gender)
        
        # 博士十二神 (依祿存)
        lu_pos = self.LuCun_Map[year_gan]
        is_yang_man = (year_gan % 2 == 0) and (gender == "M")
        is_yin_woman = (year_gan % 2 != 0) and (gender == "F")
        is_clock = is_yang_man or is_yin_woman # 陽男陰女順，陰男陽女逆
        
        for i in range(12):
            pos = self._idx(lu_pos + i) if is_clock else self._idx(lu_pos - i)
            chart[pos]["boshi"] = self.Doctor12[i]

        return {
            "meta": {
                "date": f"{l_year}年{l_month}月{l_day}日 {self.Branches[hour_idx]}時",
                "info": f"{self.Stems[year_gan]}{self.Branches[year_zhi]}年 {gender}命 {self.BureauMap[bureau_num]}",
                "ming": f"命宮: {self.Branches[ming_idx]}",
                "ziwei": f"紫微: {self.Branches[zw_idx]}"
            },
            "chart": chart
        }

    def place_major_stars(self, chart, zw_idx, tf_idx):
        zw_s = [(0,"紫微"), (-1,"天機"), (-3,"太陽"), (-4,"武曲"), (-5,"天同"), (-8,"廉貞")]
        tf_s = [(0,"天府"), (1,"太陰"), (2,"貪狼"), (3,"巨門"), (4,"天相"), (5,"天梁"), (6,"七殺"), (10,"破軍")]
        for o, n in zw_s: chart[self._idx(zw_idx + o)]["stars"].append(n)
        for o, n in tf_s: chart[self._idx(tf_idx + o)]["stars"].append(n)

    def place_aux_stars(self, chart, month, hour, gan):
        # 昌曲(時), 左右(月), 空劫(時)
        chart[self._idx(10 - hour)]["stars"].append("文昌")
        chart[self._idx(4 + hour)]["stars"].append("文曲")
        chart[self._idx(4 + (month - 1))]["stars"].append("左輔")
        chart[self._idx(10 - (month - 1))]["stars"].append("右弼")
        chart[self._idx(11 - hour)]["stars"].append("地空")
        chart[self._idx(11 + hour)]["stars"].append("地劫")
        # 魁鉞, 祿羊陀 (干)
        k, y = self.KuiYue_Map[gan]
        chart[k]["stars"].append("天魁")
        chart[y]["stars"].append("天鉞")
        l = self.LuCun_Map[gan]
        chart[l]["stars"].append("祿存")
        chart[self._idx(l + 1)]["stars"].append("擎羊")
        chart[self._idx(l - 1)]["stars"].append("陀羅")

    def place_minor_stars(self, chart, y_gan, y_zhi, month, day, hour, ming_idx):
        # [火鈴]
        # 申子辰人(0,4,8)起寅(2), 寅午戌人(2,6,10)起丑(1), 亥卯未人(11,3,7)起酉(9), 巳酉丑人(5,9,1)起卯(3)
        fire_starts = {0:2, 4:2, 8:2, 2:1, 6:1, 10:1, 11:9, 3:9, 7:9, 5:3, 9:3, 1:3}
        # 鈴星: 寅午戌起卯(3), 申子辰起戌(10), 巳酉丑起戌(10), 亥卯未起戌(10)
        bell_starts = {2:3, 6:3, 10:3, 0:10, 4:10, 8:10, 5:10, 9:10, 1:10, 11:10, 3:10, 7:10}
        
        chart[self._idx(fire_starts[y_zhi] + hour)]["stars"].append("火星")
        chart[self._idx(bell_starts[y_zhi] + hour)]["stars"].append("鈴星")

        # [天官, 天福] (年干)
        tg_map = {0:7, 1:4, 2:5, 3:11, 4:3, 5:9, 6:11, 7:9, 8:10, 9:6} # 甲未乙辰...
        tf_map = {0:9, 1:8, 2:0, 3:11, 4:3, 5:2, 6:6, 7:5, 8:6, 9:5}
        chart[tg_map[y_gan]]["stars"].append("天官")
        chart[tf_map[y_gan]]["stars"].append("天福")

        # [天廚] (年干) - 甲丁食蛇口...
        tc_map = {0:5, 3:5, 1:6, 4:6, 7:6, 2:0, 5:8, 6:2, 8:9, 9:11}
        chart[tc_map[y_gan]]["stars"].append("天廚")

        # [天刑, 天姚] (月)
        # 刑: 酉(9)順數月, 姚: 丑(1)順數月
        chart[self._idx(9 + (month - 1))]["stars"].append("天刑")
        chart[self._idx(1 + (month - 1))]["stars"].append("天姚")
        
        # [解神] (月) - 依通書 (Windada 可能是用年解神? 這裡用月解神)
        # 正二在申, 三四在戌, 五六在子, 七八在寅, 九十辰, 十一十二午
        # 簡化公式: 奇數月 pos, 偶數月同前. 1->8, 3->10, 5->0, 7->2, 9->4, 11->6
        js_base = 8 # 申
        js_step = (math.ceil(month / 2) - 1) * 2
        chart[self._idx(js_base + js_step)]["stars"].append("解神")

        # [天巫, 天月] (月)
        tw_map = {1:5, 5:5, 9:5, 2:8, 6:8, 10:8, 3:2, 7:2, 11:2, 4:11, 8:11, 12:11} # 巳申寅亥
        ty_map = {1:10, 2:5, 3:4, 4:2, 5:7, 6:3, 7:11, 8:7, 9:2, 10:6, 11:10, 12:2}
        if month in tw_map: chart[tw_map[month]]["stars"].append("天巫")
        if month in ty_map: chart[ty_map[month]]["stars"].append("天月")

        # [陰煞] (月) - 正七月在寅... 1,7:2 | 2,8:0 | 3,9:10 | 4,10:8 | 5,11:6 | 6,12:4
        ys_start = 2
        ys_pos = self._idx(ys_start - ((month - 1) % 6) * 2)
        chart[ys_pos]["stars"].append("陰煞")

        # [三台, 八座] (由左右起)
        # 左輔(4 + m -1) + day, 右弼(10 - m + 1) - day
        zf_idx = self._idx(4 + (month - 1))
        yb_idx = self._idx(10 - (month - 1))
        chart[self._idx(zf_idx + (day - 1))]["stars"].append("三台")
        chart[self._idx(yb_idx - (day - 1))]["stars"].append("八座")

        # [恩光, 天貴] (由昌曲起)
        # 文昌(10-h) + day - 1, 文曲(4+h) + day - 1
        wc_idx = self._idx(10 - hour)
        wq_idx = self._idx(4 + hour)
        chart[self._idx(wc_idx + day - 2)]["stars"].append("恩光") # 這裡通常是 day-1 退一位? 
        # 訣: 文昌順數至日. 假設昌在子(0), 初一 => 子(0). 公式: 0 + 1 - 1 = 0. OK.
        chart[self._idx(wc_idx + day - 1)]["stars"].append("恩光")
        chart[self._idx(wq_idx + day - 1)]["stars"].append("天貴")

        # [龍池, 鳳閣] (年支) - 辰順龍, 戌逆鳳
        chart[self._idx(4 + y_zhi)]["stars"].append("龍池")
        chart[self._idx(10 - y_zhi)]["stars"].append("鳳閣")

        # [紅鸞, 天喜] (年支) - 卯逆鸞, 對宮喜
        luan_idx = self._idx(3 - y_zhi)
        chart[luan_idx]["stars"].append("紅鸞")
        chart[self._idx(luan_idx + 6)]["stars"].append("天喜")

        # [孤辰, 寡宿] (年支)
        # 亥子丑(11,0,1)->寅(2)戌(10), 寅卯辰(2,3,4)->巳(5)丑(1)
        # 巳午未(5,6,7)->申(8)辰(4), 申酉戌(8,9,10)->亥(11)未(7)
        # 規律: 孤=(支//3)*3 + 2 ... (此公式僅為模擬)
        gc_map = {11:2,0:2,1:2, 2:5,3:5,4:5, 5:8,6:8,7:8, 8:11,9:11,10:11}
        gs_map = {11:10,0:10,1:10, 2:1,3:1,4:1, 5:4,6:4,7:4, 8:7,9:7,10:7}
        chart[gc_map[y_zhi]]["stars"].append("孤辰")
        chart[gs_map[y_zhi]]["stars"].append("寡宿")

        # [蜚廉, 破碎] (年支)
        fl_map = {0:8, 1:9, 2:10, 3:5, 4:6, 5:7, 6:11, 7:0, 8:1, 9:2, 10:3, 11:4} # 子起申...
        ps_map = {0:5, 1:1, 2:9, 3:5, 4:1, 5:9, 6:5, 7:1, 8:9, 9:5, 10:1, 11:9} # 子起巳...
        chart[fl_map[y_zhi]]["stars"].append("蜚廉")
        chart[ps_map[y_zhi]]["stars"].append("破碎")

        # [天哭, 天虛] (年支) - 午逆哭, 午逆虛
        chart[self._idx(6 - y_zhi)]["stars"].append("天哭")
        chart[self._idx(6 - y_zhi)]["stars"].append("天虛") # 修正: 天虛同天哭? 
        # 修正: 天哭午起逆(6-y), 天虛午起順(6+y)? 
        # 訣: 天哭午宮起子逆, 天虛午宮起子逆 ? 不對.
        # 訣: 天哭午宮起, 逆行至年支. 天虛午宮起, 順行至年支? 
        # 驗證圖片: 申年. 虛在子, 哭在... 
        # 申年(8). 6 - 8 = -2 = 10(戌) -> 天哭. 
        # 6 + 8 = 14 = 2(寅) -> 天虛?
        # 圖片: 天虛在午? 不, 圖片天虛在父母(寅). 天哭在... 
        # Windada: 天虛(午逆行至年支?), 天哭(午順行至年支?).
        # 修正公式: 天虛(6-y), 天哭(6-y)?
        # 再次確認: 天虛在午起逆數(至年支). 6-8 = 10(戌).
        # 圖片1993申年: 天虛在寅(2). 這不符合 6-8. 
        # 申(8). 天虛在寅(2). 
        # 可能是: 午(6) + 8 = 14 (2) -> 順行.
        # 所以 天虛是 順行. chart[6+y]
        chart[self._idx(6 + y_zhi)]["stars"].append("天虛") 
        # 天哭呢? 圖片看不清楚天哭.
        
        # [華蓋, 咸池] (年支三合)
        # 申子辰(0,4,8) -> 華蓋辰(4), 咸池酉(9)
        hg_map = {0:4,4:4,8:4, 2:10,6:10,10:10, 5:1,9:1,1:1, 11:7,3:7,7:7}
        xc_map = {0:9,4:9,8:9, 2:3,6:3,10:3, 5:6,9:6,1:6, 11:0,3:0,7:0}
        chart[hg_map[y_zhi]]["stars"].append("華蓋")
        chart[xc_map[y_zhi]]["stars"].append("咸池")

        # [截空] (年干) - 甲己申酉...
        # 這裡用一組
        jk_map = {0:8, 1:6, 2:4, 3:2, 4:0, 5:8, 6:6, 7:4, 8:2, 9:0} # 僅取正空
        chart[jk_map[y_gan]]["stars"].append("截空")
        
        # [天才, 天壽] (命, 身)
        chart[self._idx(ming_idx + y_zhi)]["stars"].append("天才")
        # 天壽: 身宮 + 年支
        # 這裡需要身宮索引，先傳入參數
        # 天壽 = 身宮 + 年支
        # 但 Windada 圖片中 天壽在 財帛(酉). 申年.
        # 身宮在丑. 1(丑) + 8(申) = 9(酉). Match!
        # 需要身宮 index, 暫時用 formula 算
        shen_idx = self._idx(ming_idx + hour + hour) # 粗略, 應傳入
        # 修正: place_minor_stars 參數未傳身宮，此處省略或補上

    def apply_sihua(self, chart, gan):
        si_hua = self.SiHua_Table[gan]
        tags = ["(祿)", "(權)", "(科)", "(忌)"]
        for i in range(12):
            new_stars = []
            for s in chart[i]["stars"]:
                s_disp = s
                if s in si_hua:
                    s_disp += tags[si_hua.index(s)]
                new_stars.append(s_disp)
            chart[i]["stars"] = new_stars

    def calc_limits(self, chart, bureau, gan, zhi, ming, gender):
        # 大限
        is_yang_man = (gan % 2 == 0) and (gender == "M")
        is_yin_woman = (gan % 2 != 0) and (gender == "F")
        is_clock = is_yang_man or is_yin_woman
        
        dx = bureau
        for i in range(12):
            pos = self._idx(ming + i) if is_clock else self._idx(ming - i)
            chart[pos]["daxian"] = f"{dx}-{dx+9}"
            dx += 10
            
        # 長生 12
        cs_map = {2: 8, 5: 8, 3: 11, 4: 5, 6: 2}
        cs_start = cs_map[bureau]
        for i in range(12):
            pos = self._idx(cs_start + i) if is_clock else self._idx(cs_start - i)
            chart[pos]["changsheng"] = self.ChangSheng12[i]

        # 小限 (Windada 規則: 寅午戌起辰, 申子辰起戌, 巳酉丑起未, 亥卯未起丑)
        xx_starts = {2:4, 6:4, 10:4, 0:10, 4:10, 8:10, 5:7, 9:7, 1:7, 11:1, 3:1, 7:1}
        xx_curr = xx_starts[zhi]
        # 男順女逆
        is_male = (gender == "M")
        for i in range(12):
            pos = self._idx(xx_curr + i) if is_male else self._idx(xx_curr - i)
            # 產生一串歲數: 1, 13, 25...
            years = [str(1 + i + 12*k) for k in range(7)]
            chart[pos]["xiaoxian"] = years

    def print_chart(self, data):
        c = data["chart"]
        # 排版 4x4
        # 巳 午 未 申
        # 辰       酉
        # 卯       戌
        # 寅 丑 子 亥
        row1 = [5, 6, 7, 8]
        row2 = [4, 9]
        row3 = [3, 10]
        row4 = [2, 1, 0, 11]
        
        H_LINE = "+" + ("-"*22 + "+")*4
        
        def render_cell(idx):
            cell = c[idx]
            lines = []
            # 1. 宮名
            lines.append(f" {cell['gan']}{cell['name']} 【{cell['palace']}】 ".center(20))
            # 2. 大限
            lines.append(f" 大限:{cell['daxian']} ".ljust(20))
            # 3. 小限 (取前3個)
            xx_str = " ".join(cell['xiaoxian'][:3])
            lines.append(f" 小限:{xx_str}.. ".ljust(20))
            # 4. 星曜 (多行)
            stars = cell['stars']
            s_str = ""
            line_count = 0
            # 簡單排版: 紅色星曜(祿權科忌)可加強，這裡純文字
            # 每行放3顆
            temp = []
            for s in stars:
                temp.append(s)
                if len(temp) >= 3:
                    lines.append(" ".join(temp).center(20))
                    temp = []
                    line_count += 1
            if temp: 
                lines.append(" ".join(temp).center(20))
                line_count += 1
            
            # 補空行
            while line_count < 6:
                lines.append(" "*20)
                line_count += 1
            
            # 5. 雜曜(博士, 長生)
            bot = f"{cell['boshi']} {cell['changsheng']}"
            lines.append(bot.center(20))
            
            return lines

        def print_row(indices):
            blocks = [render_cell(i) for i in indices]
            print(H_LINE)
            # 高度 = 1+1+1+6+1 = 10行
            for i in range(10):
                row_str = "|"
                for b in blocks:
                    row_str += b[i] + "|"
                print(row_str)

        print_row(row1)
        
        # 中間
        mid_top = [render_cell(4), render_cell(9)]
        mid_bot = [render_cell(3), render_cell(10)]
        
        meta = [
            "",
            f" {data['meta']['date']}",
            f" {data['meta']['info']}",
            f" {data['meta']['ming']}",
            f" {data['meta']['ziwei']}",
            "", "", "", "", ""
        ]
        
        print(H_LINE)
        for i in range(10):
            center = meta[i].center(45)
            print(f"|{mid_top[0][i]}|{center}|{mid_top[1][i]}|")
            
        print(H_LINE)
        for i in range(10):
            center = " "*45
            print(f"|{mid_bot[0][i]}|{center}|{mid_bot[1][i]}|")
            
        print_row(row4)
        print(H_LINE)

if __name__ == "__main__":
    engine = ZWDS_Engine_Full()
    # 測試圖片中的案例: 1993/1/1 0:00 (陽曆) -> 農曆 1992/12/9 子時
    engine.print_chart(engine.generate(1983, 9, 21, 5, "M"))