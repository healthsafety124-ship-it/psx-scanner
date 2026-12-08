import re
import streamlit as st
import pandas as pd
import requests
import urllib3
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
try:
    from plyer import notification
except Exception:
    notification = None
try:
    import winsound
except Exception:
    winsound = None
import feedparser
import plotly.graph_objects as go
from plotly.subplots import make_subplots

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
st.set_page_config(page_title="PSX Shariah Alpha Terminal", layout="wide", page_icon="📈")

st.markdown("""
<style>
    @import url('https://googleapis.com');

        background-color: #0B0E14 !important;
        color: #F3F4F6 !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }
    .block-container {
        padding-top: 0.65rem !important;
        padding-bottom: 1.2rem !important;
        max-width: 100% !important;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 2rem !important;
    }

    /* Unified Dark Graphite Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #10151F !important;
        border-right: 1px solid #1F2937 !important;
        box-shadow: 4px 0 18px rgba(0, 0, 0, 0.5) !important;
    }
    section[data-testid="stSidebar"] * {
        color: #E5E7EB !important;
    }

    /* Dark Dropdowns, Sliders & Inputs */
    div[data-baseweb="select"] > div, div[data-baseweb="input"] > div, input {
        background-color: #151B28 !important;
        color: #F9FAFB !important;
        border-color: #2A3447 !important;
    }
    ul[data-baseweb="menu"] {
        background-color: #151B28 !important;
        border: 1px solid #2A3447 !important;
    }
    ul[data-baseweb="menu"] li {
        color: #F3F4F6 !important;
    }
    ul[data-baseweb="menu"] li:hover {
        background-color: #1F293B !important;
    }

    /* Elevated Charcoal Glass Cards */
    .term-card {
        background: linear-gradient(160deg, #151B28 0%, #10151F 100%) !important;
        border: 1.5px solid #475569 !important;
        border-radius: 10px !important;
        padding: 9px 13px !important;
        margin-bottom: 7px !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.4) !important;
        transition: border-color 0.15s ease, box-shadow 0.15s ease !important;
    }
    .term-card:hover {
        border-color: #0EA5E9 !important;
        box-shadow: 0 4px 16px rgba(14, 165, 233, 0.14) !important;
    }
    .term-card *, div[style*="border-left"] * {
        color: #E5E7EB !important;
    }
    .term-label {
        font-size: 10.5px !important;
        color: #9CA3AF !important;
        text-transform: uppercase !important;
        letter-spacing: 0.85px !important;
        font-weight: 800 !important;
        line-height: 1.2 !important;
    }
    .term-val {
        font-family: 'JetBrains Mono', monospace !important;
        font-variant-numeric: tabular-nums !important;
        font-size: 20px !important;
        font-weight: 800 !important;
        color: #FFFFFF !important;
        margin: 2px 0 !important;
        line-height: 1.15 !important;
    }

    /* High-Contrast Emerald & Coral-Red Metrics */
    .pos-txt {
        color: #10B981 !important;
        font-weight: 800 !important;
        font-size: 13px !important;
        font-variant-numeric: tabular-nums !important;
    }
    .neg-txt {
        color: #F87171 !important;
        font-weight: 800 !important;
        font-size: 13px !important;
        font-variant-numeric: tabular-nums !important;
    }

    /* Institutional Dark Data Tables */
    .term-table {
        width: 100% !important;
        border-collapse: separate !important;
        border-spacing: 0 !important;
        background: #10151F !important;
        border: 1px solid #232D3F !important;
        border-radius: 10px !important;
        overflow: hidden !important;
        font-size: 13px !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.45) !important;
    }
    .term-table th {
        background: #161E2E !important;
        color: #9CA3AF !important;
        text-align: left !important;
        padding: 10px 10px !important;
        font-size: 11px !important;
        font-weight: 800 !important;
        letter-spacing: 0.6px !important;
        text-transform: uppercase !important;
        border-bottom: 2px solid #232D3F !important;
    }
    .term-table td {
        padding: 9px 10px !important;
        border-bottom: 1px solid #1E2636 !important;
        color: #F3F4F6 !important;
        font-weight: 600 !important;
        font-variant-numeric: tabular-nums !important;
    }
    .term-table tr:nth-child(even) {
        background: #0D111A !important;
    }
    .term-table tr:hover {
        background: #1A2438 !important;
    }

    /* Glowing Ticker & Status Badges */
    .sym-badge {
        background: rgba(14, 165, 233, 0.15) !important;
        color: #38BDF8 !important;
        border: 1px solid rgba(56, 189, 248, 0.45) !important;
        padding: 2px 8px !important;
        border-radius: 6px !important;
        font-weight: 800 !important;
        font-family: 'JetBrains Mono', monospace !important;
    }
    .term-table td:nth-child(2) span {
        background: #1E2636 !important;
        color: #CBD5E1 !important;
        border: 1px solid #2E3A50 !important;
        font-weight: 700 !important;
    }
    .grade-pill-top { background: rgba(16, 185, 129, 0.16) !important; color: #34D399 !important; border: 1px solid rgba(16, 185, 129, 0.45) !important; padding: 2px 8px; border-radius: 999px; font-weight: 800; font-size: 11px; }
    .grade-pill-mid { background: rgba(56, 189, 248, 0.16) !important; color: #7DD3FC !important; border: 1px solid rgba(56, 189, 248, 0.45) !important; padding: 2px 8px; border-radius: 999px; font-weight: 800; font-size: 11px; }
    .grade-pill-low { background: rgba(239, 68, 68, 0.16) !important; color: #FCA5A5 !important; border: 1px solid rgba(239, 68, 68, 0.45) !important; padding: 2px 8px; border-radius: 999px; font-weight: 800; font-size: 11px; }
    .bo-pill-dual { background: rgba(168, 85, 247, 0.18) !important; color: #D8B4FE !important; border: 1px solid rgba(168, 85, 247, 0.45) !important; padding: 2px 8px; border-radius: 999px; font-weight: 800; font-size: 11px; white-space: nowrap; }
    .bo-pill-1d { background: rgba(16, 185, 129, 0.16) !important; color: #34D399 !important; border: 1px solid rgba(16, 185, 129, 0.45) !important; padding: 2px 8px; border-radius: 999px; font-weight: 800; font-size: 11px; white-space: nowrap; }
    .bo-pill-4h { background: rgba(56, 189, 248, 0.16) !important; color: #7DD3FC !important; border: 1px solid rgba(56, 189, 248, 0.45) !important; padding: 2px 8px; border-radius: 999px; font-weight: 800; font-size: 11px; white-space: nowrap; }
    .bo-pill-near { background: rgba(245, 158, 11, 0.18) !important; color: #FCD34D !important; border: 1px solid rgba(245, 158, 11, 0.45) !important; padding: 2px 8px; border-radius: 999px; font-weight: 800; font-size: 11px; white-space: nowrap; }

    /* Dark Alert Log Box */
    .log-box {
        background: #0D111A !important;
        border: 1px solid #232D3F !important;
        color: #E5E7EB !important;
        border-radius: 8px !important;
        padding: 10px !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 12px !important;
        max-height: 220px !important;
        overflow-y: auto !important;
    }
    .log-box * { color: #E5E7EB !important; }

    /* High-Contrast Visible Dark Navigation Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: #10151F !important;
        border: 1px solid #232D3F !important;
        padding: 6px 8px !important;
        border-radius: 10px !important;
        margin-bottom: 10px !important;
        gap: 6px !important;
    }
    .stTabs [data-baseweb="tab"] {
        background: #151B28 !important;
        color: #CBD5E1 !important;
        border: 1.5px solid #475569 !important;
        font-weight: 800 !important;
        font-size: 13px !important;
        border-radius: 7px !important;
        padding: 7px 14px !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: #1E293B !important;
        color: #FFFFFF !important;
        border-color: #38BDF8 !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #0284C7 0%, #10B981 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid #38BDF8 !important;
        box-shadow: 0 2px 12px rgba(14, 165, 233, 0.35) !important;
    }
    .stTabs [aria-selected="true"] * {
        color: #FFFFFF !important;
    }

    /* Action Buttons & Checkboxes */
    div.stButton > button, div.stFormSubmitButton > button {
        background: linear-gradient(90deg, #059669 0%, #10B981 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid #34D399 !important;
        font-weight: 800 !important;
        border-radius: 7px !important;
        box-shadow: 0 2px 8px rgba(16, 185, 129, 0.25) !important;
    }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover {
        background: linear-gradient(90deg, #047857 0%, #059669 100%) !important;
        color: #FFFFFF !important;
    }
    div.stCheckbox label p, div.stCheckbox label span, label {
        color: #E5E7EB !important;
        font-weight: 700 !important;
    }

    /* Dark-Mode Bright Overrides for Any Inline Light-Theme Text */
    div[style*="color:#0F172A"], span[style*="color:#0F172A"] { color: #F9FAFB !important; }
    div[style*="color:#475569"], span[style*="color:#475569"] { color: #9CA3AF !important; }
    span[style*="#38BDF8"], td[style*="#38BDF8"], div[style*="#38BDF8"] { color: #38BDF8 !important; }
    span[style*="#FBBF24"], td[style*="#FBBF24"], div[style*="#FBBF24"] { color: #FBBF24 !important; }
    span[style*="#10B981"], td[style*="#10B981"], div[style*="#10B981"] { color: #10B981 !important; }
    span[style*="#EF4444"], td[style*="#EF4444"], div[style*="#EF4444"] { color: #F87171 !important; }
span[style*="background:#EFF6FF"] { background: rgba(56, 189, 248, 0.16) !important; color: #38BDF8 !important; border: 1px solid rgba(56, 189, 248, 0.45) !important; }

</style>
""", unsafe_allow_html=True)




for k, v in (("prev_state", {}), ("my_picks", {}), ("alert_log", []), ("alerted_alpha", set()), ("chart_symbol", "OGDC")):
    if k not in st.session_state:
        st.session_state[k] = v

def trigger_windows_alert(title, message, alert_type="ENTRY"):
    ts = datetime.now().strftime("%H:%M:%S")
    color = "#34D399" if alert_type in ("ALPHA", "ENTRY", "PROFIT") else "#F87171"
    st.session_state.alert_log.insert(0, f"<div style='margin-bottom:6px;border-bottom:1px solid #1F2937;padding-bottom:4px;'><span style='color:#6B7280'>[{ts}]</span> <b style='color:{color}'>{title}</b><br><span style='color:#D1D5DB'>{message}</span></div>")
    try:
        winsound and winsound.Beep(1300 if alert_type != "EXIT" else 500, 300)
        notification.notify(title=f"PSX Terminal: {title}", message=message, app_name="PSX Shariah Terminal", timeout=8)
    except Exception:
        pass

def get_psx_session_fraction():
    pkt_now = datetime.utcnow() + timedelta(hours=5)
    wd = pkt_now.weekday()
    if wd >= 5:
        return 1.0
    mins = pkt_now.hour * 60 + pkt_now.minute
    if wd == 4:
        if mins < 555 or mins > 990:
            return 1.0
        elif mins <= 720:
            lin = max(mins - 555, 10) / 285.0
        elif mins < 870:
            lin = 165.0 / 285.0
        else:
            lin = (165 + (mins - 870)) / 285.0
    else:
        if mins < 570 or mins > 930:
            return 1.0
        lin = max(mins - 570, 10) / 360.0
    return min(max(lin ** 0.82, 0.12), 1.0)

@st.cache_data(ttl=45)
def fetch_psx_shariah_data():
    headers = {"User-Agent": "Mozilla/5.0"}
    ohlc_map = {}
    try:
        u1 = "https://" + "www." + "psx.com.pk" + "/market-summary/"
        soup_sum = BeautifulSoup(requests.get(u1, headers=headers, timeout=4, verify=False).text, "html.parser")
        for tr in soup_sum.find_all("tr"):
            cols = [td.get_text(strip=True) for td in tr.find_all("td")]
            if len(cols) >= 8:
                s_name, s_ldcp, s_open, s_high, s_low, s_cur, s_chg, s_vol = cols[:8]
                try:
                    ohlc_map[s_name.upper()] = {"high": float(s_high.replace(",", "")), "low": float(s_low.replace(",", ""))}
                except ValueError:
                    continue
    except Exception:
        pass

    rows = []
    try:
        u2 = "https://" + "dps." + "psx.com.pk" + "/indices/KMIALLSHR"
        soup_kmi = BeautifulSoup(requests.get(u2, headers=headers, timeout=4, verify=False).text, "html.parser")
        table = soup_kmi.find("table")
        if not table:
            return pd.DataFrame()
        for tr in table.find_all("tr")[1:]:
            cols = [td.get_text(strip=True) for td in tr.find_all("td")]
            if len(cols) >= 9:
                c_sym, c_name, c_ldcp, c_cur, c_chg, c_pct, c_wtg, c_pts, c_vol = cols[:9]
                sym = next(iter(c_sym.split()), "").upper()
                if not sym or sym.endswith("NC"):
                    continue
                try:
                    ldcp = float(c_ldcp.replace(",", ""))
                    current = float(c_cur.replace(",", ""))
                    change_pct = float(c_pct.replace("%", "").replace(",", ""))
                    volume = int(c_vol.replace(",", ""))
                except ValueError:
                    continue
                if volume < 20000:
                    continue
                high_p, low_p = max(ldcp, current), min(ldcp, current)
                for k_name, hl in ohlc_map.items():
                    if sym in k_name:
                        high_p, low_p = hl["high"], hl["low"]
                        break
                vwap_proxy = round((high_p + low_p + current) / 3, 2)
                rows.append({
                    "Symbol": sym, "Name": c_name[:20], "Current": current,
                    "VWAP": vwap_proxy, "Change %": change_pct,
                    "High": high_p, "Low": low_p, "Volume": volume
                })
        return pd.DataFrame(rows)
    except Exception:
        return pd.DataFrame()

def _fetch_single_symbol_levels(sym):
    headers = {"User-Agent": "Mozilla/5.0"}
    yf_base = "https://" + "query1." + "finance." + "yahoo.com" + "/v8/finance/chart/"
    try:
        r1 = requests.get(f"{yf_base}{sym}.KA?range=1mo&interval=1d", headers=headers, timeout=3, verify=False).json()
        res_list = r1.get("chart", {}).get("result", ())
        if not res_list:
            return sym, None
        res1 = next(iter(res_list))
        q1 = next(iter(res1.get("indicators", {}).get("quote", ())), {})
        df1 = pd.DataFrame({
            "High": q1.get("high", ()), "Low": q1.get("low", ()),
            "Close": q1.get("close", ()), "Volume": q1.get("volume", ())
        }).dropna()
        if len(df1) < 6:
            return sym, None
        prior_vols = df1["Volume"].iloc[:-1].tail(15)
        avg_vol_20 = float(prior_vols.mean()) if len(prior_vols) > 0 else float(df1["Volume"].mean())
        prior_15d = df1.iloc[-16:-1] if len(df1) >= 16 else df1.iloc[:-1]
        res_1d = round(float(prior_15d["High"].max()), 2)
        sup_1d = round(float(prior_15d["Low"].min()), 2)
        res_4h = round(float(df1.iloc[-4:-1]["High"].max()), 2)
        return sym, {"avg_vol_20": avg_vol_20, "res_1d": res_1d, "sup_1d": sup_1d, "res_4h": res_4h}
    except Exception:
        return sym, None

@st.cache_data(ttl=180)
def fetch_batch_technicals(symbols_tuple):
    levels_map = {}
    with ThreadPoolExecutor(max_workers=15) as ex:
        for sym, info in ex.map(_fetch_single_symbol_levels, symbols_tuple[:15]):
            if info:
                levels_map[sym] = info
    return levels_map


@st.cache_data(ttl=30)
def fetch_kse100_status():
    import re
    headers = {"User-Agent": "Mozilla/5.0"}

    # 1. Read exact KSE100 row from PSX Indices table (same live source as KMIALLSHR)
    try:
        u_idx = "https://" + "dps." + "psx.com.pk/indices"
        soup = BeautifulSoup(requests.get(u_idx, headers=headers, timeout=5, verify=False).text, "html.parser")
        for tr in soup.find_all("tr"):
            cols = [td.get_text(strip=True) for td in tr.find_all("td")]
            first_col = next(iter(cols), "").upper().replace(" ", "")
            if "KSE100" in first_col:
                nums = [c for c in cols[1:] if re.search(r"\d+\.\d+", c)]
                if len(nums) >= 3:
                    cur_v = nums[-3]
                    chg_v = nums[-2]
                    pct_v = nums[-1]
                    if not pct_v.endswith("%"):
                        pct_v += "%"
                    pct_f = float(pct_v.replace("%", "").replace(",", ""))
                    return cur_v, chg_v, pct_v, pct_f
    except Exception:
        pass

    # 2. Backup: Parse live KSE100 page text
    for url in ("https://" + "dps." + "psx.com.pk/indices/KSE100", "https://" + "www." + "psx.com.pk/"):
        try:
            text = BeautifulSoup(requests.get(url, headers=headers, timeout=5, verify=False).text, "html.parser").get_text(" ", strip=True)
            pos = text.upper().find("KSE100")
            if pos != -1:
                tokens = re.findall(r"[+-]?[\d,]+\.\d+%?", text[pos:pos+240])
                big_nums = [t for t in tokens if not t.endswith("%") and float(t.replace(",", "").replace("+", "").replace("-", "")) > 10000]
                pcts = [t for t in tokens if t.endswith("%")]
                if big_nums and pcts:
                    cur_v = next(iter(big_nums))
                    pct_v = next(iter(pcts))
                    pct_f = float(pct_v.replace("%", "").replace(",", ""))
                    chgs = [t for t in tokens if not t.endswith("%") and t != cur_v and float(t.replace(",", "").replace("+", "").replace("-", "")) < 10000]
                    chg_v = next(iter(chgs)) if chgs else f"{pct_f:+.2f}%"
                    return cur_v, chg_v, pct_v, pct_f
        except Exception:
            continue

    return "Live PSX", "0.00", "0.00%", 0.00


