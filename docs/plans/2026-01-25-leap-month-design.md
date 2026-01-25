# 閏月排盤功能設計

**日期**: 2026-01-25
**檔案**: `zwds_standalone.html`
**狀態**: 待實作

---

## 背景

紫微斗數閏月排盤在歷史上有多種方法，目前程式碼硬編碼為「閏月視為本月」。本次更新將支援多種排法讓使用者選擇。

### 閏月排法來源

| 排法 | 說明 | 依據 |
|------|------|------|
| 十五前歸本月 | 初一~十五為本月，十六起為下月 | 《斗數宣微》 |
| 十四前歸本月 | 初一~十四為本月，十五起為下月 | 變體 |
| 閏月視為本月 | 整月視為本月 | 「閏」字本義為多餘 |
| 閏月視為下月 | 整月視為下月 | 《紫微斗數全書》 |

### 閏月判斷

`lunar-javascript` 庫內建閏月判斷：
- `lunar.getMonth()` 回傳負數表示閏月（如 `-8` = 閏八月）
- 基於「無中氣法」天文曆法計算，不需連網查詢

---

## 設計方案

### 偵測方式

**自動偵測**：使用者輸入國曆日期後，程式自動轉換為農曆並判斷是否為閏月。

### UI 結構

在性別下拉選單和排盤按鈕之間，新增閏月區塊：

```html
<div id="leap-section" class="hidden flex items-center gap-2">
    <span class="text-sm font-bold text-red-600">⚠ 此日期為閏月</span>
    <select id="inp-leap-mode" class="border rounded p-2 text-sm">
        <option value="15-before">十五前歸本月</option>
        <option value="14-before">十四前歸本月</option>
        <option value="this">閏月視為本月</option>
        <option value="next">閏月視為下月</option>
    </select>
</div>
```

**行為**：
- 閏月 → 顯示 `#leap-section`
- 非閏月 → 隱藏 `#leap-section`
- 預設選項：「十五前歸本月」

### 日期變更偵測

```javascript
document.getElementById('inp-date').addEventListener('change', function() {
    const dateVal = this.value;
    if (!dateVal) {
        document.getElementById('leap-section').classList.add('hidden');
        return;
    }

    const [year, month, day] = dateVal.split('-').map(Number);
    const solar = Solar.fromYmd(year, month, day);
    const lunar = solar.getLunar();
    const isLeap = lunar.getMonth() < 0;

    const leapSection = document.getElementById('leap-section');
    if (isLeap) {
        leapSection.classList.remove('hidden');
    } else {
        leapSection.classList.add('hidden');
    }
});
```

### 排盤邏輯修改

原本（第 169 行）：
```javascript
const lMonth = Math.abs(lunar.getMonth());
```

改為：
```javascript
const rawMonth = lunar.getMonth();
const isLeap = rawMonth < 0;
const absMonth = Math.abs(rawMonth);
const lDay = lunar.getDay();

let lMonth = absMonth;
if (isLeap) {
    const leapMode = document.getElementById('inp-leap-mode').value;

    switch (leapMode) {
        case '15-before':
            lMonth = (lDay <= 15) ? absMonth : absMonth + 1;
            break;
        case '14-before':
            lMonth = (lDay <= 14) ? absMonth : absMonth + 1;
            break;
        case 'this':
            lMonth = absMonth;
            break;
        case 'next':
            lMonth = absMonth + 1;
            break;
    }
    if (lMonth > 12) lMonth = 12;
}
```

---

## 邊界處理

| 情況 | 處理方式 |
|------|----------|
| 閏十二月選「下月」 | 維持 12 月，不跨年 |
| 非閏月 | 下拉選單隱藏，不影響邏輯 |

---

## 參考資料

- [LifeDNA - 農曆閏月排盤的常見問題](https://www.lifedna.com.tw/blog/c40.html)
- [治曆者言 - 斗數閏月起盤探究](https://tambingblog.wordpress.com/2012/10/01/%E6%96%97%E6%95%B8%E9%96%8F%E6%9C%88%E8%B5%B7%E7%9B%A4%E6%8E%A2%E7%A9%B6/)
- [lunar-javascript GitHub](https://github.com/6tail/lunar-javascript)
