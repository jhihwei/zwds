# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

紫微斗數 (Ziweiduoshu / Purple Star Astrology) 排盤系統 - A Chinese astrological chart calculator with Python backend and vanilla JavaScript web frontend.

## Development Commands

```bash
# Install dependencies (uses uv package manager)
uv install

# Run Python engine with test data
python -c "from zwds_engine import ZWDS_Engine_Full; e = ZWDS_Engine_Full(); e.print_chart(e.generate(1983, 9, 21, 5, 'M'))"

# Web UI - open directly in browser (no build step)
# zwds_standalone.html - Standalone version
# 紫微斗數.html - Full featured version
```

## Architecture

### Backend (`zwds_engine.py`)

`ZWDS_Engine_Full` class implements the complete chart generation algorithm:

1. **Time Conversion** - Gregorian → Lunar calendar using `lunar-python`
2. **Chart Structure (定盤)** - Calculate Ming Palace (命宮), Shen Palace (身宮), 12 Palace positions, Five Element Bureau (五行局)
3. **Star Placement (安星曜)** - Place 14 major stars, auxiliary stars, and minor stars using lookup tables
4. **Four Transformations (四化)** - Mark stars with 祿/權/科/忌
5. **Destiny Cycles (運限)** - Calculate Daxian (大限), Xiaoxian (小限), Changsheng (長生), Boshi (博士)

Key helper: `_idx(n)` handles 12-palace cyclic wrapping with modulo arithmetic.

### Frontend (`zwds_standalone.html`, `紫微斗數.html`)

- Single-file vanilla JavaScript applications
- Uses `lunar-javascript` for client-side lunar calendar conversion
- Tailwind CSS for styling
- CSS Grid for 12-palace chart layout
- Color-coded palace backgrounds (四馬地/四敗地/四庫地)

### Configuration (`zwds_rules.json`)

Structured lookup tables for star placement rules, Nayin bureau mapping, and four transformation rules.

## Key Domain Concepts

- **天干 (Heavenly Stems):** 甲乙丙丁戊己庚辛壬癸 (10 items)
- **地支 (Earthly Branches):** 子丑寅卯辰巳午未申酉戌亥 (12 items)
- **五行局 (Five Element Bureau):** 水二局, 木三局, 金四局, 土五局, 火六局
- **Gender logic:** 陽男陰女順行, 陽女陰男逆行 (different calculation paths for male/female based on stem parity)

## Reference

See `排盤規則.md` for complete specification with flowcharts and mathematical formulas.