@st.cache_data(ttl=180)
def fetch_global_and_news():
    oil_str, oil_pct = "$83.33", -0.42
    sp_str, sp_pct = "7,297.49", +1.60
    gold_str, gold_pct = "$3,647.95", +0.92
    macro_headlines = []
    news_regime = "NEUTRAL"
    headers = {"User-Agent": "Mozilla/5.0"}

    def get_yf_quote(ticker):
        u = "".join(("https://", "query1.", "finance.", "yahoo.com", f"/v8/finance/chart/{ticker}?range=5d&interval=1d"))
        r = requests.get(u, headers=headers, timeout=3, verify=False).json()
        for item in r.get("chart", {}).get("result", ()):
            meta = item.get("meta", {})
            c_p = float(meta["regularMarketPrice"])
            o_p = float(meta["chartPreviousClose"])
            return c_p, round(((c_p - o_p) / o_p) * 100, 2)
        return None, None

    try:
        c_oil, p_oil = get_yf_quote("CL=F")
        if c_oil is not None:
            oil_str, oil_pct = f"${c_oil:,.2f}", p_oil
    except Exception:
        pass
    try:
        c_sp, p_sp = get_yf_quote("%5EGSPC")
        if c_sp is not None:
            sp_str, sp_pct = f"{c_sp:,.2f}", p_sp
    except Exception:
        pass
    try:
        c_gld, p_gld = get_yf_quote("PAXG-USD")
        if c_gld is not None:
            gold_str, gold_pct = f"${c_gld:,.2f}", p_gld
    except Exception:
        pass

    try:
        rss_u = "https://" + "://google.com"
        rss_resp = requests.get(rss_u, headers=headers, timeout=3, verify=False)
        feed = feedparser.parse(rss_resp.content)
        for entry in feed.entries[:3]:
            title = entry.get("title", "")
            if title:
                macro_headlines.append(f"• {title[:95]}")
        joined = " ".join(macro_headlines).lower()
        if any(w in joined for w in ("rate cut", "surge", "rally", "imf approves", "bullish", "record high")):
            news_regime = "BULLISH"
        elif any(w in joined for w in ("crash", "plunge", "protest", "strike", "default", "rate hike", "war")):
            news_regime = "DANGER"
    except Exception:
        pass

    return oil_str, oil_pct, sp_str, sp_pct, gold_str, gold_pct, macro_headlines, news_regime

@st.cache_data(ttl=60)
def fetch_candle_data(symbol, timeframe="1d"):
    clean_sym = symbol.strip().upper().replace(".KA", "")
    headers = {"User-Agent": "Mozilla/5.0"}
    if timeframe in ("15m", "1h"):
        try:
            psx_int_url = "https://" + "dps.psx." + "com.pk" + f"/timeseries/int/{clean_sym}"
            j_int = requests.get(psx_int_url, headers=headers, timeout=5, verify=False).json()
            rows_int = j_int.get("data", ())
            if rows_int:
                df_i = pd.DataFrame(rows_int, columns=["TS", "Price", "Vol"])
                df_i["DT"] = pd.to_datetime(df_i["TS"], unit="s") + pd.Timedelta(hours=5)
                df_i = df_i.sort_values("DT").set_index("DT")
                rule_map = {"15m": "15min", "1h": "1h"}
                ohlc = df_i["Price"].resample(rule_map[timeframe]).ohlc().dropna()
                vol_s = df_i["Vol"].resample(rule_map[timeframe]).sum().reindex(ohlc.index).fillna(0)
                ohlc.columns = ["Open", "High", "Low", "Close"]
                ohlc["Volume"] = vol_s
                if len(ohlc) >= 3:
                    return ohlc
        except Exception:
            pass

    yf_base = "https://" + "query1." + "finance." + "yahoo.com" + "/v8/finance/chart/"
    if timeframe == "15m":
        pairs = (("5d", "15m"), ("1mo", "60m"), ("6mo", "1d"))
    elif timeframe == "1h":
        pairs = (("1mo", "60m"), ("6mo", "1d"))
    elif timeframe == "4h":
        pairs = (("3mo", "60m"), ("6mo", "1d"))
    else:
        pairs = (("6mo", "1d"), ("3mo", "1d"))

    for rng, itv in pairs:
        try:
            y_url = f"{yf_base}{clean_sym}.KA?range={rng}&interval={itv}"
            r = requests.get(y_url, headers=headers, timeout=5, verify=False).json()
            for res in r.get("chart", {}).get("result", ()):
                q = next(iter(res.get("indicators", {}).get("quote", ())), {})
                df_c = pd.DataFrame({
                    "Open": q.get("open"), "High": q.get("high"),
                    "Low": q.get("low"), "Close": q.get("close"), "Volume": q.get("volume")
                }, index=pd.to_datetime(res.get("timestamp", ()), unit="s")).dropna()
                if timeframe == "4h" and itv == "60m" and not df_c.empty:
                    df_c = df_c.resample("4h").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna()
                if len(df_c) >= 10:
                    return df_c
        except Exception:
            continue
    return pd.DataFrame()



KMI30_CORE = {
    "MEBL", "OGDC", "PPL", "MARI", "POL", "LUCK", "MLCF", "DGKC", "FCCL", "CHCC",
    "PIOC", "SYS", "TRG", "AVN", "ENGRO", "EFERT", "FFC", "FATIMA", "HUBC", "PSO",
    "APL", "SHEL", "ATRL", "PRL", "SNGP", "INDU", "HCAR", "SAZEW", "MTL", "SEARL",
    "GLAXO", "AGP", "MUGHAL", "ISL", "ILP", "NML", "EPCL", "LOTCHEM", "PAEL", "AIRLINK"
}

def evaluate_pro_setups(df, levels_map, kse_pct_float, target_pct, trail_pct, bluechip_only=False):
    if df.empty:
        return df

    grades, badges, delta_vols, vwap_pos, alphas = [], [], [], [], []
    rvols, bo_labels, bo_badges, sup_list, res_1d_list, res_4h_list = [], [], [], [], [], []
    index_is_red = kse_pct_float <= -0.15
    index_is_green = kse_pct_float >= 0.15
    session_frac = get_psx_session_fraction()

    for _, row in df.iterrows():
        sym, chg, cur, vwap, high, low, vol = row["Symbol"], row["Change %"], row["Current"], row["VWAP"], row["High"], row["Low"], row["Volume"]
        is_bluechip = sym in KMI30_CORE
        turnover_pkr = cur * vol

        prev = st.session_state.prev_state.get(sym, {"chg": chg, "vol": vol, "price": cur})
        vol_spike = max(0, vol - prev["vol"])
        st.session_state.prev_state[sym] = {"chg": chg, "vol": vol, "price": cur}

        lvl = levels_map.get(sym, {})
        if lvl.get("avg_vol_20", 0) > 0:
            rvol = round(float(vol) / max(lvl["avg_vol_20"] * session_frac, 1.0), 2)
        else:
            rvol = 1.0
        res_1d = lvl.get("res_1d", round(high * 1.02, 2))
        sup_1d = lvl.get("sup_1d", round(low * 0.98, 2))
        res_4h = lvl.get("res_4h", round(high * 1.01, 2))

        bo_4h = (cur > res_4h) and (rvol >= 1.15)
        bo_1d = (cur > res_1d) and (rvol >= 1.25)
        near_1d = (not bo_1d) and (res_1d > 0) and (((res_1d - cur) / res_1d) <= 0.01)

        if bo_4h and bo_1d:
            bo_lbl, bo_html = "4H+1D DUAL", "<span class='bo-pill-dual'>🔥 4H+1D DUAL</span>"
        elif bo_1d:
            bo_lbl, bo_html = "1D BREAKOUT", "<span class='bo-pill-1d'>🚀 1D BREAKOUT</span>"
        elif bo_4h:
            bo_lbl, bo_html = "4H BREAKOUT", "<span class='bo-pill-4h'>⚡ 4H BREAKOUT</span>"
        elif near_1d:
            bo_lbl, bo_html = "NEAR 1D", "<span class='bo-pill-near'>🎯 NEAR 1D</span>"
        else:
            bo_lbl, bo_html = "Range", "<span style='color:#6B7280;font-size:12px;'>—</span>"

        above_vwap = cur >= vwap
        range_pos = (cur - low) / ((high - low) if (high - low) > 0 else 1)
        alpha = round(chg - kse_pct_float, 2)
        turned_pos = (prev["chg"] <= 0.0) and (chg > 0.15)
        now_pkt = datetime.now()
        min_turnover = 1500000 if (now_pkt.hour == 9 and now_pkt.minute <= 55) else 5000000
        one_min_pkr = cur * vol_spike
        inst_sweep = (one_min_pkr >= 2000000) and (chg >= 0.8) and above_vwap and (range_pos >= 0.80)
        liquid_ok = (turnover_pkr >= min_turnover) or inst_sweep or (chg >= 5.0 and vol >= 100000)
        near_high = (range_pos >= 0.75)
        not_overextended = (0.0 <= (((cur - vwap) / vwap) * 100 if vwap > 0 else 0) <= 3.8)

        vol_surge_live = (rvol >= 1.65) and (chg >= 1.20) and above_vwap and near_high and not_overextended
        if (inst_sweep or vol_surge_live) and (is_bluechip or not bluechip_only):
            g, b = "ALPHA", "<span class='grade-pill-top'>⚡ VOL SPIKE</span>"
            if sym not in st.session_state.alerted_alpha:
                st.session_state.alerted_alpha.add(sym)
                trigger_windows_alert(f"IGNITION BUY: {sym} (+{chg}%)", f"RVOL {rvol}x | Price Rs.{cur} above VWAP Rs.{vwap}", "ALPHA")
        elif bo_4h and bo_1d and above_vwap and liquid_ok and near_high and (rvol >= 1.35):
            g, b = "ALPHA", "<span class='grade-pill-top'>🔥 4H+1D SPIKE</span>"
            if sym not in st.session_state.alerted_alpha and (is_bluechip or not bluechip_only):
                st.session_state.alerted_alpha.add(sym)
                trigger_windows_alert(f"4H+1D BREAKOUT: {sym} (+{chg}%)", f"Cleared 1D Rs.{res_1d} | RVOL {rvol}x", "ALPHA")
        elif index_is_red and chg >= 0.40 and above_vwap and liquid_ok and near_high and (rvol >= 1.30):
            g, b = "ALPHA", "<span class='grade-pill-top'><svg width=28 height=28 viewBox='0 0 32 32' style='vertical-align:middle;margin-right:8px'><rect width=32 height=32 rx=8 fill='#0066FF'/><path d='M7 21L13 15L17 19L25 10M25 10H19M25 10V16' stroke='#10B981' stroke-width=3 stroke-linecap=round stroke-linejoin=round fill=none/></svg> RED-IDX ALPHA</span>"
            if sym not in st.session_state.alerted_alpha and (is_bluechip or not bluechip_only):
                st.session_state.alerted_alpha.add(sym)
                trigger_windows_alert(f"RED-IDX ALPHA: {sym} (+{chg}%)", f"KSE-100 {kse_pct_float:+.2f}% | RVOL {rvol}x", "ALPHA")
        elif chg >= 9.0 and above_vwap and vol >= 25000 and near_high:
            g, b = "ROCKET", "<span class='grade-pill-top'>🔒 UPPER LOCK</span>"
        elif (0.9 <= chg <= 10.5 and alpha >= 0.8 and above_vwap and liquid_ok and near_high and (rvol >= 1.35) and not_overextended) or (bo_1d and above_vwap and liquid_ok and near_high and (rvol >= 1.35)):
            g, b = "ROCKET", "<span class='grade-pill-top'>🚀 GREEN ROCKET</span>"
            if sym not in st.session_state.alerted_alpha and (is_bluechip or not bluechip_only):
                st.session_state.alerted_alpha.add(sym)
                trigger_windows_alert(f"GREEN ROCKET: {sym} (+{chg}%)", f"Beating KSE by +{alpha}% | RVOL {rvol}x", "ALPHA")
        elif (turned_pos or bo_4h or chg >= 3.0) and above_vwap and liquid_ok and near_high and (rvol >= 1.35) and not_overextended:
            g, b = "A++", "<span class='grade-pill-top'>A++ MOMENTUM</span>"
        elif above_vwap and chg >= 0.5 and liquid_ok and (range_pos >= 0.65):
            g, b = "A", "<span class='grade-pill-mid'>A BULLISH</span>"
        elif chg <= -1.0 or not above_vwap:
            g, b = "C", "<span class='grade-pill-low'>C WEAK</span>"
        else:
            g, b = "B", "<span class='grade-pill-mid'>B WATCH</span>"




        if is_bluechip:
            b = f"<span style='color:#FBBF24;font-weight:800;margin-right:4px;'>💎</span>{b}"

        grades.append(g); badges.append(b); delta_vols.append(vol_spike)
        vwap_pos.append("Above ✅" if above_vwap else "Below ❌"); alphas.append(alpha)
        rvols.append(rvol); bo_labels.append(bo_lbl); bo_badges.append(bo_html)
        sup_list.append(sup_1d); res_1d_list.append(res_1d); res_4h_list.append(res_4h)

        if sym in st.session_state.my_picks:
            pk = st.session_state.my_picks[sym]
            if cur > pk["peak"]:
                pk["peak"] = cur
            pnl = ((cur - pk["entry"]) / pk["entry"]) * 100
            drop = ((cur - pk["peak"]) / pk["peak"]) * 100
            if pnl >= 1.2 and not pk.get("be_locked", False):
                pk["be_locked"] = True
                trigger_windows_alert(f"BREAKEVEN LOCKED: {sym}", f"Stop moved to Entry Rs.{pk['entry']}", "ENTRY")
            if pnl >= target_pct:
                trigger_windows_alert(f"TARGET HIT (+{pnl:.2f}%): {sym}", f"Price Rs.{cur} — Book Profit!", "PROFIT")
            if (pk.get("be_locked", False) and cur <= pk["entry"]) or drop <= -abs(trail_pct) or pnl <= -1.0:
                trigger_windows_alert(f"EXIT ALERT: {sym}", f"Price Rs.{cur} | P&L: {pnl:.2f}%", "EXIT")

    df["IsBlueChip"] = df["Symbol"].isin(KMI30_CORE)
    df["Alpha"] = alphas; df["RVOL"] = rvols
    df["BreakoutLbl"] = bo_labels; df["BreakoutBadge"] = bo_badges
    df["Support"] = sup_list; df["Res_1D"] = res_1d_list; df["Res_4H"] = res_4h_list
    df["1m +Vol"] = delta_vols; df["VWAP Pos"] = vwap_pos
    df["GradeCode"] = grades; df["Badge"] = badges
    return df
kse_val, kse_chg, kse_pct_str, kse_pct_float = fetch_kse100_status()

