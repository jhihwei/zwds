# 紫微斗數排盤系統

傳統紫微斗數命盤計算與顯示工具，支援農曆/國曆輸入，完整呈現十二宮位、甲乙丙級星曜、四化、大限小限等資訊。

## 功能特色

- **完整星曜配置**：14 顆甲級主星、乙級輔星、丙級雜曜
- **四化標記**：依年干自動計算祿權科忌
- **運限計算**：大限、小限、長生十二神、博士十二神
- **雙曆支援**：農曆/國曆輸入，自動轉換
- **閏月處理**：正確處理農曆閏月
- **響應式設計**：適配桌面與行動裝置
- **資料管理**：本地儲存、匯出/匯入備份

## 快速開始

直接在瀏覽器開啟 `紫微斗數.html` 即可使用，無需安裝或建置。

```bash
# 或使用本地伺服器
python -m http.server 8000
# 然後訪問 http://localhost:8000/紫微斗數.html
```

## 使用方式

1. 輸入出生年月日（民國年或西元年皆可）
2. 選擇農曆或國曆
3. 選擇出生時辰
4. 選擇性別
5. 點擊「排盤」產生命盤

## 技術架構

### 前端 (Web UI)

| 檔案 | 說明 |
|------|------|
| `紫微斗數.html` | 完整功能版，含生日管理 |
| `zwds_standalone.html` | 精簡獨立版 |

- 原生 JavaScript，無框架依賴
- [Tailwind CSS](https://tailwindcss.com/) 樣式
- [lunar-javascript](https://github.com/6tail/lunar-javascript) 農曆轉換
- CSS Grid 十二宮位佈局

### 後端 (Python)

```bash
# 安裝依賴 (使用 uv)
uv install

# 執行排盤
python -c "from zwds_engine import ZWDS_Engine_Full; e = ZWDS_Engine_Full(); e.print_chart(e.generate(1983, 9, 21, 5, 'M'))"
```

## 核心概念

| 術語 | 說明 |
|------|------|
| 天干 | 甲乙丙丁戊己庚辛壬癸（10 個） |
| 地支 | 子丑寅卯辰巳午未申酉戌亥（12 個） |
| 五行局 | 水二局、木三局、金四局、土五局、火六局 |
| 四化 | 化祿、化權、化科、化忌 |
| 大限 | 每十年一個運程週期 |
| 小限 | 每年的流年運勢 |

## 檔案結構

```
zwds/
├── 紫微斗數.html      # 主要 Web UI
├── zwds_standalone.html # 精簡版 UI
├── zwds_engine.py     # Python 排盤引擎
├── zwds_rules.json    # 星曜配置規則表
├── 排盤規則.md        # 演算法規格文件
└── main.py            # Python 入口
```

## 授權

MIT License