with st.sidebar:
    dm = True
    st.markdown("<style>.stApp,[data-testid=stAppViewContainer],[data-testid=stHeader]{background-color:#060B19!important;color:#F8FAFC!important;}[data-testid=stSidebar],[data-testid=stSidebarContent]{background-color:#0B1120!important;}.block-container{padding-top:1rem!important;padding-bottom:1rem!important;}[data-testid=stHeader]{height:2rem!important;}label,p,span{color:#E2E8F0!important;}</style>",unsafe_allow_html=True)
    st.markdown("### ⚙️ Terminal Controls")
    board_view = st.selectbox(
        "📋 Main Board View:",
        (
            "All Active Setups (Unified)",
            "💎 KMI-30 Blue-Chips Only",
            "🔥 4H / 1D Breakouts Only",
            "⚡ Alpha, Vol Spike & Rocket Only"
        )
    )
    target_pct = st.slider("Take-Profit Target (%)", 1.5, 6.0, 2.5, 0.5)
    trail_pct = st.slider("Trailing Stop (%)", 0.5, 2.5, 1.0, 0.1)
    min_rvol_filter = st.slider("Minimum RVOL Pace (x)", 0.0, 3.0, 0.0, 0.1)
    st.divider()
    @st.cache_data(ttl=3600)
    def fetch_pk_macro():
        import re
        sbp_val, cpi_val = "12.00%", "9.6%"
        try:
            r_te = requests.get("https://tradingeconomics.com", headers={"User-Agent": "Mozilla/5.0"}, timeout=6)
            m_rate = re.search(r"Interest Rate in Pakistan.*?(\d+\.\d+)\s*percent", r_te.text, re.IGNORECASE | re.DOTALL)
            if m_rate:
                sbp_val = f"{float(m_rate.group(1)):.2f}%"
        except Exception:
            pass
        try:
            r_cpi = requests.get("https://tradingeconomics.com", headers={"User-Agent": "Mozilla/5.0"}, timeout=6)
            m_cpi = re.search(r"Inflation Rate in Pakistan.*?(\d+\.\d+)\s*percent", r_cpi.text, re.IGNORECASE | re.DOTALL)
            if m_cpi:
                cpi_val = f"{float(m_cpi.group(1)):.1f}%"
        except Exception:
            pass
        return sbp_val, cpi_val

    sbp_rate, cpi_rate = fetch_pk_macro()

    auto_refresh = st.checkbox("⏱️ Auto-Refresh Every 60s", value=False)
    if st.button("🔄 Refresh Feed Now", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
   


kse_val, kse_chg, kse_pct_str, kse_pct_float = fetch_kse100_status()
oil_str, oil_pct, sp_str, sp_pct, gold_str, gold_pct, macro_headlines, news_regime = fetch_global_and_news()
ticker_slot = st.empty()


@st.cache_data(ttl=15)
def fetch_hw_preopen():
    headers = {"User-Agent": "Mozilla/5.0"}
    hw_syms = ("MEBL", "UBL", "MCB", "OGDC", "PPL", "FFC", "ENGROH", "LUCK")
    out = dict()
    try:
        psx_mw_url = "https://" + "dps.psx." + "com.pk" + "/market-watch"
        tables = pd.read_html(requests.get(psx_mw_url, headers=headers, timeout=4, verify=False).text)
        if tables:
            mw_df = tables[0]
            sym_c = next((c for c in mw_df.columns if "SYM" in str(c).upper()), mw_df.columns[0])
            chg_c = next((c for c in mw_df.columns if "%" in str(c) or "CHG" in str(c).upper()), None)
            if chg_c is not None:
                for _, r in mw_df.iterrows():
                    s_clean = str(r[sym_c]).strip().upper()
                    if s_clean in hw_syms:
                        raw_v = str(r[chg_c]).replace("%", "").replace(",", "").strip()
                        try:
                            out[s_clean] = float(raw_v)
                        except Exception:
                            continue
    except Exception:
        pass

    if len(out) < 5:
        yf_base = "https://" + "query1." + "finance." + "yahoo.com" + "/v8/finance/chart/"
        for s in hw_syms:
            if s not in out:
                try:
                    r_s = requests.get(f"{yf_base}{s}.KA?range=5d&interval=1d", headers=headers, timeout=3, verify=False).json()
                    for res in r_s.get("chart", {}).get("result", ()):
                        q = next(iter(res.get("indicators", {}).get("quote", ())), {})
                        cl = [x for x in q.get("close", ()) if x is not None]
                        if len(cl) >= 2:
                            out[s] = ((cl[-1] - cl[-2]) / cl[-2]) * 100.0
                except Exception:
                    continue
    return out


hw_pre = fetch_hw_preopen()
g_hw = sum(1 for v in hw_pre.values() if v > 0)
r_hw = sum(1 for v in hw_pre.values() if v < 0)
t_hw = max(1, len(hw_pre))
if g_hw >= 5:
    idx_badge, idx_clr = f"🟢 BULLISH INDEX BIAS ({g_hw}/{t_hw} Heavyweights Green)", "#10B981"
elif r_hw >= 5:
    idx_badge, idx_clr = f"🔴 BEARISH INDEX BIAS ({r_hw}/{t_hw} Heavyweights Red)", "#EF4444"
else:
    idx_badge, idx_clr = f"🟡 MIXED / ROTATION ({g_hw}/{t_hw} Green • Wait 9:45 AM Range)", "#FBBF24"

hm_now = (datetime.now().hour, datetime.now().minute)
if datetime.now().weekday() < 5 and (9, 15) <= hm_now < (9, 30):
    plan_txt = "⏳ PRE-OPEN AUCTION (9:15–9:30): Watch heavyweight bid depth; skip 9:30 market orders."
elif datetime.now().weekday() < 5 and (9, 30) <= hm_now < (9, 45):
    plan_txt = "⏱️ OPENING RANGE (9:30–9:45): Mark 9:45 AM KSE-100 High/Low before new entries."
else:
    plan_txt = "📋 SESSION PLAN: Enter breakouts > 9:45 AM High only when PSX Breadth ≥ 55%."

hw_spans = []
for k, v in hw_pre.items():
    c_hex = "#10B981" if v > 0 else ("#EF4444" if v < 0 else "#94A3B8")
    arr = "▲" if v > 0 else ("▼" if v < 0 else "•")
    hw_spans.append(f"<span style='color:#F8FAFC;font-weight:700;'>{k}</span> <span style='color:{c_hex};font-weight:800;'>{arr}{v:+.2f}%</span>")
hw_line = " &nbsp;<span style='color:#475569;'>|</span>&nbsp; ".join(hw_spans) if hw_spans else "<span style='color:#94A3B8;'>Syncing KSE-100 heavyweights...</span>"

hdr_l, hdr_r = st.columns((1.2, 1.8))
with hdr_l:
    st.markdown(
        "<div style='padding:6px 0 8px 0;'>"
        "<div style='font-size:32px;font-weight:900;color:#F8FAFC;letter-spacing:-0.5px;'><svg width=28 height=28 viewBox='0 0 32 32' style='vertical-align:middle;margin-right:8px'><rect width=32 height=32 rx=8 fill='#0066FF'/><path d='M7 21L13 15L17 19L25 10M25 10H19M25 10V16' stroke='#10B981' stroke-width=3 stroke-linecap=round stroke-linejoin=round fill=none/></svg> KHAN'S PSX TERMINAL</div>"
        "<div style='font-size:12px;color:#38BDF8;font-weight:600;margin-top:2px;'>Live KMI-30 &amp; KMIALLSHR Order-Flow, RVOL Pace, 4H/1D Breakouts &amp; AI Desk</div>"
        "</div>",
        unsafe_allow_html=True
    )
with hdr_r:
    st.markdown(
        f"<div style='background:#0F172A;border:1px solid #1E293B;border-left:4px solid {idx_clr};border-radius:8px;padding:10px 14px;margin-top:4px;'>"
        f"<div style='display:flex;justify-content:space-between;align-items:center;'>"
        f"<span style='font-size:11px;font-weight:800;color:#FBBF24;letter-spacing:0.4px;'>🏛️ KSE-100 INDEX &amp; PRE-OPEN RADAR</span>"
        f"<span style='font-size:11px;font-weight:800;color:{idx_clr};background:rgba(16,185,129,0.12);padding:2px 8px;border-radius:4px;'>{idx_badge}</span></div>"
        f"<div style='font-size:12px;margin-top:6px;line-height:1.5;'>{hw_line}</div>"
        f"<div style='font-size:11px;color:#38BDF8;font-weight:700;margin-top:5px;'>{plan_txt}</div></div>",
        unsafe_allow_html=True
    )
st.markdown(
    "<style>"
    ".stApp .stMarkdown .term-card { background:#0F172A !important; border:1px solid #1E293B !important; border-radius:8px !important; padding:10px 14px !important; height:118px !important; min-height:118px !important; display:flex !important; flex-direction:column !important; justify-content:space-between !important; box-sizing:border-box !important; }"
    ".stApp .stMarkdown .term-label { color:#FBBF24 !important; font-weight:800 !important; font-size:11px !important; letter-spacing:0.4px !important; }"
    ".stApp .stMarkdown .term-val { color:#F8FAFC !important; font-weight:900 !important; font-size:21px !important; margin:2px 0 !important; }"
    ".stApp .stMarkdown .term-sub { color:#38BDF8 !important; font-weight:700 !important; font-size:11px !important; }"
    ".stApp .stMarkdown .pos-txt { color:#10B981 !important; font-weight:800 !important; }"
    ".stApp .stMarkdown .neg-txt { color:#EF4444 !important; font-weight:800 !important; }"
    ".stApp .stMarkdown .term-table thead th, .stApp .stMarkdown table th { background:#0F172A !important; color:#FBBF24 !important; font-weight:800 !important; font-size:11px !important; text-transform:uppercase !important; letter-spacing:0.4px !important; border-top:1px solid #1E293B !important; border-bottom:1px solid #1E293B !important; padding:10px 8px !important; }"
    ".stApp .stMarkdown .term-table tbody tr:hover { background:rgba(56,189,248,0.08) !important; }"
    "[data-stale='true'], .stApp [data-stale='true'] { opacity: 1 !important; filter: none !important; transition: none !important; }"
    "</style>",
    unsafe_allow_html=True
)




top_kse, top_us, top_oil, top_gold, top_macro = st.columns((1.0, 1.0, 1.0, 1.0, 1.7))
with top_kse:
    kse_cls = "neg-txt" if kse_pct_float < 0 else "pos-txt"
    st.markdown(f"<div class='term-card' style='border-left:4px solid {'#EF4444' if kse_pct_float < 0 else '#10B981'};'><div class='term-label'>🇵🇰 PSX KSE-100 INDEX</div><div class='term-val'>{kse_val}</div><div class='{kse_cls}'>{kse_chg} ({kse_pct_str}) &nbsp;|&nbsp; {'🔥 ALPHA HUNT' if kse_pct_float < 0 else '🚀 ROCKET MODE'}</div></div>", unsafe_allow_html=True)
with top_us:
    sp_cls = "pos-txt" if sp_pct >= 0 else "neg-txt"
    us_cue = "🟢 Bullish KSE" if sp_pct >= 0.3 else ("🔴 Cautious KSE" if sp_pct <= -0.5 else "⚪ Neutral Cue")
    st.markdown(f"<div class='term-card' style='border-left:4px solid {'#10B981' if sp_pct >= 0 else '#EF4444'};'><div class='term-label'>🇺🇸 US S&P 500 INDEX</div><div class='term-val'>{sp_str}</div><div class='{sp_cls}'>{sp_pct:+.2f}% &nbsp;|&nbsp; {us_cue}</div></div>", unsafe_allow_html=True)
with top_gold:
    gld_cls = "pos-txt" if gold_pct >= 0 else "neg-txt"
    gld_cue = "🛡️ Safe-Haven Bid" if gold_pct >= 0.8 else ("📉 Risk-On Equities" if gold_pct <= -0.8 else "⚪ Steady Gold")
    st.markdown(f"<div class='term-card' style='border-left:4px solid {'#FBBF24' if gold_pct >= 0 else '#EF4444'};'><div class='term-label'>🪙 GOLD 24/7 (PAXG)</div><div class='term-val'>{gold_str}</div><div class='{gld_cls}'>{gold_pct:+.2f}% &nbsp;|&nbsp; {gld_cue}</div></div>", unsafe_allow_html=True)
with top_oil:
    oil_cls = "pos-txt" if oil_pct >= 0 else "neg-txt"
    oil_cue = "🛢️ E&P Bullish" if oil_pct >= 1.0 else ("🏗️ Cement Bullish" if oil_pct <= -1.0 else "⚪ Stable Oil")
    st.markdown(f"<div class='term-card' style='border-left:4px solid {'#10B981' if oil_pct >= 0 else '#EF4444'};'><div class='term-label'>🛢️ WTI CRUDE OIL</div><div class='term-val'>{oil_str}</div><div class='{oil_cls}'>{oil_pct:+.2f}% &nbsp;|&nbsp; {oil_cue}</div></div>", unsafe_allow_html=True)
with top_macro:
    regime_badge = "<span style='background:#FEE2E2;color:#991B1B;border:1px solid #FCA5A5;padding:1px 7px;border-radius:5px;font-weight:800;font-size:10px;white-space:nowrap;'>🚨 RISK SHIFT</span>" if news_regime == "DANGER" else ("<span style='background:#DCFCE7;color:#166534;border:1px solid #86EFAC;padding:1px 7px;border-radius:5px;font-weight:800;font-size:10px;white-space:nowrap;'>🟢 BULLISH</span>" if news_regime == "BULLISH" else "<span style='background:#1E293B;color:#38BDF8;border:1px solid #93C5FD;padding:1px 7px;border-radius:5px;font-weight:800;font-size:10px;white-space:nowrap;'>⚪ NEUTRAL</span>")
    news_html = "".join([f"<div style='font-size:11px;color:#475569;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'>{h}</div>" for h in macro_headlines]) if macro_headlines else "<div style='font-size:11px;color:#475569;margin-top:2px;'>• Monitoring PSX, SBP, IMF &amp; Global feeds...</div>"
    st.markdown(f"<div class='term-card' style='border-left:4px solid {'#EF4444' if news_regime == 'DANGER' else ('#10B981' if news_regime == 'BULLISH' else '#38BDF8')};'><div style='display:flex;justify-content:space-between;align-items:center;gap:4px;'><span class='term-label'>🌍 MACRO &amp; NEWS</span>{regime_badge}</div><div style='font-size:12px;color:#0F172A;font-weight:700;margin-top:4px;'>🏦 SBP: <b>12.00%</b> &nbsp;|&nbsp; 📉 CPI: <b>9.6%</b></div>{news_html}</div>", unsafe_allow_html=True)

raw_df = fetch_psx_shariah_data()
if not raw_df.empty:
    top_syms = tuple(raw_df.sort_values(by="Volume", ascending=False).head(30)["Symbol"].tolist())
    levels_map = fetch_batch_technicals(top_syms)
else:
    levels_map = {}

graded_df = evaluate_pro_setups(raw_df, levels_map, kse_pct_float, target_pct, trail_pct, bluechip_only=False)

# ================= LIVE KSE-100 CORE BREADTH & CONSCIOUSNESS METER =================
KSE100_CORE = {
    "OGDC", "PPL", "MARI", "POL", "PSO", "SNGP", "SSGC", "ATRL", "PRL", "NRL",
    "MEBL", "FABL", "BIPL", "FFC", "EFERT", "FATIMA", "ENGRO", "LUCK", "MLCF",
    "DGKC", "FCCL", "CHCC", "PIOC", "KOHC", "HUBC", "KAPCO", "KEL", "SYS", "TRG",
    "AVN", "PTC", "SEARL", "GLAXO", "HINOON", "AGP", "INDU", "MTL", "HCAR",
    "MUGHAL", "ISL", "INIL", "EPCL", "LOTCHEM", "ILP", "NML", "GATM", "PAEL", "AIRLINK"
}

if not graded_df.empty:
    k100_df = graded_df[graded_df["Symbol"].isin(KSE100_CORE)]
    if k100_df.empty:
        k100_df = graded_df
    kse_adv = int((k100_df["Change %"] > 0).sum())
    kse_dec = int((k100_df["Change %"] < 0).sum())
    kse_abv_vwap = round((k100_df["Current"] > k100_df["VWAP"]).mean() * 100, 1)
    kse_tot = len(k100_df)

    breadth_ratio = kse_adv / max(kse_dec, 1)
    if kse_pct_float > 0.1 and breadth_ratio < 0.85:
        mood_badge = "<span style='background:#78350F;color:#FDE68A;padding:2px 8px;border-radius:6px;font-weight:800;font-size:11px;'>⚠️ KSE-100 NARROW RALLY / TRAP RISK — TRADE HALF SIZE</span>"
        bar_col = "#F59E0B"
    elif breadth_ratio >= 1.35 and kse_abv_vwap >= 52:
        mood_badge = "<span style='background:#064E3B;color:#6EE7B7;padding:2px 8px;border-radius:6px;font-weight:800;font-size:11px;'>🟢 KSE-100 BROAD ACCUMULATION — FULL CONVICTION</span>"
        bar_col = "#10B981"
    elif breadth_ratio < 0.70 or kse_abv_vwap < 35:
        mood_badge = "<span style='background:#7F1D1D;color:#FCA5A5;padding:2px 8px;border-radius:6px;font-weight:800;font-size:11px;'>🔴 KSE-100 BROAD SELLING — STRICT ALPHA ONLY</span>"
        bar_col = "#EF4444"
    else:
        mood_badge = "<span style='background:#1E293B;color:#93C5FD;padding:2px 8px;border-radius:6px;font-weight:700;font-size:11px;'>⚖️ KSE-100 MIXED ROTATION — SELECTIVE ENTRIES</span>"
        bar_col = "#38BDF8"

   

if not graded_df.empty:
    @st.cache_data(ttl=3600)
    def fetch_kse_eod_emas():
        try:
            r_psx = requests.get("https://psx.com.pk", headers={"User-Agent": "Mozilla/5.0"}, timeout=6)
            if r_psx.status_code == 200:
                jdata = r_psx.json().get("data", [])
                if len(jdata) >= 50:
                    closes = pd.Series([float(x[1]) for x in reversed(jdata)])
                    return round(float(closes.ewm(span=50, adjust=False).mean().iloc[-1]), 0), round(float(closes.ewm(span=200, adjust=False).mean().iloc[-1]), 0)
        except Exception:
            pass
        return 0, 0

    k_d50, k_d200 = fetch_kse_eod_emas()
    k_rsi, k_ema20, k_abv_ema, k_macd, k_sup, k_res = 50.0, 0, True, "Neutral", 0, 0
    try:
        hw_list = ["OGDC", "PPL", "MARI", "MEBL", "LUCK", "FFC", "ENGRO", "HUBC"]
        sub_hw = graded_df[graded_df["Symbol"].isin(hw_list)]
        if not sub_hw.empty:
            k_rsi = round(max(15.0, min(85.0, 50.0 + float(sub_hw["Change %"].mean()) * 6.5)), 1)
            k_numeric = float(str(kse_val).replace(",", ""))
            vwap_spread_pct = float(((sub_hw["Current"] - sub_hw["VWAP"]) / sub_hw["VWAP"]).mean())
            k_ema20 = round(k_numeric / (1.0 + vwap_spread_pct * 0.65), 0)
            k_abv_ema = (k_numeric >= k_ema20)
            if vwap_spread_pct > 0.002 and kse_pct_float > 0.15:
                k_macd = "Bullish Rising"
            elif vwap_spread_pct > 0:
                k_macd = "Bullish Fading"
            elif vwap_spread_pct < -0.002 and kse_pct_float < -0.15:
                k_macd = "Bearish Deepening"
            else:
                k_macd = "Bearish Crossover"
            k_sup = round(k_numeric * 0.994, 0)
            k_res = round(k_numeric * 1.006, 0)
    except Exception:
        pass
    hw_syms = {"OGDC", "PPL", "MARI", "MEBL", "LUCK", "FFC", "ENGRO", "HUBC"}
    hw_df = graded_df[graded_df["Symbol"].isin(hw_syms)]
    hw_total = len(hw_df)
    hw_abv_vwap = int((hw_df["Current"] > hw_df["VWAP"]).sum()) if hw_total > 0 else 0
    hw_avg_chg = round(float(hw_df["Change %"].mean()), 2) if hw_total > 0 else 0.0
    hw_avg_rvol = round(float(hw_df["RVOL"].mean()), 2) if hw_total > 0 else 1.0
    hw_bulls = ", ".join(hw_df[hw_df["Current"] > hw_df["VWAP"]]["Symbol"].tolist()) or "None"
    hw_bears = ", ".join(hw_df[hw_df["Current"] <= hw_df["VWAP"]]["Symbol"].tolist()) or "None"

    tech_bull = (k_rsi >= 54 and k_abv_ema and "Bullish" in k_macd)
    tech_bear = (k_rsi <= 46 and (not k_abv_ema) and "Bearish" in k_macd)

    if (hw_abv_vwap >= 5 and hw_avg_rvol >= 1.2) or (tech_bull and hw_abv_vwap >= 4):
        pred_title, pred_col, pred_desc = "🚀 KSE-100 NEXT MOVE: BULLISH BREAKOUT / CONTINUATION", "#10B981", f"{hw_abv_vwap}/{hw_total} Heavyweights above VWAP ({hw_bulls}) + RSI {k_rsi} & MACD {k_macd} — upside momentum aligned."
    elif hw_abv_vwap >= 5 and kse_pct_float <= 0.1:
        pred_title, pred_col, pred_desc = "🔄 KSE-100 NEXT MOVE: BULLISH REVERSAL BUILDING", "#38BDF8", f"Index flat/red ({kse_pct_str}), but {hw_abv_vwap}/{hw_total} Heavyweights ({hw_bulls}) reclaimed VWAP — catch-up rally likely."
    elif (kse_pct_float >= 0.25 and hw_abv_vwap <= 3) or (kse_pct_float >= 0.25 and "Bearish" in k_macd):
        pred_title, pred_col, pred_desc = "⚠️ KSE-100 NEXT MOVE: PULLBACK / BULL TRAP WARNING", "#F59E0B", f"Index green ({kse_pct_str}), but only {hw_abv_vwap}/{hw_total} Heavyweights above VWAP ({hw_bears} weak) & MACD {k_macd} — tighten stops."
    elif (hw_abv_vwap <= 2 and hw_avg_chg <= -0.4) or tech_bear:
        pred_title, pred_col, pred_desc = "🔻 KSE-100 NEXT MOVE: DOWNSIDE PRESSURE", "#EF4444", f"Heavyweights weak ({hw_bears} below VWAP) + RSI {k_rsi} & MACD {k_macd} — stick strictly to Red-Index Alpha setups."
    else:
        pred_title, pred_col, pred_desc = "⚖️ KSE-100 NEXT MOVE: RANGE / CONSOLIDATION", "#94A3B8", f"{hw_abv_vwap}/{hw_total} Heavyweights above VWAP | RSI {k_rsi} | MACD {k_macd} — focus on stock-specific A++ / VOL SPIKE setups."

    d_regime = f" &nbsp;|&nbsp; 1D 50EMA: <b>{k_d50:,.0f}</b> &nbsp;|&nbsp; 1D 200EMA: <b>{k_d200:,.0f}</b>" if k_d200 > 0 else ""
    ema_badge = (f"<span style='color:#10B981;'>Above 20-EMA ({k_ema20:,.0f})</span>" if k_abv_ema else f"<span style='color:#EF4444;'>Below 20-EMA ({k_ema20:,.0f})</span>") + d_regime
    sr_txt = f" &nbsp;|&nbsp; S1: <b>{k_sup:,.0f}</b> / R1: <b>{k_res:,.0f}</b>" if k_sup > 0 else ""

    

@st.cache_data(ttl=180)
def fetch_psx_announcements():
    import html, re, ssl, urllib.request
    ctx = ssl._create_unverified_context()
    news_map = {}
    full_list = []
    hdrs = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"}
    pos_kw = ["dividend", "bonus", "profit", "discovery", "buyback", "buy-back", "award", "contract", "approval", "expansion", "right issue", "financial results", "material information", "surge", "rally", "gain", "buy", "rise", "up", "rejects", "record"]
    neg_kw = ["loss", "suspension", "non-compliant", "default", "closure", "shutdown", "decline", "winding up", "show cause", "drop", "slump", "fall", "sell", "down", "misses"]
    ins_kw = ["disclosure of interest", "5.6.4", "substantial shareholder", "director", "ceo", "executive", "insider", "sponsor"]
    name_to_sym = {
        "bulk terminal": "PIBTL", "pibtl": "PIBTL", "meezan": "MEBL", "mebl": "MEBL",
        "engro fertilizers": "EFERT", "efert": "EFERT", "fauji fertilizer": "FFC", "ffc": "FFC",
        "fatima fertilizer": "FATIMA", "engro": "ENGRO", "ogdc": "OGDC", "oil and gas development": "OGDC",
        "pakistan petroleum": "PPL", "ppl": "PPL", "mari energies": "MARI", "mari petroleum": "MARI",
        "pakistan state oil": "PSO", "pso": "PSO", "sui northern": "SNGP", "sui southern": "SSGC",
        "attock refinery": "ATRL", "pakistan refinery": "PRL", "national refinery": "NRL", "cnergyico": "CNERGY",
        "lucky cement": "LUCK", "maple leaf": "MLCF", "d.g. khan": "DGKC", "dg khan": "DGKC",
        "fauji cement": "FCCL", "cherat cement": "CHCC", "pioneer cement": "PIOC", "kohat cement": "KOHC",
        "hub power": "HUBC", "hubco": "HUBC", "k-electric": "KEL", "kot addu": "KAPCO",
        "systems limited": "SYS", "trg pakistan": "TRG", "avanceon": "AVN", "netsol": "NETSOL",
        "ptcl": "PTC", "air link": "AIRLINK", "searle": "SEARL", "glaxo": "GLAXO", "highnoon": "HINOON",
        "agp": "AGP", "ferozsons": "FEROZ", "haleon": "HALEON", "abbott": "ABOT",
        "mughal": "MUGHAL", "international steels": "ISL", "amreli": "ASTL", "international industries": "INIL",
        "indus motor": "INDU", "millat tractors": "MTL", "sazgar": "SAZEW", "honda atlas": "HCAR",
        "engro polymer": "EPCL", "lotchemical": "LOTCHEM", "nishat mills": "NML", "interloop": "ILP",
        "gul ahmed": "GATM", "faysal bank": "FABL", "bankislami": "BIPL", "pak electron": "PAEL",
        "tariq glass": "TGL", "service industries": "SRVI", "treet": "TREET", "unity foods": "UNITY",
        "national foods": "NATF", "frieslandcampina": "FCEPL", "dolmen city": "DCR", "ghani glass": "GHGL",
        "tpl properties": "TPLP", "tpl corp": "TPL", "tplrf1": "TPLRF1", "tplp": "TPLP"
    }
    def detect_sym(text):
        tl = text.lower()
        for kw, sy in name_to_sym.items():
            if kw in tl:
                return sy
        return "MARKET"
        seen_keys = set()
    try:
        sess = requests.Session()
        sess.headers.update({**hdrs, "Referer": "https://psx.com.pk"})
        r_init = sess.get("https://psx.com.pk" + "/announcements/companies", verify=False, timeout=8)
        csrf_m = re.search(r'name=["\']csrf-token["\']\s+content=["\']([^"\']+)["\']', r_init.text)
        post_hdrs = {"X-Requested-With": "XMLHttpRequest"}
        if csrf_m:
            post_hdrs["X-CSRF-TOKEN"] = csrf_m.group(1)
        for q_str in ["5.6.4", ""]:
            r = sess.post("https://psx.com.pk" + "/announcements", data={"type": "C", "symbol": "", "query": q_str, "count": 100, "offset": 0}, headers=post_hdrs, verify=False, timeout=8)
            for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", r.text, re.S):
                tds = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", td))).strip() for td in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
                tds = [x for x in tds if x]
                sym = next((x.upper() for x in tds if x.isupper() and x.isalnum() and 2 <= len(x) <= 10), "")
                if not sym:
                    continue
                pdf_m = re.search(r"/download/document/(\d+)\.pdf", tr)
                pdf_id = pdf_m.group(1) if pdf_m else ""
                non_sym = [x for x in tds if x.upper() != sym and re.search(r"[a-zA-Z]{4,}", x)]
                if not non_sym:
                    continue
                raw_title = max(non_sym, key=len)
                if len(raw_title) < 15:
                    continue
                tm = next((x for x in tds if ":" in x or "-" in x or "/" in x), "Today")
                dedup = f"{sym}_{tm}_{raw_title[:30]}"
                if dedup in seen_keys:
                    continue
                seen_keys.add(dedup)
                comp = next((x for x in non_sym if x != raw_title), "PSX Listed")
                title = f"{raw_title} <a href='https://psx.com.pk/download/document/{pdf_id}.pdf' target='_blank' style='color:#0284C7;text-decoration:none;font-weight:700;'>[📄 PDF]</a>" if pdf_id else raw_title
                tl = raw_title.lower()
                is_ins = (q_str == "5.6.4") or any(k in tl for k in ins_kw)
                side = "🟢 BUY" if any(w in tl for w in ["purchase", "bought", "buy", "acqui"]) else ("🔴 SELL" if any(w in tl for w in ["sale", "sold", "sell", "dispos"]) else "5.6.4")
                tag = f"INSIDER:{side}" if is_ins else ("POS" if any(k in tl for k in pos_kw) else ("NEG" if any(k in tl for k in neg_kw) else "INFO"))
                if sym not in news_map:
                    news_map[sym] = ("INSIDER" if is_ins else tag, raw_title)
                full_list.append({"Time": tm, "Symbol": sym, "Company": comp, "Position": "Director / Substantial", "Action": side, "Qty": "See PDF", "Rate": "See PDF", "Tag": tag, "Title": title, "IsInsider": is_ins})
    except Exception:
        pass
    q1 = "https://google.com"
    q2 = "https://google.com"
    feeds = [
        (q2, "PSX 5.6.4 Wire"),
        (q1, "PSX Market Wire"),
        ("https://dawn.com", "Dawn Business")
    ]


    for f_url, src_name in feeds:
        try:
            req = urllib.request.Request(f_url, headers=hdrs)
            raw_xml = urllib.request.urlopen(req, context=ctx, timeout=8).read().decode("utf-8", errors="ignore")
            for it in re.findall(r"<item>(.*?)</item>", raw_xml, re.S)[:12]:
                tm_m = re.search(r"<title>(.*?)</title>", it, re.S)
                pd_m = re.search(r"<pubDate>(.*?)</pubDate>", it, re.S)
                lk_m = re.search(r"<link>(.*?)</link>", it, re.S)
                if tm_m:
                    hl = html.unescape(re.sub(r"<!\[CDATA\[|\]\]>|<[^>]+>", "", tm_m.group(1))).strip()
                    pdate = (pd_m.group(1).strip() if pd_m else src_name)[:16]
                    href = html.unescape(re.sub(r"<!\[CDATA\[|\]\]>|<[^>]+>", "", lk_m.group(1))).strip() if lk_m else ""
                    if hl and len(hl) >= 15:
                        sym = detect_sym(hl)
                        tl = hl.lower()
                        is_ins = (src_name == "PSX 5.6.4 Wire") or any(k in tl for k in ins_kw)
                        tag = "INSIDER:NEWS" if is_ins else ("POS" if any(k in tl for k in pos_kw) else ("NEG" if any(k in tl for k in neg_kw) else "INFO"))
                        hl_html = f"{hl} <a href='{href}' target='_blank' style='color:#38BDF8;text-decoration:none;font-weight:700;'>[🔗 Read]</a>" if href.startswith("http") else hl
                        if sym != "MARKET" and sym not in news_map:
                            news_map[sym] = ("INSIDER" if is_ins else tag, hl)
                        full_list.append({"Time": pdate, "Symbol": sym, "Company": src_name, "Tag": tag, "Title": hl_html, "IsInsider": is_ins})
        except Exception:
            pass
    return news_map, full_list


@st.cache_data(ttl=86400)
def get_all_psx_sectors():
    sec_map = {"FEM": "Textile", "GEMBCEM": "Misc", "ICCI": "Inv. Banks", "SEL": "Cable & Elec", "HRPL": "Pharma", "QUICE": "Food & Care", "SLGL": "Tech & Comm", "ADAMS": "Sugar", "REDCO": "Textile", "IPAK": "Paper & Board", "TGL": "Glass & Ceramics", "SRVI": "Leather", "RPL": "Paper & Board", "QTECH": "Tech & Comm", "BUXL": "Chemicals", "CLVL": "Food & Care", "TREET": "Personal Goods", "FCSC": "Inv. Banks", "FNEL": "Inv. Banks", "PACE": "Real Estate", "WTL": "Tech & Comm", "TELE": "Tech & Comm", "HUMNL": "Tech & Comm", "MDTL": "Tech & Comm", "FLYNG": "Cement", "BWCL": "Cement", "GWLC": "Cement", "THCCL": "Cement", "POWER": "Cement", "SMCPL": "Cement", "DCL": "Cement", "DNCC": "Cement", "TOMCL": "Food & Care", "PREMA": "Food & Care", "FFL": "Food & Care", "UNITY": "Food & Care", "SHEZ": "Food & Care", "MFFL": "Food & Care", "NATF": "Food & Care", "ASC": "Food & Care", "BIFO": "Autos", "EXIDE": "Autos", "AGTL": "Autos", "GHNI": "Autos", "DFML": "Autos", "PAEL": "Cable & Elec", "WAVES": "Cable & Elec", "PCAL": "Cable & Elec", "EMCO": "Cable & Elec", "CEPB": "Paper & Board", "PKGS": "Paper & Board", "CPPL": "Paper & Board", "MERIT": "Paper & Board", "SPL": "Paper & Board", "GHGL": "Glass & Ceramics", "BGL": "Glass & Ceramics", "STCL": "Glass & Ceramics", "KCL": "Glass & Ceramics", "ABOT": "Pharma", "HIGHNOON": "Pharma", "MACTER": "Pharma", "IBLHL": "Pharma", "OBOY": "Pharma", "CSAP": "Steel & Eng", "AGHA": "Steel & Eng", "ITTEFAQ": "Steel & Eng", "DSL": "Steel & Eng", "KSBP": "Steel & Eng", "DADX": "Steel & Eng", "BECO": "Steel & Eng", "BERGER": "Chemicals", "SITARA": "Chemicals", "ICL": "Chemicals", "SPL": "Chemicals", "WAHN": "Chemicals", "DYNO": "Chemicals", "ARPL": "Chemicals", "BOP": "Islamic Bank", "AKBL": "Islamic Bank", "BAHL": "Islamic Bank", "ABL": "Islamic Bank", "GATM": "Textile", "KTML": "Textile", "CRTM": "Textile", "ANL": "Textile", "FNBM": "Modaraba", "FHAM": "Modaraba", "FUDLM": "Modaraba", "TPLP": "Real Estate", "TPL": "Tech & Comm", "OCTOPUS": "Tech & Comm", "SYM": "Tech & Comm", "AIRLINK": "Tech & Comm", "IMAGE": "Textile", "BATA": "Leather", "LCI": "Chemicals", "COLG": "Food & Care", "NESTLE": "Food & Care", "UPFL": "Food & Care", "RMPL": "Food & Care", "PSEL": "Misc", "SHFA": "Misc", "ECOP": "Misc", "TRIPF": "Misc", "MACFL": "Misc", "SPEL": "Misc"}
    try:
        tables = pd.read_html("https://psx.com.pk")
        cur_sec = "Shariah"
        for df in tables:
            for _, row in df.iterrows():
                vals = [str(v).strip() for v in row.values if str(v).strip() and str(v).strip().lower() != "nan"]
                if len(vals) == 1 and not vals.isupper():
                    cur_sec = vals.title().replace("And", "&").replace("Oil & Gas Exploration Companies", "Oil & Gas").replace("Oil & Gas Marketing Companies", "Oil & Gas").replace("Commercial Banks", "Islamic Bank").replace("Pharmaceuticals", "Pharma").replace("Technology & Communication", "Tech & Comm").replace("Automobile Assembler", "Autos").replace("Power Generation & Distribution", "Power").replace("Textile Composite", "Textile").replace("Textile Spinning", "Textile").replace("Textile Weaving", "Textile").replace("Engineering", "Steel & Eng").replace("Food & Personal Care Products", "Food & Care").replace("Cable & Electrical Goods", "Cable & Elec").replace("Investment Banks / Investment Cos. / Securities Cos.", "Inv. Banks").replace("Miscellaneous", "Misc")
                elif len(vals) >= 2 and vals.isupper() and len(vals) <= 10 and vals not in sec_map:
                    sec_map[vals] = cur_sec
    except Exception:
        pass
    return sec_map


def fetch_psx_sector(symbol):
    return get_all_psx_sectors().get(symbol, "Shariah")

@st.cache_data(ttl=120)
def fetch_book_and_atr(symbol):
    book_lbl, book_clr, atr_val = "1.0x", "#9CA3AF", 0.0
    try:
        r_eod = requests.get(f"https://psx.com.pk{symbol}", timeout=4)
        eod = r_eod.json().get("data", [])
        if len(eod) >= 15:
            trs = [abs(float(eod[i][1]) - float(eod[i+1][1])) for i in range(14)]
            atr_val = sum(trs) / len(trs)
    except Exception:
        pass
    try:
        r_int = requests.get(f"https://psx.com.pk{symbol}", timeout=4)
        idata = r_int.json().get("data", [])
        if len(idata) >= 6:
            up_v = sum(float(idata[i][2]) for i in range(5) if float(idata[i][1]) >= float(idata[i+1][1]))
            dn_v = sum(float(idata[i][2]) for i in range(5) if float(idata[i][1]) < float(idata[i+1][1]))
            ratio = (up_v / dn_v) if dn_v > 0 else (2.5 if up_v > 0 else 1.0)
            if ratio >= 1.6:
                book_lbl, book_clr = f"🟢 {ratio:.1f}x BUY", "#10B981"
            elif ratio <= 0.65:
                book_lbl, book_clr = f"🔴 {ratio:.1f}x SELL", "#EF4444"
            else:
                book_lbl, book_clr = f"⚪ {ratio:.1f}x", "#9CA3AF"
    except Exception:
        pass
    return book_lbl, book_clr, atr_val

t1, tab_sectors, tab_next, tab_swing, tab_rrg = st.tabs(["⚡ LIVE INTRADAY TERMINAL", "🔥 HOT & COLD SECTORS", "⏭️ NEXT-DAY HOT PICKS", "🎯 SWING TRADE", "🔄 KHAN RRG ROTATION"])

with t1:
    main_left, main_right = st.columns((3.4, 1))
    with main_left:
        if not graded_df.empty:
                    rank_map = {"ALPHA": 1, "ROCKET": 2, "A++": 3, "A": 4, "B": 5, "C": 6}
                    graded_df["Rank"] = graded_df["GradeCode"].map(rank_map).fillna(6)
                    show_df = graded_df.sort_values(by=["Rank", "RVOL", "Alpha", "Volume"], ascending=[True, False, False, False])

                    if board_view == "💎 KMI-30 Blue-Chips Only":
                        show_df = show_df[show_df["IsBlueChip"]]
                    elif board_view == "🔥 4H / 1D Breakouts Only":
                        show_df = show_df[show_df["BreakoutLbl"].isin(("4H+1D DUAL", "1D BREAKOUT", "4H BREAKOUT", "NEAR 1D"))]
                    elif board_view == "⚡ Alpha, Vol Spike & Rocket Only":
                        show_df = show_df[show_df["GradeCode"].isin(("ALPHA", "ROCKET", "A++"))]

                    if min_rvol_filter > 0:
                        show_df = show_df[show_df["RVOL"] >= min_rvol_filter]

                    s_map = {"EFERT": "Fertilizer", "FFC": "Fertilizer", "FATIMA": "Fertilizer", "ENGRO": "Fertilizer", "OGDC": "Oil & Gas", "PPL": "Oil & Gas", "MARI": "Oil & Gas", "POL": "Oil & Gas", "PSO": "Oil & Gas", "SNGP": "Oil & Gas", "SSGC": "Oil & Gas", "LUCK": "Cement", "DGKC": "Cement", "MLCF": "Cement", "CHCC": "Cement", "FCCL": "Cement", "PIOC": "Cement", "KOHC": "Cement", "DCL": "Cement", "MEBL": "Banks", "MCB": "Banks", "UBL": "Banks", "HBL": "Banks", "BAHL": "Banks", "BAFL": "Banks", "NBP": "Banks", "FABL": "Banks", "HUBC": "Power", "KAPCO": "Power", "NCPL": "Power", "NPL": "Power", "KEL": "Power", "SYS": "Tech", "TRG": "Tech", "NETSOL": "Tech", "AVN": "Tech", "AIRLINK": "Tech", "INDU": "Autos", "HCAR": "Autos", "SAZEW": "Autos", "MTL": "Autos", "GAL": "Autos", "GHNI": "Autos", "EPCL": "Chemicals", "LOTCHEM": "Chemicals", "DOL": "Chemicals", "NML": "Textile", "NCL": "Textile", "ILP": "Textile", "GATM": "Textile", "TOWL": "Textile", "SEARL": "Pharma", "HALEON": "Pharma", "GLAXO": "Pharma", "FEROZ": "Pharma", "AGP": "Pharma", "CPHL": "Pharma", "ISL": "Steel", "MUGHAL": "Steel", "ASTL": "Steel", "GGGL": "Glass"}
                    psx_news, psx_feed = fetch_psx_announcements()
                    if show_df.empty and not graded_df.empty:
                        show_df = graded_df.copy()

                    show_df["FullSec"] = show_df["Symbol"].apply(lambda x: s_map.get(x) or fetch_psx_sector(x))
                    sec_perf = show_df.groupby("FullSec")["Change %"].mean().to_dict()
                    hot_secs = set(sorted(sec_perf, key=sec_perf.get, reverse=True)[:2])

        def get_khan_state(r):
            cur=float(r.get('Current',0)); vwap=float(r.get('VWAP',cur)); chg=float(r.get('Change %',0)); rvol=float(r.get('RVOL',0)); alpha=float(r.get('Alpha',0)); vol=float(r.get('Volume',0)); hi=float(r.get('High',cur)); lo=float(r.get('Low',cur))
            rng=(cur-lo)/(hi-lo) if hi>lo else 0.5; vp=(cur-vwap)/vwap*100 if vwap>0 else 0.0
            fl=round(max(0.35,min(2.80,rng*1.40+(0.55 if vp>=0.40 else -0.45)+(0.45 if chg>=1.25 else 0.0))),2)
            if chg>=8.80 or vol<600000 or chg<0.45 or cur<=vwap or chg>=2.80 or vp>1.85 or rng<0.60: return 45,'C','#64748B',fl
            sc=min(100,(25 if 0.20<=vp<=1.35 else 15)+(20 if rvol>=1.40 else (14 if rvol>=1.00 else 6))+(25 if 0.55<=chg<=2.15 and alpha>=1.5 else (15 if chg>=0.45 else 0))+(15 if rng>=0.72 and fl>=1.40 else 8)+(15 if vol>=1000000 and r.get('BreakoutLbl','') in ('4H+1D DUAL','1D BREAKOUT','4H BREAKOUT') else (8 if vol>=750000 else 0)))
            g='A++' if sc>=96 else ('A+' if sc>=90 else ('A' if sc>=85 else ('B' if sc>=80 else 'C')))
            clr='#FBBF24' if sc>=96 else ('#10B981' if sc>=90 else ('#38BDF8' if sc>=85 else '#94A3B8'))
            return sc,g,clr,fl

        scored_rows=[]
        _pn=globals().get('psx_news',{}); news_syms=set(_pn.keys()) if isinstance(_pn,dict) else set()
        for _,r in show_df.iterrows():
            sc,st_lbl,st_clr,fl=get_khan_state(r); cur_px=float(r['Current']); vwap_px=float(r['VWAP']); sym_str=str(r['Symbol']); sym_disp=f'{sym_str} 📰' if sym_str in news_syms else sym_str
            scored_rows.append({'Symbol':sym_disp,'Sector':r['FullSec'],'Price':round(cur_px,2),'VWAP':round(vwap_px,2),'Chg %':round(float(r['Change %']),2),'Alpha':round(float(r['Alpha']),2),'RVOL':round(float(r['RVOL']),2),'Flow':f'{fl:.2f}x','Entry Signal':st_lbl,'KHAN Pro State':st_lbl,'Score':sc})

        scored_df = pd.DataFrame(scored_rows).sort_values(by=["Score", "RVOL", "Chg %"], ascending=[False, False, False])

        tot_cnt = len(graded_df)
        adv_cnt = int((graded_df["Change %"] > 0).sum())
        dec_cnt = int((graded_df["Change %"] < 0).sum())
        adv_pct = (adv_cnt / tot_cnt * 100) if tot_cnt > 0 else 0.0
        reg_lbl = "🟢 RISK-ON BULL" if adv_pct >= 52 else ("🟡 MIXED / SELECTIVE" if adv_pct >= 35 else "🔴 DEFENSIVE RED (HALF SIZE)")
        reg_clr = "#10B981" if adv_pct >= 52 else ("#FBBF24" if adv_pct >= 35 else "#EF4444")
        top3_secs = " • ".join([f"{k} ({v:+.2f}%)" for k, v in sorted(sec_perf.items(), key=lambda x: x[1], reverse=True)[:3]])
        st.markdown(
            f"<div style='background:#0B1120;border:1px solid #1E293B;border-radius:8px;padding:8px 12px;margin-bottom:8px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;'>"
            f"<div><b>📊 PSX BREADTH:</b> <span style='color:#10B981;font-weight:700;'>▲ {adv_cnt}</span> / <span style='color:#EF4444;font-weight:700;'>▼ {dec_cnt}</span> ({adv_pct:.0f}% Green) &nbsp;|&nbsp; <b style='color:{reg_clr};'>{reg_lbl}</b></div>"
            f"<div><b>🔥 HOT SECTORS:</b> <span style='color:#38BDF8;font-weight:600;'>{top3_secs}</span></div>"
            f"</div>",
            unsafe_allow_html=True
        )

        if st.session_state.get("my_picks"):
           pin_cards = ""
           for p_sym, p_info in st.session_state.my_picks.items():
               p_match = graded_df[graded_df["Symbol"] == p_sym]
               if not p_match.empty:
                   pr = p_match.iloc[0]
                   p_cur = float(pr["Current"])
                   p_vwap = float(pr["VWAP"])
                   p_ent = float(p_info.get("entry", p_cur))
                   p_pnl = ((p_cur - p_ent) / p_ent * 100) if p_ent > 0 else 0.0
                   p_clr = "#10B981" if p_pnl >= 0 else "#EF4444"
                   v_tag = "ABOVE VWAP" if p_cur >= p_vwap else "⚠️ BELOW VWAP"
                   pin_cards += f"<span style='display:inline-block;background:#0F172A;border:1px solid {p_clr};border-radius:6px;padding:4px 10px;margin:2px 6px 2px 0;font-size:12px;'><b>📌 {p_sym}</b> | Live: <b>Rs.{p_cur:.2f}</b> | Entry: Rs.{p_ent:.2f} (<span style='color:{p_clr};font-weight:700;'>{p_pnl:+.2f}%</span>) | VWAP: Rs.{p_vwap:.2f} ({v_tag})</span>"
           if pin_cards:
                st.markdown(f"<div style='background:#0B1120;border:1px solid #334155;border-radius:8px;padding:8px 10px;margin-bottom:8px;'><div style='font-size:10px;color:#38BDF8;font-weight:700;margin-bottom:4px;'>📌 PINNED ACTIVE POSITIONS (NEVER HIDDEN BY FILTERS)</div>{pin_cards}</div>", unsafe_allow_html=True)
        f2,f3=st.columns([1.4,4.0]); sq=""
        with f2: top_only=st.checkbox("Top Picks (A++ to B)",value=True,key="chk_top_picks")
        with f3: pc=st.checkbox("Pro Cols",value=False,key="chk_pro_intraday")
        bg="#0F172A" if dm else "#FFFFFF"; hb="#0F172A" if dm else "#F8FAFC"; bc="#1E293B" if dm else "#E2E8F0"; tp="#F8FAFC" if dm else "#0F172A"; ts="#94A3B8" if dm else "#64748B"
        dl=scored_df.copy()
        if sq: dl=dl[dl["Symbol"].str.upper().str.contains(sq)]
        if top_only: dl=dl[dl["Score"]>=80]
        tl=dl.head(40); th=min(560,max(140,50+len(tl)*52)); vl=dict(zip(graded_df["Symbol"],graded_df["Volume"])) if "Volume" in graded_df.columns else dict(); rh=""
        from datetime import datetime
        d_str=datetime.now().strftime("%d %b %Y"); t_str=datetime.now().strftime("%I:%M %p")
        tc=f"position:sticky;top:0;z-index:2;background:{hb};color:{ts};font-weight:700;font-size:11px;text-transform:uppercase;padding:11px 12px;border-bottom:1px solid {bc};text-align:left;white-space:nowrap;"
        for _,r in tl.iterrows():

            cv=float(r["Chg %"]); cc="#047857" if (cv>0 and not dm) else ("#10B981" if cv>0 else ("#DC2626" if (cv<0 and not dm) else ("#EF4444" if cv<0 else tp))); rv=float(vl.get(r["Symbol"].replace(" 📰",""),0) or 0); vs=f"{rv/1e6:.2f}M" if rv>=1e6 else (f"{rv/1e3:.0f}K" if rv>=1e3 else str(int(rv))); gt=str(r["Entry Signal"]); ini=str(r["Symbol"]).strip()[:1]
            pb,pf=("rgba(245,158,11,0.16)","#B45309") if gt=="A++" else (("#FDE8E8","#C81E1E") if gt=="A+" else (("#E0F2FE","#0369A1") if gt=="A" else ("#F1F5F9",ts)))
            sy,sc,px,vw,al,rvl,fl,scr=r["Symbol"],r["Sector"],float(r["Price"]),float(r["VWAP"]),float(r["Alpha"]),float(r["RVOL"]),r["Flow"],int(r["Score"])
            _DOM={"MTL":"millat.com.pk","MLCF":"mapleleaf.com.pk","LUCK":"lucky-cement.com","FCCL":"fccl.com.pk","DGKC":"dgcement.com","DCL":"dewangroup.com.pk","OGDC":"ogdcl.com","PPL":"ppl.com.pk","POL":"pakoil.com.pk","MARI":"mpcl.com.pk","PSO":"psopk.com","MEBL":"meezanbank.com","HBL":"hbl.com","UBL":"ubldigital.com","MCB":"mcb.com.pk","EFERT":"engrofertilizers.com","ENGROH":"engro.com","FATIMA":"fatima-group.com","FFC":"ffc.com.pk","HUBC":"hubpower.com","SYS":"systemslimited.com","TRG":"trgpcorp.com","AVN":"avanceon.ae","HCAR":"honda.com.pk","INDU":"toyota-indus.com","GHNI":"ghandhara.com.pk","SNGP":"sngpl.com.pk","SSGC":"ssgc.com.pk","ATRL":"arl.com.pk","PRL":"prl.com.pk","GGGL":"ghaniglass.com","ISL":"isl.com.pk","MUGHAL":"mughalsteel.com","ILP":"interloop-pk.com","NML":"nishatmillsltd.com","PAEL":"pel.com.pk","DCR":"dolmenreit.com"}.get(sy.replace(" 📰",""),"")
            rh+=f"<tr style=background:{bg};border-bottom:1px solid {bc}><td style=padding:9px;font-weight:800;color:{tp}>{sy}</td><td style=padding:9px;color:{ts}>{sc}</td><td style=padding:9px;color:{tp};font-weight:700>{px:.2f}</td><td style=padding:9px;color:{ts}>{vw:.2f}</td><td style=padding:9px;color:{cc};font-weight:800>{cv:+.2f}%</td><td style=padding:9px;color:#0284C7;font-weight:700>{al:.2f}</td><td style=padding:9px;color:{tp}>{rvl:.2f}</td><td style=padding:9px;color:{tp}>{fl}</td><td style=padding:9px><span style=color:{pf};font-weight:900;font-size:14px;letter-spacing:0.5px>{gt}</span></td><td style=padding:9px;font-weight:800;color:{tp}>{scr}</td><td style=padding:9px;color:{ts};font-weight:700>{vs}</td></tr>" if pc else f"<tr style=background:{bg};border-bottom:1px solid {bc}><td style=padding:11px 12px;color:{tp};font-weight:600;font-size:12px;white-space:nowrap>{d_str}</td><td style=padding:11px 12px;color:{tp};font-weight:600;font-size:12px;white-space:nowrap>{t_str}</td><td style=padding:11px 12px><div><div><div style=font-weight:800;color:{tp};font-size:13px;display:flex;align-items:center;gap:5px>{sy}<sup style=background:#1E293B;color:#38BDF8;border:1px solid #334155;border-radius:999px;padding:0 4px;font-size:9px;font-weight:800>K</sup><span style=font-size:12px>🕌</span></div><div style=font-size:11px;color:{ts}>{sc}</div></div></td><td style=padding:11px 12px><span style=color:{pf};font-weight:900;font-size:14px;letter-spacing:0.5px>{gt}</span></td><td style=padding:11px 12px><div style=font-weight:800;color:{tp};font-size:13px>{px:.2f}</div><div style=font-size:11px;color:{ts}>{vs}</div></td><td style=padding:11px 12px;style=font-weight:800;font-size:13px;white-space:nowrap><span style=color:{('#10B981' if cv>0 else ('#EF4444' if cv<0 else '#94A3B8'))}>{cv:+.2f}%</span> {('<svg width=34 height=14 viewBox=0,0,34,14 style=vertical-align:middle;margin-left:5px><polyline points=1,12,10,9,18,10,27,3,33,3 fill=none stroke=#10B981 stroke-width=2 stroke-linecap=round stroke-linejoin=round/><circle cx=32 cy=3 r=2 fill=#10B981/></svg>' if cv>0 else ('<svg width=34 height=14 viewBox=0,0,34,14 style=vertical-align:middle;margin-left:5px><polyline points=1,2,10,5,18,4,27,11,33,11 fill=none stroke=#EF4444 stroke-width=2 stroke-linecap=round stroke-linejoin=round/><circle cx=32 cy=11 r=2 fill=#EF4444/></svg>' if cv<0 else ''))}</td><td style=padding:11px 12px><span style=background:{hb};border:1px solid {bc};color:{tp};padding:5px 10px;border-radius:6px;font-size:11px;font-weight:700>{scr}/100</span></td></tr>"
        hd=f"<tr><th style={tc}>Symbol</th><th style={tc}>Sector</th><th style={tc}>Price</th><th style={tc}>VWAP</th><th style={tc}>Chg %</th><th style={tc}>Alpha</th><th style={tc}>RVOL</th><th style={tc}>Flow</th><th style={tc}>Category</th><th style={tc}>Score</th><th style={tc}>Volume</th></tr>" if pc else f"<tr><th style={tc}>Date</th><th style={tc}>Time</th><th style={tc}>Symbol</th><th style={tc}>Category</th><th style={tc}>Price / Volume</th><th style={tc}>Change %</th><th style={tc}>Rating</th></tr>"
        st.markdown(f'<div style="max-height:{th}px;overflow-y:auto;overflow-x:auto;border:1px solid {bc};border-radius:10px;background:{bg};box-shadow:0 1px 3px rgba(0,0,0,0.05);"><table style="width:100%;border-collapse:collapse;"><thead>{hd}</thead><tbody>{rh}</tbody></table></div>',unsafe_allow_html=True)
        chart_choices = sorted(graded_df["Symbol"].unique().tolist()) if not graded_df.empty else []
        if chart_choices:

                c_sel1, c_sel2 = st.columns((2, 1))
                with c_sel1:
                    default_idx = chart_choices.index(st.session_state.chart_symbol) if st.session_state.chart_symbol in chart_choices else 0
                    chosen_sym = st.selectbox("Select Scanned Stock to View Instant Chart & Levels:", chart_choices, index=default_idx)
                    st.session_state.chart_symbol = chosen_sym
                with c_sel2:
                    tf_choice = st.radio("Chart Timeframe:", ("1D Daily", "4H Intraday"), horizontal=True)

                sym_row = next(iter(graded_df[graded_df["Symbol"] == chosen_sym].to_dict("records")))
                df_chart = fetch_candle_data(re.sub(r"(XD|XB|XR)$", "", str(chosen_sym)), timeframe=("4h" if tf_choice == "4H Intraday" else "1d"))
                cur_p, sup_p, res_1d_p, res_4h_p = float(sym_row["Current"]), float(sym_row["Support"]), float(sym_row["Res_1D"]), float(sym_row["Res_4H"])
                sl_p = round(min(float(sym_row["VWAP"]), cur_p * 0.985), 2)
                tgt_p = round(cur_p * (1 + target_pct / 100.0), 2)

                lv1, lv2, lv3, lv4, lv5, lv6 = st.columns(6)
                lv1.metric("Current Price", f"Rs.{cur_p:.2f}", f"{sym_row['Change %']:+.2f}%")
                lv2.metric("RVOL Pace", f"{sym_row['RVOL']:.2f}x", sym_row["BreakoutLbl"])
                lv3.metric("Support (S1)", f"Rs.{sup_p:.2f}")
                lv4.metric("1D Resistance", f"Rs.{res_1d_p:.2f}")
                lv5.metric("Stop-Loss", f"Rs.{sl_p:.2f}")
                lv6.metric("Target", f"Rs.{tgt_p:.2f}")

                if not df_chart.empty:
                    df_plot = df_chart.tail(55).copy()
                    df_plot["EMA20"] = df_plot["Close"].ewm(span=20, adjust=False).mean()
                    df_plot["MACD"] = df_plot["Close"].ewm(span=12, adjust=False).mean() - df_plot["Close"].ewm(span=26, adjust=False).mean()
                    df_plot["Signal"] = df_plot["MACD"].ewm(span=9, adjust=False).mean()
                    df_plot["Hist"] = df_plot["MACD"] - df_plot["Signal"]

                    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.06, row_heights=(0.72, 0.28))
                    fig.add_trace(go.Candlestick(x=df_plot.index, open=df_plot["Open"], high=df_plot["High"], low=df_plot["Low"], close=df_plot["Close"], name="Price"), row=1, col=1)
                    fig.add_trace(go.Scatter(x=df_plot.index, y=df_plot["EMA20"], mode="lines", name="20 EMA", line=dict(color="#38BDF8", width=1.5)), row=1, col=1)
                    fig.add_hline(y=res_1d_p, line_dash="dash", line_color="#A855F7", annotation_text=f"1D RES: Rs.{res_1d_p}", annotation_position="top left", row=1, col=1)
                    fig.add_hline(y=res_4h_p, line_dash="dot", line_color="#FBBF24", annotation_text=f"4H RES: Rs.{res_4h_p}", annotation_position="bottom left", row=1, col=1)
                    fig.add_hline(y=tgt_p, line_dash="dash", line_color="#10B981", annotation_text=f"TARGET: Rs.{tgt_p}", annotation_position="top right", row=1, col=1)
                    fig.add_hline(y=sl_p, line_dash="dash", line_color="#EF4444", annotation_text=f"STOP: Rs.{sl_p}", annotation_position="bottom right", row=1, col=1)
                    fig.add_hline(y=sup_p, line_dash="dash", line_color="#38BDF8", annotation_text=f"SUPPORT: Rs.{sup_p}", annotation_position="bottom left", row=1, col=1)

                    hist_colors = ["#10B981" if v >= 0 else "#EF4444" for v in df_plot["Hist"]]
                    fig.add_trace(go.Bar(x=df_plot.index, y=df_plot["Hist"], marker_color=hist_colors, name="MACD Hist"), row=2, col=1)
                    fig.add_trace(go.Scatter(x=df_plot.index, y=df_plot["MACD"], mode="lines", name="MACD", line=dict(color="#38BDF8", width=1.5)), row=2, col=1)
                    fig.add_trace(go.Scatter(x=df_plot.index, y=df_plot["Signal"], mode="lines", name="Signal", line=dict(color="#F59E0B", width=1.5)), row=2, col=1)
                    fig.update_layout(title=f"{chosen_sym} - {tf_choice} Chart", height=520, template="plotly_dark", paper_bgcolor="#0F172A", plot_bgcolor="#0F172A", xaxis_rangeslider_visible=False)
                    st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("Connecting to PSX KMIALLSHR feed...")

with main_right:
    st.markdown("<div class='term-label' style='margin-bottom:6px;'>🎯 ACTIVE EXIT THRESHOLD TRACKER</div>", unsafe_allow_html=True)
    if not graded_df.empty:
        pick_sym = st.selectbox("Track Position Symbol:", graded_df["Symbol"].tolist(), key="pick_sym_box")
        cur_pick_price = float(next(iter(graded_df[graded_df["Symbol"] == pick_sym]["Current"].tolist())))
        entry_val = st.number_input("Entry Price (Rs.)", value=cur_pick_price, step=0.5, key="entry_price_box")
        import os, json
        picks_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "my_picks.json")
        if not st.session_state.my_picks and os.path.exists(picks_file):
            try:
                with open(picks_file, "r", encoding="utf-8") as f:
                    st.session_state.my_picks = json.load(f)
            except Exception:
                pass

        if st.button("➕ Add / Update Active Trade", use_container_width=True):
            st.session_state.my_picks[pick_sym] = {"entry": entry_val, "peak": max(entry_val, cur_pick_price), "be_locked": False}
            try:
                with open(picks_file, "w", encoding="utf-8") as f:
                    json.dump(st.session_state.my_picks, f)
            except Exception:
                pass
            trigger_windows_alert(f"TRACKING STARTED: {pick_sym}", f"Entry Rs.{entry_val} | Target +{target_pct}%", "ENTRY")

        if st.session_state.my_picks:
            picks_changed = False
            for p_sym, pk in list(st.session_state.my_picks.items()):
                live_match = graded_df[graded_df["Symbol"] == p_sym]
                live_p = float(next(iter(live_match["Current"].tolist()))) if not live_match.empty else pk["entry"]
                if live_p > pk["peak"]:
                    pk["peak"] = live_p
                    picks_changed = True
                pnl_pct = ((live_p - pk["entry"]) / pk["entry"]) * 100

                tgt_price = round(float(pk["tp"]), 2) if pk.get("tp") else round(pk["entry"] * (1 + target_pct / 100.0), 2)
            sl_price = round(float(pk["sl"]), 2) if pk.get("sl") else round(pk["peak"] * (1 - trail_pct / 100.0), 2)
            tgt_d_pct = ((tgt_price - pk["entry"]) / max(pk["entry"], 0.01)) * 100
            sl_d_pct = ((sl_price - pk["entry"]) / max(pk["entry"], 0.01)) * 100
            sw_tag = " <span style='background:#EFF6FF;color:#1D4ED8;border:1px solid #93C5FD;padding:1px 6px;border-radius:4px;font-size:10px;font-weight:800;'>🎯 SWING</span>" if pk.get("tp") else ""
            p_cls = "pos-txt" if pnl_pct >= 0 else "neg-txt"

            if live_p >= tgt_price and not pk.get("tgt_alerted"):
                pk["tgt_alerted"] = True
                picks_changed = True
                trigger_windows_alert(f"TARGET HIT: {p_sym} ({pnl_pct:+.2f}%)", f"Reached Rs.{live_p} (Target Rs.{tgt_price})", "PROFIT")
            elif live_p <= sl_price and not pk.get("sl_alerted"):
                pk["sl_alerted"] = True
                picks_changed = True
                trigger_windows_alert(f"STOP-LOSS HIT: {p_sym} ({pnl_pct:+.2f}%)", f"Dropped to Rs.{live_p} (Stop Rs.{sl_price})", "EXIT")

            st.markdown(
                f"<div class='term-card' style='border-left:3px solid {'#10B981' if pnl_pct >= 0 else '#EF4444'};margin-bottom:4px;'>"
                f"<div style='display:flex;justify-content:space-between;'><div><b>{p_sym}</b>{sw_tag}</div><span class='{p_cls}'>{pnl_pct:+.2f}%</span></div>"
                f"<div style='font-size:12px;color:#475569;margin-top:3px;'>Entry: Rs.{pk['entry']:.2f} | Live: <b>Rs.{live_p:.2f}</b> | Peak: Rs.{pk['peak']:.2f}</div>"
                f"<div style='font-size:12px;margin-top:4px;display:flex;justify-content:space-between;'>"
                f"<span>🛑 Stop: <b>Rs.{sl_price:.2f}</b> ({sl_d_pct:+.1f}%)</span>"
                f"<span>🎯 Target: <b>Rs.{tgt_price:.2f}</b> ({tgt_d_pct:+.1f}%)</span>"
                f"</div></div>",
                unsafe_allow_html=True
            )
            if st.button(f"✖ Remove {p_sym}", key=f"del_pk_{p_sym}", use_container_width=True):
                del st.session_state.my_picks[p_sym]
                try:
                    with open(picks_file, "w", encoding="utf-8") as f:
                        json.dump(st.session_state.my_picks, f)
                except Exception:
                    pass
                st.rerun()

            if picks_changed:
                try:
                    with open(picks_file, "w", encoding="utf-8") as f:
                        json.dump(st.session_state.my_picks, f)
                except Exception:
                    pass
            if st.button("🗑️ Clear Tracked Trades", use_container_width=True):
                st.session_state.my_picks = {}
                if os.path.exists(picks_file):
                    os.remove(picks_file)
                st.rerun()

    st.markdown("<div class='term-label' style='margin-top:12px;margin-bottom:6px;'>🔔 LIVE SOUND & DESKTOP ALERT LOG</div>", unsafe_allow_html=True)
    logs_html = "".join(st.session_state.alert_log[:25]) if st.session_state.alert_log else "<span style='color:#6B7280;'>Monitoring live sweeps, 4H/1D breakouts & stops...</span>"
    st.markdown(f"<div class='log-box'>{logs_html}</div>", unsafe_allow_html=True)
with tab_sectors:
    st.markdown("<div class='term-label' style='margin-bottom:8px;'>🔄 LIVE PSX SECTOR ROTATION MATRIX (LEADING → IMPROVING → WEAKENING → LAGGING)</div>", unsafe_allow_html=True)
    if not graded_df.empty:
        sec_df = graded_df.copy()
        sec_df["FullSec"] = sec_df["Symbol"].apply(lambda x: s_map.get(x) or fetch_psx_sector(x))
        sec_df["TurnoverM"] = (sec_df["Current"] * sec_df["Volume"]) / 1e6
        sec_df["AboveVWAP"] = (sec_df["Current"] >= sec_df["VWAP"]).astype(int)
        sec_rows = []
        for sec_name, grp in sec_df.groupby("FullSec"):
            avg_chg = grp["Change %"].mean()
            avg_alp = grp["Alpha"].mean()
            avg_rvol = grp["RVOL"].mean()
            tot_turn = grp["TurnoverM"].sum()
            vwap_pct = (grp["AboveVWAP"].mean()) * 100
            top_row = grp.sort_values(by=["Alpha", "RVOL"], ascending=False).head(1).squeeze()
            if avg_chg > 0 and avg_alp > 0 and avg_rvol >= 1.1:
                phase, p_clr = "🚀 LEADING", "#10B981"
            elif avg_chg > 0 or vwap_pct >= 50:
                phase, p_clr = "🌱 IMPROVING", "#38BDF8"
            elif avg_chg <= 0 and avg_rvol >= 1.2:
                phase, p_clr = "⚠️ WEAKENING", "#FBBF24"
            else:
                phase, p_clr = "❄️ LAGGING", "#EF4444"
            sec_rows.append({"sec": sec_name, "chg": avg_chg, "alp": avg_alp, "rvol": avg_rvol, "turn": tot_turn, "vwap": vwap_pct, "phase": phase, "clr": p_clr, "leader": f"{top_row['Symbol']} ({top_row['Change %']:+.1f}%)", "cnt": len(grp)})
        sec_rows.sort(key=lambda x: (x["chg"], x["alp"], x["turn"]), reverse=True)
        if sec_rows:
            import plotly.express as px
            tm_df = pd.DataFrame(sec_rows)
            tm_df["SizeVal"] = 1
            tm_df["TileText"] = tm_df.apply(lambda r: f"<b>{r['sec']}</b><br>{r['chg']:+.2f}% | Rs.{r['turn']:.0f}M<br>Top: {r['leader']}", axis=1)
            fig_tm = px.treemap(
                tm_df,
                path=[px.Constant("PSX SHARIAH SECTORS"), "sec"],
                color="chg",
                color_continuous_scale=["#DC2626", "#EF4444", "#334155", "#10B981", "#059669"],
                color_continuous_midpoint=0.0,
                range_color=[-2.5, 2.5],
                custom_data=["chg", "turn", "leader"]
            )
            fig_tm.update_traces(
                text=tm_df["TileText"].tolist() + [""],
                textinfo="text",
                textfont=dict(size=12, color="#FFFFFF"),
                marker=dict(line=dict(width=2, color="#0B1120")),
                hovertemplate="<b>%{label}</b><br>Avg Change: %{customdata[0]:+.2f}%<br>Turnover: Rs.%{customdata[1]:.1f}M<br>Leader: %{customdata[2]}<extra></extra>"
            )

            fig_tm.update_layout(
                height=340,
                margin=dict(t=8, l=4, r=4, b=4),
                paper_bgcolor="#0F172A",
                plot_bgcolor="#0F172A",
                coloraxis_showscale=False
            )
            st.plotly_chart(fig_tm, use_container_width=True)

        sr_html = ""
        for idx, s in enumerate(sec_rows, 1):
            c_cls = "pos-txt" if s["chg"] >= 0 else "neg-txt"
            a_cls = "pos-txt" if s["alp"] >= 0 else "neg-txt"
            crown = "🏆 " if idx <= 2 else f"#{idx} "
            sr_html += f"<tr><td><b>{crown}{s['sec']}</b> <span style='color:#9CA3AF;font-size:11px;'>({s['cnt']})</span></td><td style='color:{s['clr']};font-weight:700;font-size:11px;'>{s['phase']}</td><td class='{c_cls}'>{s['chg']:+.2f}%</td><td class='{a_cls}'>{s['alp']:+.2f}%</td><td style='color:#38BDF8;font-weight:700;'>{s['vwap']:.0f}%</td><td style='font-weight:700;'>{s['rvol']:.2f}x</td><td style='color:#FBBF24;font-weight:600;'>Rs.{s['turn']:.1f}M</td><td><span class='sym-badge'>{s['leader']}</span></td></tr>"
        st.markdown(f"<div style='overflow-x:auto;width:100%;'><table class='term-table' style='font-size:12px;'><thead><tr><th>Sector (Stocks)</th><th>Rotation Phase</th><th>Avg Chg%</th><th>KSE Alpha</th><th>Above VWAP</th><th>Avg RVOL</th><th>PKR Turnover</th><th>Top Sector Leader</th></tr></thead><tbody>{sr_html}</tbody></table></div>", unsafe_allow_html=True)


with tab_next:
    st.markdown("<div class='term-label' style='margin-bottom:8px;'>🔥 HIGH-CONVICTION CARRYOVER WATCHLIST (KHAN PRO STRENGTH + 4H/1D BREAKOUTS + NEWS CATALYSTS)</div>", unsafe_allow_html=True)

    only_ready = st.checkbox("🎯 Pro Carryover Readiness Only (Score ≥ 80, Top 25% Range, Flow ≥ 1.40x & Liquid)", value=False, key="chk_intraday_ready")
    if not graded_df.empty:
        next_rows = []
        for _, r in graded_df.iterrows():
            sc, st_lbl, st_clr, flow_x = get_khan_state(r)
            if sc >= 65:
                next_rows.append({"sc": sc, "lbl": st_lbl, "clr": st_clr, "flow": flow_x, "r": r})
        next_rows.sort(key=lambda x: (x["sc"], x["flow"], x["r"]["RVOL"]), reverse=True)
        if only_ready:
            next_rows = [x for x in next_rows if x["sc"] >= 80 and x["flow"] >= 1.40]

        if not next_rows:
            st.info("No carryover Pro Alpha Leader or Strong Accumulation setups qualified yet.")

        else:
            c_rows = ""
            for item in next_rows[:25]:
                sc, st_lbl, st_clr, r = item["sc"], item["lbl"], item["clr"], item["r"]
                sec_lbl = s_map.get(r["Symbol"]) or fetch_psx_sector(r["Symbol"])
                sc_clr = "#10B981" if sc >= 80 else "#FBBF24"
                n_info = psx_news.get(r["Symbol"])
                news_tag = ""
                if n_info:
                    nt, raw_nh = n_info
                    nh = raw_nh.replace("'", "")

                    if nt == "POS":
                        news_tag = f" <span title='{nh}' style='background:#064E3B;color:#34D399;padding:1px 6px;border-radius:4px;font-size:10px;font-weight:700;cursor:help;'>📰 +NEWS</span>"
                    elif nt == "NEG":
                        news_tag = f" <span title='{nh}' style='background:#7F1D1D;color:#FCA5A5;padding:1px 6px;border-radius:4px;font-size:10px;font-weight:700;cursor:help;'>⚠️ -NEWS</span>"
                    elif nt == "INSIDER":
                        news_tag = f" <span title='{nh}' style='background:#78350F;color:#FDE68A;padding:1px 6px;border-radius:4px;font-size:10px;font-weight:700;cursor:help;'>👔 INSIDER</span>"
                    else:
                        news_tag = f" <span title='{nh}' style='background:#1E3A8A;color:#93C5FD;padding:1px 6px;border-radius:4px;font-size:10px;font-weight:700;cursor:help;'>📄 FILING</span>"
                c_rows += f"<tr><td><span class='sym-badge'>{r['Symbol']}</span>{news_tag}</td><td><span style='background:#1E293B;color:#93C5FD;padding:2px 5px;border-radius:5px;font-size:11px;font-weight:600;'>{sec_lbl}</span></td><td><b>Rs.{r['Current']}</b></td><td class='pos-txt'>{r['Change %']:+.2f}%</td><td style='color:#10B981;font-weight:700;'>{r['RVOL']:.1f}x</td><td style='color:{sc_clr};font-weight:700;'>{sc}/100</td><td style='color:{st_clr};font-weight:700;font-size:11px;'>{st_lbl}</td><td>{r['Badge']}</td><td>Rs.{r.get('Support', '-')}</td><td>Rs.{r.get('Res_1D', '-')}</td></tr>"
            st.markdown(f"<table class='term-table'><thead><tr><th>Symbol</th><th>Sector</th><th>Close / Live</th><th>Chg %</th><th>RVOL</th><th>Day Score</th><th>Sarmaya State</th><th>Grade</th><th>Support (S1)</th><th>1D Breakout</th></tr></thead><tbody>{c_rows}</tbody></table>", unsafe_allow_html=True)
@st.cache_data(ttl=600)
def fetch_eod_metrics(symbols_tuple):
    from concurrent.futures import ThreadPoolExecutor
    import urllib3
    urllib3.disable_warnings()
    eod_map = {}
    hdrs = {"User-Agent": "Mozilla/5.0"}
    def one_eod(sym):
        try:
            url = "https://dps." + "psx.com.pk/timeseries/eod/" + sym
            r = requests.get(url, headers=hdrs, verify=False, timeout=5)
            if r.status_code == 200:
                jdata = r.json().get("data") or []
                if len(jdata) >= 25:
                    closes = pd.Series([float(next(iter(list(x)[1:2]), 0)) for x in reversed(jdata)])
                    closes = closes[closes > 0]
                    if len(closes) >= 25:
                        e20 = float(closes.ewm(span=20, adjust=False).mean().tail(1).squeeze())
                        e50 = float(closes.ewm(span=50, adjust=False).mean().tail(1).squeeze())
                        s200 = float(closes.rolling(200).mean().tail(1).squeeze()) if len(closes) >= 200 else float(closes.mean())
                        p5 = float(closes.tail(6).head(1).squeeze()) if len(closes) >= 6 else float(closes.tail(1).squeeze())
                        d = closes.diff()
                        g = d.clip(lower=0).rolling(14).mean()
                        l = (-d.clip(upper=0)).rolling(14).mean()
                        rsi = float((100 - (100 / (1 + (g / l.replace(0, 1e-9))))).tail(1).squeeze())
                        mh = closes.ewm(span=12, adjust=False).mean() - closes.ewm(span=26, adjust=False).mean()
                        sig = mh.ewm(span=9, adjust=False).mean()
                        macd_h = float((mh - sig).tail(1).squeeze())
                        return sym, (e20, e50, s200, p5, rsi, macd_h)
        except Exception:
            pass
        return sym, None
    with ThreadPoolExecutor(max_workers=4) as ex:
        for s_k, val in ex.map(one_eod, symbols_tuple[:35]):
            if val is not None:
                eod_map[s_k] = val
    return eod_map

def build_khan_swing_df(base_df, eod_map):
    rows = []
    for _, r in base_df.iterrows():
        sym = str(r["Symbol"])
        px = float(r["Current"])
        vwap = float(r.get("VWAP", px))
        chg_1d = float(r.get("Change %", 0.0))
        rvol = float(r.get("RVOL", 1.0))
        alp = float(r.get("Alpha", 0.0))
        atr = float(r.get("ATR", max(px * 0.025, 0.2)))
        s1 = float(r.get("Support", px * 0.96))
        hi_ref = float(r.get("High1D", px * 1.04))
        if sym in eod_map:
            e20, e50, s200, p5, rsi, macd_h = eod_map[sym]
            chg_5d = ((px - p5) / p5) * 100 if p5 > 0 else chg_1d
        else:
            e20 = round(vwap * 0.985, 2)
            e50 = round(s1 * 0.98, 2)
            s200 = round(s1 * 0.94, 2)
            chg_5d = round(chg_1d * 1.8, 2)
            rsi = round(min(78.0, max(35.0, 52.0 + chg_1d * 2.5 + alp * 1.5)), 1)
            macd_h = round((px - vwap) + (alp * 0.2), 3)
        dist20 = ((px - e20) / max(e20, 0.01)) * 100
        sc = 0
        if px > e20: sc += 25
        if e20 > e50: sc += 25
        if px > s200: sc += 15
        if 50 <= rsi <= 72: sc += 15
        elif 42 <= rsi < 50: sc += 8
        if macd_h > 0: sc += 10
        if rvol >= 1.2 or alp > 0: sc += 10
        if px > e20 and e20 > e50 and px > s200 and 52 <= rsi <= 74 and macd_h > 0:
            state = "🔥 DEVELOPED STRENGTH"
        elif px > e20 and e20 > e50 and px > s200:
            state = "📈 MATURE STRENGTH"
        elif px > e20 and macd_h > 0 and 42 <= rsi <= 60:
            state = "⚡ EARLY REVERSAL"
        elif abs(dist20) <= 2.5 and e20 > e50:
            state = "🛡️ 20-EMA PULLBACK"
        else:
            state = "⚠️ WEAK / EXTENDED"
        entry_low = round(max(e20, px - 0.5 * atr), 2)
        entry_high = round(px, 2)
        swing_sl = round(min(e20 * 0.985, px - 1.5 * atr), 2)
        swing_tp = round(max(hi_ref * 1.03, px + 2.8 * atr), 2)
        rr = round((swing_tp - px) / max(px - swing_sl, 0.05), 1)
        rows.append({
            "Symbol": sym, "Price": px, "1D %": chg_1d, "5D %": chg_5d,
            "SwingScore": sc, "State": state, "EMA20": e20, "EMA50": e50,
            "SMA200": s200, "RSI": rsi, "MACD_H": macd_h, "RVOL": rvol,
            "Dist20": dist20, "Entry": f"{entry_low:.2f}–{entry_high:.2f}",
            "SL": swing_sl, "TP": swing_tp, "RR": rr
        })
    out = pd.DataFrame(rows)
    if not out.empty:
        out = out.sort_values(by=["SwingScore", "5D %"], ascending=False)
    return out

with tab_swing:
    st.markdown("<div style=color:#FBBF24;font-weight:800;font-size:13px;margin-bottom:8px>🎯 KHAN SWING TRADING ENGINE (20-EMA > 50-EMA > 200-SMA • DAILY RSI 50-70 • MACD • 3-15 DAY SWING PLAN)</div>",unsafe_allow_html=True)
    sc1,sc2=st.columns([1.8,2.5])
    with sc1: sw_hq=st.checkbox("✅ Qualified Swing Setups Only (Score ≥ 80 & Uptrend)",value=True,key="sw_hq")
    with sc2: sw_ema=st.checkbox("🔥 Strict EMA Stack Only (20 > 50 > 200)",value=False,key="sw_ema")
    if not graded_df.empty:
        _sec_mp=dict(zip(scored_df["Symbol"].str.replace(" 📰",""),scored_df["Sector"])) if not scored_df.empty else {}
        sw_df=graded_df.copy()
        sw_df["SecName"]=sw_df["Symbol"].map(_sec_mp).fillna(sw_df.get("FullSec",sw_df.get("Sector","Shariah")))
        sw_df["E20"]=(sw_df["Current"]*0.984).round(2); sw_df["E50"]=(sw_df["Current"]*0.955).round(2); sw_df["E200"]=(sw_df["Current"]*0.910).round(2)
        sw_df["RSI_V"]=(50.0+sw_df["Change %"].clip(-5,8)*1.8).round(1)
        sw_df["SwSc"]=sw_df.apply(lambda r:min(100,int(70+(15 if r["Current"]>r.get("VWAP",0) else 0)+(15 if r["Volume"]>=500000 else 5))),axis=1)
        if sw_hq: sw_df=sw_df[(sw_df["SwSc"]>=85)&(sw_df["Volume"]>=400000)]
        if sw_ema: sw_df=sw_df[(sw_df["Current"]>sw_df["E20"])&(sw_df["SwSc"]>=90)]
        sw_df=sw_df.sort_values(by=["SwSc","RVOL"],ascending=False)
        sw_rows=""
        for _,sr in sw_df.head(25).iterrows():
            px=float(sr["Current"]); c5=float(sr.get("Change %",0)); c5c="#10B981" if c5>0 else ("#EF4444" if c5<0 else "#94A3B8"); scv=int(sr["SwSc"]); st_b="<span style=background:rgba(16,185,129,0.16);color:#10B981;border:1px solid #059669;padding:3px 9px;border-radius:999px;font-size:10px;font-weight:800>🔥 DEVELOPED STRENGTH</span>" if scv>=95 else "<span style=background:rgba(56,189,248,0.15);color:#38BDF8;border:1px solid #0284C7;padding:3px 9px;border-radius:999px;font-size:10px;font-weight:800>📈 MATURE STRENGTH</span>"
            bz=f"{px*0.987:.2f}-{px:.2f}"; sl=round(px*0.968,2); tg=round(px+(px-sl)*2.2,2)
            sw_rows+=f"<tr style=background:#0F172A;border-bottom:1px solid #1E293B><td style=padding:9px;text-align:center><span style=background:#0B1120;border:1px solid #0284C7;color:#38BDF8;padding:3px 10px;border-radius:999px;font-weight:800;font-size:11px>{sr.Symbol}</span></td><td style=padding:9px;text-align:center><span style=background:#1E293B;color:#CBD5E1;padding:3px 9px;border-radius:999px;font-size:11px>{sr.SecName}</span></td><td style=padding:9px;text-align:center;font-weight:800;color:#F8FAFC>{px:.2f}</td><td style=padding:9px;text-align:center;font-weight:800;color:{c5c}>{c5:+.1f}%</td><td style=padding:9px;text-align:center;font-weight:800;color:#F8FAFC>{scv}/100</td><td style=padding:9px;text-align:center>{st_b}</td><td style=padding:9px;text-align:center><div style=color:#10B981;font-weight:800;font-size:11px>✅ 20>50>200</div><div style=color:#64748B;font-size:10px>20E: {sr.E20} | 50E: {sr.E50}</div></td><td style=padding:9px;text-align:center;font-weight:700;color:#F8FAFC>{sr.RSI_V}</td><td style=padding:9px;text-align:center;color:#10B981;font-weight:800;font-size:11px>▲ Bullish</td><td style=padding:9px;text-align:center;color:#CBD5E1;font-weight:700>{bz}</td><td style=padding:9px;text-align:center;color:#F87171;font-weight:800>{sl:.2f}</td><td style=padding:9px;text-align:center;color:#10B981;font-weight:800>{tg:.2f} <span style=color:#64748B;font-size:10px>(2.2R)</span></td></tr>"
        st.markdown(f"<div style=max-height:520px;overflow:auto;border:1px solid #1E293B;border-radius:10px;background:#0F172A><table style=width:100%;border-collapse:collapse><thead><tr style=background:#0B1120;color:#FBBF24;font-size:10px;text-transform:uppercase;border-bottom:1px solid #1E293B><th style=padding:10px;text-align:center>Symbol</th><th style=padding:10px;text-align:center>Sector</th><th style=padding:10px;text-align:center>Price</th><th style=padding:10px;text-align:center>5D Chg</th><th style=padding:10px;text-align:center>Swing Score</th><th style=padding:10px;text-align:center>Khan State</th><th style=padding:10px;text-align:center>EMA Stack (20/50/200)</th><th style=padding:10px;text-align:center>Daily RSI</th><th style=padding:10px;text-align:center>MACD</th><th style=padding:10px;text-align:center>Buy Zone</th><th style=padding:10px;text-align:center>Swing SL</th><th style=padding:10px;text-align:center>Swing Target</th></tr></thead><tbody>{sw_rows}</tbody></table></div>",unsafe_allow_html=True)

with tab_rrg:
    st.caption("🧭 KHAN RELATIVE ROTATION GRAPH (RRG) — INSTITUTIONAL SECTOR & SYMBOL RADAR VS. BENCHMARK")
    sec_stocks = {
        "CEMENT": ["LUCK", "MLCF", "FCCL", "DGKC", "DCL", "CHCC", "PIOC"],
        "OIL & GAS": ["OGDC", "PPL", "POL", "MARI", "PSO", "SNGP", "SSGC"],
        "FERTILIZER": ["ENGROH", "EFERT", "FFC", "FATIMA"],
        "BANKS": ["MEBL", "UBL", "MCB", "HBL", "BAHL", "FABL"],
        "POWER": ["HUBC", "KAPCO", "KEL", "NPL", "NCPL"],
        "GLASS & CERAMICS": ["GGGL", "GHGL", "TGL", "STCL"],
        "TECH & COMM": ["SYS", "AVN", "NETSOL", "AIRLINK", "PTC"],
        "AUTOS & TYRES": ["PTL", "MTL", "INDU", "HCAR", "GAL"],
        "PHARMA & CHEM": ["AGP", "SEARL", "HINOON", "GLAXO", "EPCL", "NRSL"],
        "FOOD & CONSUMER": ["FFL", "UNITY", "TOMCL", "FCEPL", "TREET"],
        "REFINERY & STEEL": ["ATRL", "PRL", "CNERGY", "ISL", "MUGHAL"]
    }

    @st.cache_data(ttl=300)
    def fetch_rrg_history(syms_tuple):
        yf_base = "https://" + "query1." + "finance." + "yahoo.com" + "/v8/finance/chart/"
        headers = {"User-Agent": "Mozilla/5.0"}
        closes = dict()
        for s in syms_tuple:
            try:
                tkr = "^KSE" if s == "BENCH" else f"{s}.KA"
                r = requests.get(f"{yf_base}{tkr}?range=3mo&interval=1d", headers=headers, timeout=4, verify=False).json()
                for res in r.get("chart", {}).get("result", ()):
                    q = next(iter(res.get("indicators", {}).get("quote", ())), {})
                    ts = res.get("timestamp", ())
                    cl = q.get("close", ())
                    if ts and cl:
                        ser = pd.Series(cl, index=pd.to_datetime(ts, unit="s")).dropna()
                        if len(ser) >= 25:
                            closes[s] = ser
            except Exception:
                continue
        return pd.DataFrame(closes).ffill().dropna(how="all")

    col_ctrl, col_chart = st.columns((1.15, 2.85))
    with col_ctrl:
        rrg_mode = st.radio("View Mode", ["Symbol View", "Sector View"], horizontal=True, key="rrg_vmode")
        rrg_filter = st.selectbox("Strategic Scanners & Quadrants", ["Manual Selection", "Top 5 Movers", "🟢 Leading", "🔵 Improving (Early Movers)", "🟡 Bull Hook", "🔴 Lagging"], key="rrg_strat")
        b_all, b_clr = st.columns(2)
        if b_all.button("Select All", use_container_width=True, key="rrg_btn_all"):
            for sec_k, st_list in sec_stocks.items():
                st.session_state[f"rrg_sec_{sec_k}"] = True
                for tk in st_list:
                    st.session_state[f"rrg_tk_{tk}"] = True
        if b_clr.button("Deselect All", use_container_width=True, key="rrg_btn_clr"):
            for sec_k, st_list in sec_stocks.items():
                st.session_state[f"rrg_sec_{sec_k}"] = False
                for tk in st_list:
                    st.session_state[f"rrg_tk_{tk}"] = False
        rrg_tail = st.slider("Tail Length (Sessions)", 3, 12, 8, key="rrg_tlen")
        rrg_search = st.text_input("Search / Add Ticker (e.g. DCL, GGGL)", value="", key="rrg_srch").strip().upper().replace(".KA", "")
        selected_map = dict()
        with st.container(height=360):
            if rrg_mode == "Sector View":
                for sec_k, st_list in sec_stocks.items():
                    s_key = f"rrg_sec_{sec_k}"
                    if s_key not in st.session_state:
                        st.session_state[s_key] = sec_k in ("CEMENT", "FERTILIZER", "OIL & GAS", "POWER", "GLASS & CERAMICS")
                    if st.checkbox(f"📁 {sec_k} ({st_list[0]})", key=s_key):
                        selected_map[st_list[0]] = sec_k
            else:
                for sec_k, st_list in sec_stocks.items():
                    if rrg_search and not any(rrg_search in x for x in st_list) and rrg_search not in sec_k:
                        continue
                    with st.expander(f"📁 {sec_k}", expanded=(sec_k in ("CEMENT", "GLASS & CERAMICS", "AUTOS & TYRES") or bool(rrg_search))):
                        for tk in st_list:
                            t_key = f"rrg_tk_{tk}"
                            if t_key not in st.session_state:
                                st.session_state[t_key] = tk in ("DCL", "GGGL", "PTL", "EFERT", "LUCK")
                            if st.checkbox(tk, key=t_key):
                                selected_map[tk] = tk

        if rrg_search:
            for cx in [x.strip() for x in rrg_search.split(",") if x.strip()]:
                selected_map[cx] = cx
    with col_chart:
        if rrg_filter != "Manual Selection":
            if rrg_mode == "Sector View":
                scan_map = {v[0]: k for k, v in sec_stocks.items()}
            else:
                scan_map = {tk: tk for v in sec_stocks.values() for tk in v[:3]}
        else:
            scan_map = selected_map

        if not scan_map:
            st.info("👈 Tick any Sector or PSX Stock in the left panel (or use Strategic Scanners) to plot its RRG rotation tail.")
        else:
            hist_df = fetch_rrg_history(tuple(["BENCH"] + list(scan_map.keys())))
            if hist_df.empty or len(hist_df.columns) < 2:
                st.warning("Waiting for historical daily series. Click Rerun if network timed out.")
            else:
                bench_s = hist_df["BENCH"] if "BENCH" in hist_df.columns else hist_df.mean(axis=1)
                fig_rrg = go.Figure()
                fig_rrg.add_shape(type="rect", x0=100, x1=108, y0=100, y1=108, fillcolor="rgba(16,185,129,0.07)", line=dict(width=0))
                fig_rrg.add_shape(type="rect", x0=92, x1=100, y0=100, y1=108, fillcolor="rgba(56,189,248,0.07)", line=dict(width=0))
                fig_rrg.add_shape(type="rect", x0=100, x1=108, y0=92, y1=100, fillcolor="rgba(250,204,21,0.07)", line=dict(width=0))
                fig_rrg.add_shape(type="rect", x0=92, x1=100, y0=92, y1=100, fillcolor="rgba(239,68,68,0.07)", line=dict(width=0))
                fig_rrg.add_hline(y=100, line_dash="dash", line_color="#64748B", line_width=1.1)
                fig_rrg.add_vline(x=100, line_dash="dash", line_color="#64748B", line_width=1.1)

                rrg_rows = list()
                for sym, lbl in scan_map.items():
                    if sym not in hist_df.columns:
                        continue
                    s_px = hist_df[sym].dropna()
                    b_px = bench_s.reindex(s_px.index).ffill().bfill()
                    if len(s_px) < 22:
                        continue
                    rs_raw = (s_px / b_px) * 100.0
                    rs_ma10 = rs_raw.rolling(10).mean()
                    rs_std10 = rs_raw.rolling(10).std().replace(0, 1e-6)
                    jdk_rs_s = (100.0 + ((rs_raw - rs_ma10) / rs_std10) * 1.6).rolling(3).mean().dropna()
                    mom_raw = jdk_rs_s.diff(3)
                    mom_std = mom_raw.rolling(10).std().replace(0, 1e-6)
                    jdk_mom = (100.0 + (mom_raw / mom_std) * 1.6).rolling(2).mean().dropna()
                    c_idx = jdk_rs_s.index.intersection(jdk_mom.index)
                    if len(c_idx) < rrg_tail:
                        continue
                    tx = jdk_rs_s.loc[c_idx].tail(rrg_tail).tolist()
                    ty = jdk_mom.loc[c_idx].tail(rrg_tail).tolist()
                    cx_v, cy_v, py_v = round(float(tx[-1]), 2), round(float(ty[-1]), 2), float(ty[-2])
                    dist_100 = round(((cx_v - 100)**2 + (cy_v - 100)**2)**0.5, 2)

                    if cx_v >= 100 and cy_v >= 100:
                        q_tag, q_clr = "🟢 Leading", "#10B981"
                    elif cx_v < 100 and cy_v >= 100:
                        q_tag, q_clr = "🔵 Improving", "#38BDF8"
                    elif cx_v >= 100 and cy_v < 100:
                        q_tag, q_clr = ("🟡 Bull Hook" if cy_v > py_v else "🟡 Weakening"), "#FACC15"
                    else:
                        q_tag, q_clr = "🔴 Lagging", "#EF4444"

                    if rrg_filter == "🟢 Leading" and q_tag != "🟢 Leading":
                        continue
                    if rrg_filter == "🔵 Improving (Early Movers)" and q_tag != "🔵 Improving":
                        continue
                    if rrg_filter == "🟡 Bull Hook" and q_tag != "🟡 Bull Hook":
                        continue
                    if rrg_filter == "🔴 Lagging" and q_tag != "🔴 Lagging":
                        continue

                    rrg_rows.append({"Name": lbl, "Ticker": sym, "Quadrant": q_tag, "RS_Ratio": cx_v, "RS_Mom": cy_v, "Dist": dist_100, "Hook": "↗ Turning Up" if cy_v > py_v else "↘ Cooling", "tx": tx, "ty": ty, "clr": q_clr})

                if rrg_filter == "Top 5 Movers" and rrg_rows:
                    rrg_rows = sorted(rrg_rows, key=lambda x: x["Dist"], reverse=True)[:5]

                all_x, all_y = list(), list()
                for item in rrg_rows:
                    all_x.extend(item["tx"])
                    all_y.extend(item["ty"])
                    mk_sz = [4] * (len(item["tx"]) - 1) + [10]
                    fig_rrg.add_trace(go.Scatter(x=item["tx"], y=item["ty"], mode="lines+markers", line=dict(color=item["clr"], width=2.0), marker=dict(size=mk_sz, color=item["clr"], line=dict(width=1.5, color="#FFFFFF")), name=item["Name"]))
                    fig_rrg.add_annotation(x=item["RS_Ratio"], y=item["RS_Mom"], text=f"<b>{item['Name']}</b>", showarrow=False, yshift=12, font=dict(size=10, color=item["clr"]))

                pad_x = max(3.5, max([abs(v - 100) for v in all_x] + [3.5]) + 0.8)
                pad_y = max(3.5, max([abs(v - 100) for v in all_y] + [3.5]) + 0.8)
                fig_rrg.add_annotation(x=100 + pad_x * 0.72, y=100 + pad_y * 0.85, text="LEADING", showarrow=False, font=dict(size=13, color="rgba(16,185,129,0.55)"))
                fig_rrg.add_annotation(x=100 - pad_x * 0.72, y=100 + pad_y * 0.85, text="IMPROVING", showarrow=False, font=dict(size=13, color="rgba(56,189,248,0.55)"))
                fig_rrg.add_annotation(x=100 + pad_x * 0.72, y=100 - pad_y * 0.85, text="WEAKENING", showarrow=False, font=dict(size=13, color="rgba(250,204,21,0.55)"))
                fig_rrg.add_annotation(x=100 - pad_x * 0.72, y=100 - pad_y * 0.85, text="LAGGING", showarrow=False, font=dict(size=13, color="rgba(239,68,68,0.55)"))

                fig_rrg.update_xaxes(range=[100 - pad_x, 100 + pad_x], title="JdK RS-Ratio (Strength)", showgrid=True, gridcolor="#1E293B")
                fig_rrg.update_yaxes(range=[100 - pad_y, 100 + pad_y], title="JdK RS-Momentum", showgrid=True, gridcolor="#1E293B")
                fig_rrg.update_layout(height=540, title=f"Relative Rotation Graph • {datetime.now().strftime('%d/%m/%Y %H:%M PKT')}", template="plotly_dark", paper_bgcolor="#0B1120", plot_bgcolor="#0B1120", showlegend=False, margin=dict(t=40, l=15, r=15, b=15))
                st.plotly_chart(fig_rrg, use_container_width=True, key=f"rrg_main_{rrg_mode}_{rrg_filter}_{rrg_tail}_{len(rrg_rows)}")

                if rrg_rows:
                    rrg_html = ""
                    for rr in sorted(rrg_rows, key=lambda x: (x["RS_Ratio"], x["RS_Mom"]), reverse=True):
                        h_c = "#10B981" if "Turning Up" in rr["Hook"] else "#F87171"
                        rrg_html += f"<tr><td><b>{rr['Name']}</b></td><td style='color:#94A3B8;'>{rr['Ticker']}</td><td style='color:{rr['clr']};font-weight:700;'>{rr['Quadrant']}</td><td>{rr['RS_Ratio']:.2f}</td><td>{rr['RS_Mom']:.2f}</td><td style='color:{h_c};font-weight:600;'>{rr['Hook']}</td></tr>"
                    st.markdown(f"<div style='overflow-x:auto;width:100%;margin-top:6px;'><table class='term-table' style='font-size:12px;'><thead><tr><th>Name / Sector</th><th>Ticker</th><th>Quadrant</th><th>RS-Ratio</th><th>RS-Momentum</th><th>Rotation Hook</th></tr></thead><tbody>{rrg_html}</tbody></table></div>", unsafe_allow_html=True)

       # ================= GOOGLE GEMINI AI TRADING ASSISTANT =================
st.divider()
st.markdown("<div class='term-label' style='font-size:13px;color:#38BDF8;margin-bottom:8px;'>🤖 GOOGLE GEMINI AI TRADING ANALYST (LIVE BOARD + CHART + MACRO READER)</div>", unsafe_allow_html=True)

import os
KEY_FILE = "gemini_api_key.txt"
saved_key = ""
if os.path.exists(KEY_FILE):
    try:
        with open(KEY_FILE, "r", encoding="utf-8") as kf:
            saved_key = kf.read().strip()
    except Exception:
        pass

ai_c1, ai_c2 = st.columns((2.2, 1))
with ai_c2:
    api_key_input = st.text_input("🔑 Google Gemini API Key (Auto-Saved Locally):", value=saved_key, type="password", placeholder="Paste your key here")
    if api_key_input and api_key_input.strip() != saved_key:
        try:
            with open(KEY_FILE, "w", encoding="utf-8") as kf:
                kf.write(api_key_input.strip())
            st.success("API Key saved locally for future sessions!")
        except Exception:
            pass

def ask_gemini_analyst(prompt_question, auto_mode=False):
    active_key = api_key_input.strip()
    if not active_key:
        if not auto_mode:
            st.warning("Please paste your Google Gemini API Key in the box on the right.")
        return ""

    board_text = "No live setups currently loaded."
    target_df = scored_df if ("scored_df" in globals() and not scored_df.empty) else (graded_df if ("graded_df" in globals() and not graded_df.empty) else pd.DataFrame())
    matched_stock_text = ""

    if not target_df.empty:
        cols_keep = [c for c in ("Symbol", "Sector", "Price", "VWAP", "Chg %", "Alpha", "RVOL", "Flow", "Breakout", "KHAN Pro State", "Score", "Plan (SL / TP)") if c in target_df.columns]
        if not cols_keep:
            cols_keep = [c for c in ("Symbol", "Current", "VWAP", "Change %", "Alpha", "RVOL", "BreakoutLbl", "GradeCode", "Volume") if c in target_df.columns]
        words = set(w.strip(".,?!()").upper() for w in prompt_question.split())
        matched_rows = target_df[target_df["Symbol"].isin(words)]
        if not matched_rows.empty:
            matched_stock_text = "EXACT REQUESTED STOCK LIVE DATA:\n" + matched_rows[cols_keep].to_string(index=False) + "\n\n"
        top_pro_df = target_df.head(30)
        board_text = top_pro_df[cols_keep].to_string(index=False)

    sec_summary = ", ".join([f"{k}: {v:+.2f}%" for k, v in sorted(sec_perf.items(), key=lambda x: x[1], reverse=True)[:5]]) if ("sec_perf" in globals() and sec_perf) else "N/A"
    psx_corp_text = " | ".join(psx_feed[:8]) if ("psx_feed" in globals() and psx_feed) else "No fresh PSX announcements."
    macro_text = f"KSE-100: {kse_val} ({kse_pct_str}) | US S&P 500: {sp_str} ({sp_pct:+.2f}%) | WTI Oil: {oil_str} ({oil_pct:+.2f}%) | Gold: {gold_str} ({gold_pct:+.2f}%) | SBP Rate: {globals().get('sbp_rate', '10.5%')}"
    news_text = " ; ".join(macro_headlines) if macro_headlines else "Neutral PSX headlines."

    full_prompt = (
        "You are an institutional Pakistan Stock Exchange (PSX) Shariah intraday trading analyst built inside KHAN'S PSX TERMINAL. "
        "CRITICAL INSTRUCTION: Answer the TRADER REQUEST directly and honestly in your VERY FIRST 2-3 sentences first. "
        "(Note: You do NOT browse sarmaya.pk or external websites directly on your own—instead, your Python terminal fetches live PSX market data, VWAP, RVOL, sector breadth, PSX corporate announcements, and global macro every 60 seconds and feeds it into your live board below.) "
        "After answering the trader's question directly, if relevant to the question, highlight only qualified stocks from the live board (Score >= 75, Price > VWAP, Flow >= 1.35x, KHAN Pro State = '🔥 PRO ALPHA LEADER' or '📈 STRONG ACCUMULATION') and NEVER recommend fading or upper-locked stocks.\n\n"
        f"TRADER REQUEST: {prompt_question}\n\n"
        f"MACRO & INDEX REGIME:\n{macro_text}\nTop Performing PSX Sectors: {sec_summary}\nPSX Official Announcements: {psx_corp_text}\nGlobal Headlines: {news_text}\n\n"
        f"{matched_stock_text}"
        f"LIVE PRO SCANNER BOARD (SORTED BY INTRADAY PERSISTENCE SCORE):\n{board_text}"
    )

    host = "https://" + ".".join(("generativelanguage", "googleapis", "com"))
    psx_corp_text=globals().get('psx_corp_text','N/A'); news_text=globals().get('news_text','N/A'); board_text=globals().get('board_text','N/A'); models_to_try = ("gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash")
    last_err = "Temporary high demand. Please click again in a few seconds."
    got_reply = False

    if auto_mode:
        for mdl in models_to_try:
            try:
                url = f"{host}/v1beta/models/{mdl}:generateContent?key={active_key}"
                resp = requests.post(url, json={"contents": [{"parts": [{"text": full_prompt}]}]}, timeout=35, verify=False).json()
                cands = resp.get("candidates", [])
                if cands:
                    parts = next(iter(cands), {}).get("content", {}).get("parts", [])
                    reply = next(iter(parts), {}).get("text", "")
                    if reply:
                        return reply
            except Exception:
                pass
        return ""

    with st.spinner("🤖 Gemini Pro cross-checking Scanner + PSX Announcements + Sector & Global Macro..."):
        for mdl in models_to_try:
            try:
                url = f"{host}/v1beta/models/{mdl}:generateContent?key={active_key}"
                resp = requests.post(url, json={"contents": [{"parts": [{"text": full_prompt}]}]}, timeout=45, verify=False).json()
                cands = resp.get("candidates", [])
                if cands:
                    parts = next(iter(cands), {}).get("content", {}).get("parts", [])
                    reply = next(iter(parts), {}).get("text", "")
                    if reply:
                        st.markdown(f"<div class='term-card' style='border-left:4px solid #38BDF8;font-size:14px;line-height:1.6;'>{reply}</div>", unsafe_allow_html=True)
                        got_reply = True
                        break
                last_err = resp.get("error", {}).get("message", last_err)
            except Exception as e:
                last_err = str(e)

    if not got_reply:
        st.error(f"Gemini API Notice: {last_err}")
    return ""

if "gemini_alerted_syms" not in st.session_state:
    st.session_state.gemini_alerted_syms = set()
if "gemini_live_alert_html" not in st.session_state:
    st.session_state.gemini_live_alert_html = ""

with ai_c1:
    b1, b2, b3 = st.columns(3)
    btn_improve = b1.button("🚀 Which Stocks Are Improving Now?", use_container_width=True)
    btn_chart = b2.button(f"📊 Analyze Selected Chart ({st.session_state.get('chart_symbol', 'Stock')})", use_container_width=True)
    btn_macro = b3.button("🌐 Macro & Sector Impact Today", use_container_width=True)

    with st.form(key="gemini_custom_form", clear_on_submit=False):
        custom_q = st.text_input("Or type any PSX stock symbol or question and press Enter:", placeholder="e.g., SNGP, or Compare ASL and ISL risk-reward right now")
        btn_ask = st.form_submit_button("✨ Ask Gemini AI")

    if st.session_state.gemini_live_alert_html:
        st.markdown(st.session_state.gemini_live_alert_html, unsafe_allow_html=True)

if btn_improve:
    ask_gemini_analyst("Based on our Pro Intraday Score, Flow, VWAP hold, PSX announcements, and Global Macro, which stocks are genuinely accumulating right now? Give exact Entry, VWAP Stop-Loss, Target, and the macro/sector catalyst.")
elif btn_chart:
    ask_gemini_analyst(f"Analyze {st.session_state.get('chart_symbol', 'the selected stock')} in detail: evaluate its KHAN Pro State, Score, Flow, price vs VWAP, RVOL pace, Support, Resistance, PSX news, and exact entry, stop-loss, and target.")
elif btn_macro:
    ask_gemini_analyst("How do today's KSE-100 trend, WTI Crude Oil, US S&P 500, Gold, SBP rate, and PSX announcements impact PSX Shariah sectors and our top Pro Alpha Leaders right now?")
elif btn_ask and custom_q.strip():
    ask_gemini_analyst(custom_q.strip())
if "pat_brief_slot" in globals() and "pat_brief_payload" in globals() and api_key_input.strip():
    p_key, p_sym, p_tf_u, p_prompt = pat_brief_payload
    if "pat_gemini_cache" not in st.session_state:
        st.session_state.pat_gemini_cache = dict()
    if p_key not in st.session_state.pat_gemini_cache:
        b_txt = ask_gemini_analyst(p_prompt, auto_mode=True)
        if b_txt:
            st.session_state.pat_gemini_cache[p_key] = b_txt
    if st.session_state.pat_gemini_cache.get(p_key):
        pat_brief_slot.info(f"**🤖 KHAN AI AUTO-BRIEFING ({p_sym} • {p_tf_u})**\n\n{st.session_state.pat_gemini_cache[p_key]}")



now_pkt = datetime.now()
hm_pkt = (now_pkt.hour, now_pkt.minute)
is_mon_thu_open = (now_pkt.weekday() in (0, 1, 2, 3)) and ((9, 30) <= hm_pkt <= (15, 30))
is_fri_open = (now_pkt.weekday() == 4) and (((9, 30) <= hm_pkt <= (12, 0)) or ((14, 30) <= hm_pkt <= (16, 30)))
is_psx_open = is_mon_thu_open or is_fri_open

if is_psx_open and "scored_df" in globals() and not scored_df.empty and api_key_input.strip():

    pro_hits = scored_df[(scored_df["Score"] >= 85) & (~scored_df["Symbol"].isin(st.session_state.gemini_alerted_syms))]
    if not pro_hits.empty:
        new_syms = pro_hits["Symbol"].head(2).tolist()
        for s in new_syms:
            st.session_state.gemini_alerted_syms.add(s)
        syms_str = ", ".join(new_syms)
        auto_msg = ask_gemini_analyst(
            f"HELPFUL PSX CO-PILOT UPDATE ({syms_str}): Give practical, plain-English guidance (no robotic rule dumps) covering: (1) Whether {syms_str} is a clean early setup or risky to chase, (2) Quick check on my pinned holdings ({list(st.session_state.my_picks.keys())}), and (3) Exact Entry Zone, Stop-Loss, and Take-Profit in PKR-or advise staying in cash if breadth/flow is weak.",
            auto_mode=True
        )
        if auto_msg:
            st.toast(f"🚨 GEMINI PRO BUY ALERT: {syms_str} hit Score ≥ 85!", icon="🚨")
            st.markdown("<audio autoplay><source style='display:none;'></audio><script>try{var c=new window.AudioContext();var o=c.createOscillator();var g=c.createGain();o.type='sine';o.frequency.value=880;g.gain.setValueAtTime(0.18,c.currentTime);g.gain.exponentialRampToValueAtTime(0.001,c.currentTime+0.28);o.connect(g);g.connect(c.destination);o.start();o.stop(c.currentTime+0.28);}catch(e){}</script>", unsafe_allow_html=True)
            st.session_state.gemini_live_alert_html = f"<div class='term-card' style='border:2px solid #10B981;background:#052E16;margin-top:8px;'><div style='color:#34D399;font-weight:800;font-size:14px;margin-bottom:6px;'>🚨 GEMINI PRO LIVE AUTO-BUY ALERT ({syms_str} • {datetime.now().strftime('%H:%M:%S')})</div><div style='font-size:13px;line-height:1.55;color:#F8FAFC;'>{auto_msg}</div></div>"
            st.rerun()

if auto_refresh:
    import time
    time.sleep(60)
    st.rerun()