"""台電能源轉型儀表板 / Taipower Energy Transition Dashboard."""
from pathlib import Path

import altair as alt
import pandas as pd
import research
import streamlit as st

st.set_page_config(page_title="Taipower Energy Transition", page_icon="⚡", layout="wide")

# ---------- Palette (validated reference slots; light theme locked in config.toml) ----------
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
GRAY, SURFACE, INK, INK_2 = "#c9c9c9", "#ffffff", "#191919", "#666666"
YEARS = [2021, 2022, 2023, 2024, 2025]

# ---------- Data ----------
d = pd.read_csv(Path(__file__).with_name("Taipower_Data.csv"))
d["label"] = d.kpi.str.split(" / ").str[0]
d["zh"] = d.kpi.str.split(" / ").str[1].fillna("")

GROUPS = {
    "氣候 Climate": ["Scope 1", "Coal consumption", "Public utility sales emission factor"],
    "能源 Energy": ["Private thermal", "Net generated", "Purchased power", "Own generation", "Renewable", "System capacity",
                   "Own capacity", "Equipment utilization", "System line loss rate"],
    "環境 Environment": ["Thermal wastewater", "Coal ash", "PM intensity", "SOx intensity", "NOx intensity"],
    "社會 Social": ["Employees", "New employees", "Training attendance", "Safety training", "Community donation cases",
                   "Public welfare", "Customer satisfaction", "Customers"],
    "治理 Governance": ["Government ownership", "Employee indictment"],
    "電網 Grid": ["Smart meter", "Demand response", "Friendly load", "SAIDI", "SAIFI", "Research reports"],
    "財務 Finance": ["Revenue", "Net income", "Assets", "Capital"],
}
def group_of(k):
    return next((g for g, keys in GROUPS.items() if any(k.startswith(x) for x in keys)), "其他 Other")
d["group"] = d.kpi.map(group_of)
d, audit = research.reconcile(d)

LOWER_IS_BETTER = ("Scope", "Public utility sales emission", "System line loss", "PM ", "SOx", "NOx", "SAIDI", "SAIFI")

# Display scaling so axes read in friendly units
SCALE = {"tCO2e": (1e6, "MtCO2e"), "NTD million": (1e3, "NTD billion"), "NTD": (1e6, "NTD million"),
         "households": (1e6, "million households"), "%": (0.01, "%")}
def disp(unit):
    return SCALE.get(unit, (1, unit))
def shown_value(v, unit, status):
    if pd.isna(v):
        return "缺值 missing"
    return ("≈ " if status == "approximate" else "") + fmt(v, unit)

def fmt(v, unit):
    if unit == "cases":
        return f"{v:,.0f} 件 / cases"
    f, u = disp(unit)
    x = v / f
    if unit in ("kgCO2e/kWh","minutes","times"):
        return f"{x:.3f} {u}"
    s = f"{x:,.2f}" if abs(x) < 10 else f"{x:,.1f}" if abs(x) < 1000 else f"{x:,.0f}"
    return f"{s} %" if u == "%" else f"{s} {u}"

# ---------- Styling ----------
st.markdown(
    f"""
    <style>
      .block-container {{padding-top: 2rem; max-width: 1200px;}}
      h1 {{font-weight: 700; letter-spacing: -0.02em;}}
      .sub {{color:{INK_2}; margin-top:-0.6rem; margin-bottom:1.2rem;}}
      div[data-testid="stMetric"] {{background:#f6f8fb; border:1px solid #e6eaf0; border-radius:12px;
                                    padding:14px 16px;}}
      div[data-testid="stMetricLabel"] p {{color:{INK_2}; font-size:0.85rem;}}
      .note {{color:{INK_2}; font-size:0.82rem;}}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("⚡ 台電能源轉型 · Taipower Energy Transition")
st.markdown('<div class="sub">Version 3.0 · 能源政策研究 Energy policy research, 2021–2030</div>', unsafe_allow_html=True)
st.caption("逐年來源請見研究專區 → 資料查證。空白代表缺值。 / Research → Verification lists PDF pages. Blanks indicate missing data.")
if st.radio("工作區 / Workspace", ["儀表板 Dashboard","研究專區 Research"], horizontal=True, key="workspace").endswith("Research"):
    research.render(audit)
    st.stop()

def base_chart(df):
    return alt.Chart(df).properties(height=320)

def style(chart):
    return (chart.configure_view(strokeWidth=0)
            .configure_axis(labelColor=INK_2, titleColor=INK_2, gridColor="#ececec", domainColor="#d0d0d0",
                            tickColor="#d0d0d0", labelFontSize=12, titleFontSize=12, titleFontWeight="normal")
            .configure_legend(labelColor=INK, titleColor=INK_2, orient="top", labelFontSize=12))

tab_kpi, tab_mix, tab_scn, tab_cov, tab_policy, tab_risk, tab_carbon = st.tabs(
    ["📈 指標趨勢 KPI trends", "🔌 發購電結構 Supply mix", "🎯 減碳情境 Scenario", "🧩 資料完整度 Data coverage", "政策評估 Policy", "環境風險 Risk", "碳與能源 Carbon & energy"])

# ================= KPI trends =================
with tab_kpi:
    c1, c2 = st.columns([1, 2])
    group = c1.selectbox("類別 Category", list(GROUPS))
    opts = d[d.group == group].kpi.unique()
    kpi = c2.selectbox("指標 KPI", opts)
    a = d[d.kpi == kpi].sort_values("year").copy()
    unit = a.unit.iloc[0]
    f, u = disp(unit)
    have = a.dropna(subset=["value"])

    if kpi.startswith("Community donation cases"):
        st.caption("台電 2023–2025 年以約數揭露，變化率亦為概估。 / Counts for 2023–25 and related changes are approximate.")
    if a.status.eq("proxy").all():
        st.info("替代指標 / Replacement KPI · " + a.iloc[-1].note.split(" · ")[0])
        if kpi.startswith("Employee indictment"):
            st.caption("2021–24 年列貪污治罪條例案件，2025 年列涉法案件。不能據此判斷反貪宣導成效。 / The legal scope broadens in 2025. Counts do not measure training effectiveness.")
    if kpi in ("SAIDI", "SAIFI"):
        st.caption("2021、2022 年排除指定重大事故，含事故數值見查證頁。 / Selected major outages excluded in 2021–22. See audit notes for inclusive values.")
    if have.empty:
        st.info(f"**{kpi}** 2021–2025 未查得同口徑數值 · No comparable values found.")
    else:
        last, first = have.iloc[-1], have.iloc[0]
        m1, m2, m3 = st.columns(3)
        delta = None
        if len(have) > 1 and first.value != 0:
            ch = (last.value - first.value) / abs(first.value)
            delta = ("≈ " if "approximate" in (first.status, last.status) else "") + f"{ch:+.1%} vs {int(first.year)}"
        m1.metric(f"最新值 Latest ({int(last.year)})", shown_value(last.value, unit, last.status), delta,
                  delta_color="off" if a.status.eq("proxy").all() or kpi.startswith("Community donation cases") else "inverse" if kpi.startswith(LOWER_IS_BETTER) else "normal")
        m2.metric("資料年數 Years with data", f"{len(have)} / {len(YEARS)}")
        missing = [str(y) for y in YEARS if y not in set(have.year)]
        m3.metric("缺值年份 Missing years", ", ".join(missing) if missing else "—")

        a["shown"] = a.value / f
        a["year_s"] = a.year.astype(str)
        a["value_txt"] = [shown_value(r.value, unit, r.status) for r in a.itertuples()]
        yfmt = ".3f" if unit in ("kgCO2e/kWh", "minutes", "times") else ",.2~f"
        x = alt.X("year_s:O", title=None, sort=[str(y) for y in YEARS], scale=alt.Scale(domain=[str(y) for y in YEARS]),
                  axis=alt.Axis(labelAngle=0))
        y = alt.Y("shown:Q", title=u, scale=alt.Scale(zero=False, padding=24), axis=alt.Axis(format=yfmt, tickCount=5))
        tip = [alt.Tooltip("year_s:N", title="年 Year"), alt.Tooltip("value_txt:N", title="數值 Value"),
               alt.Tooltip("status:N", title="狀態 Status")]
        hover = alt.selection_point(fields=["year_s"], nearest=True, on="pointerover", empty=False)
        b = base_chart(a)
        line = b.mark_line(color=BLUE, strokeWidth=2.5).encode(x=x, y=y)
        pts = b.mark_point(filled=True, color=BLUE, size=150, stroke=SURFACE, strokeWidth=2).encode(
            x=x, y=y, tooltip=tip).transform_filter("isValid(datum.shown)")
        rule = b.mark_rule(color="#bbbbbb", strokeDash=[3, 3]).encode(x=x, opacity=alt.condition(hover, alt.value(1), alt.value(0)),
                                                                     tooltip=tip).add_params(hover)
        miss = b.mark_text(color="#9a9a9a", fontSize=11, text="缺值 missing").encode(
            x=x, y=alt.value(300)).transform_filter("!isValid(datum.shown)")
        lbl = b.mark_text(dy=-16, color=INK, fontSize=12, fontWeight="bold").encode(
            x=x, y=y, text="value_txt:N").transform_filter(f"datum.year == {int(last.year)}")
        st.altair_chart(style(rule + line + pts + miss + lbl), width="stretch")
        if missing:
            st.markdown(f'<div class="note">線段中斷處代表缺值，未以零或插值補齊 · Gaps are missing years, not zeros or interpolations.</div>',
                        unsafe_allow_html=True)

    with st.expander("資料表與來源 · Data table & sources"):
        st.dataframe(a[["year", "kpi", "unit", "value", "status", "locator", "source", "note"]], hide_index=True, width="stretch",
                     column_config={"year": st.column_config.NumberColumn("Year", format="%d"),
                                    "source": st.column_config.LinkColumn("原文 Source", display_text="PDF ↗")})

# ================= Supply mix =================
with tab_mix:
    mix = d[d.label.isin(["Own generation", "Purchased power"])].dropna(subset=["value"]).copy()
    mix["series"] = mix.label.map({"Own generation": "自發電 Own generation", "Purchased power": "外購電 Purchased"})
    mix["order"] = mix.label.map({"Own generation": 0, "Purchased power": 1})
    tot = mix.groupby("year").value.transform("sum")
    mix["share"] = mix.value / tot
    mix["twh"] = mix.value / 1000
    mix["year_s"] = mix.year.astype(str)
    mix["seg"] = [f"{t:,.1f} TWh · {s:.0%}" for t, s in zip(mix.twh, mix.share)]

    p = mix[mix.label == "Purchased power"].set_index("year").share
    k1, k2, k3 = st.columns(3)
    k1.metric(f"外購電占比 Purchased share ({p.index.max()})", f"{p.iloc[-1]:.1%}",
              f"{(p.iloc[-1]-p.iloc[0])*100:+.1f} pts vs {p.index.min()}", delta_color="off")
    k2.metric(f"自發＋外購 Own + purchased ({p.index.max()})", f"{mix[mix.year == p.index.max()].twh.sum():,.1f} TWh")
    k3.metric("資料年數 Years with data", f"{mix.year.nunique()} / {len(YEARS)}")

    color = alt.Color("series:N", title=None, scale=alt.Scale(domain=["自發電 Own generation", "外購電 Purchased"], range=[BLUE, ORANGE]))
    mb = alt.Chart(mix).properties(height=260)
    bars = mb.mark_bar(size=40, stroke=SURFACE, strokeWidth=2, cornerRadius=4).encode(
        y=alt.Y("year_s:O", title=None, sort="descending"),
        x=alt.X("twh:Q", title="TWh", stack="zero", axis=alt.Axis(format=",.0f", tickCount=6)),
        color=color, order=alt.Order("order:Q"),
        tooltip=[alt.Tooltip("year_s:N", title="年 Year"), alt.Tooltip("series:N", title="類別"),
                 alt.Tooltip("seg:N", title="數值 Value")])
    txt = mb.transform_stack(stack="twh", groupby=["year_s"], as_=["x0", "x1"], sort=[alt.SortField("order")]) \
        .transform_calculate(mid="(datum.x0 + datum.x1) / 2") \
        .mark_text(color="white", fontSize=12, fontWeight="bold") \
        .encode(y=alt.Y("year_s:O", sort="descending"), x="mid:Q", text="seg:N")
    st.altair_chart(style(bars + txt), width="stretch")
    st.markdown('<div class="note">2022、2025 年分項合計各較淨發購電多 100 GWh。占比採分項合計。 · Shares use component sums, which exceed net supply by 100 GWh in both 2022 and 2025.</div>',
                unsafe_allow_html=True)

# ================= Scenario =================
with tab_scn:
    s1 = d[d.kpi.str.startswith("Scope 1")].dropna(subset=["value"])
    base = s1[s1.year == 2025].value.iloc[0]
    r = st.slider("年減碳率情境 Annual reduction scenario (%)", 0.0, 15.0, 3.0, 0.5) / 100
    hist = pd.DataFrame({"year": s1.year, "mt": s1.value / 1e6, "kind": "歷史 Historical"})
    proj = pd.DataFrame({"year": list(range(2025, 2031)),
                         "mt": [base * (1 - r) ** (y - 2025) / 1e6 for y in range(2025, 2031)],
                         "kind": "情境 Scenario"})
    end = proj.mt.iloc[-1]
    q1, q2, q3 = st.columns(3)
    q1.metric("2025 基準 Baseline", f"{base/1e6:,.2f} MtCO2e")
    q2.metric("2030 情境值 Scenario", f"{end:,.2f} MtCO2e", f"{end/(base/1e6)-1:+.1%} vs 2025", delta_color="inverse")
    q3.metric("2026–2030 累計減量 Cumulative avoided", f"{(base/1e6*5 - proj.mt.iloc[1:].sum()):,.1f} MtCO2e")

    both = pd.concat([hist, proj])
    both["txt"] = both.mt.map(lambda v: f"{v:,.2f} Mt")
    XS = alt.Scale(domain=[2020.6, 2030.6], nice=False, zero=False)
    xq = alt.X("year:Q", title=None, axis=alt.Axis(format="d", tickMinStep=1), scale=XS)
    yq = alt.Y("mt:Q", title="MtCO2e", scale=alt.Scale(zero=False, padding=28))
    band = alt.Chart(pd.DataFrame({"x0": [2025], "x1": [2030.6]})).mark_rect(color="#f1f5fb").encode(
        x=alt.X("x0:Q", scale=XS), x2="x1:Q")
    band_lbl = alt.Chart(pd.DataFrame({"x": [2027.5], "t": ["示意情境 · Illustrative"]})).mark_text(
        color=INK_2, fontSize=12, baseline="top", dy=6).encode(x=alt.X("x:Q", scale=XS), y=alt.value(0), text="t:N")
    sb = alt.Chart(both).properties(height=340)
    lines = sb.mark_line(color=BLUE, strokeWidth=2.5).encode(
        x=xq, y=yq, strokeDash=alt.StrokeDash("kind:N", title=None,
                                             scale=alt.Scale(domain=["歷史 Historical", "情境 Scenario"], range=[[1, 0], [6, 4]]), legend=alt.Legend(symbolType="stroke", symbolStrokeWidth=2.5)))
    dots = sb.mark_point(filled=True, size=90, color=BLUE, stroke=SURFACE, strokeWidth=2).encode(
        x=xq, y=yq, tooltip=[alt.Tooltip("year:Q", format="d", title="年 Year"), alt.Tooltip("kind:N", title="類型"),
                             alt.Tooltip("txt:N", title="排放 Emissions")])
    endlbl = alt.Chart(proj.tail(1).assign(t=f"{end:,.2f} Mt")).mark_text(
        align="left", dx=8, color=INK, fontWeight="bold", fontSize=12).encode(x=alt.X("year:Q", scale=XS), y="mt:Q", text="t:N")
    st.altair_chart(style(band + band_lbl + lines + dots + endlbl), width="stretch")
    st.markdown('<div class="note">範疇一排放，以 2025 報告值為基準按固定年減率推估；非預測，亦非官方目標 · '
                'Scope 1 projected at a constant annual rate from the reported 2025 value — illustrative, not a forecast '
                'or an official target. </div>', unsafe_allow_html=True)

# ================= Coverage =================
with tab_cov:
    st.caption("完整度衡量調整後指標的數值涵蓋率。睦鄰案件 2023–25 年為約數。 / Coverage includes four proxies and approximate community case counts for 2023–25.")
    cov = d.copy()
    cov["state"] = cov.value.notna().map({True: "有數值 Has value", False: "缺值 Missing"})
    cov["year_s"] = cov.year.astype(str)
    cov["value_txt"] = [shown_value(r.value, r.unit, r.status) for r in cov.itertuples()]
    n_have, n_all = int(cov.value.notna().sum()), len(cov)
    v1, v2, v3 = st.columns(3)
    v1.metric(f"資料完整度 Completeness ({n_have}/{n_all} cells)", f"{n_have/n_all:.0%}")
    v2.metric("完全缺值指標 KPIs with no data", int((cov.groupby("kpi").value.count() == 0).sum()))
    by_year = cov.groupby("year").value.count()
    v3.metric(f"資料最多年份 Best-covered year ({by_year.max()} KPIs)", f"{by_year.idxmax()}")

    cov["name"] = cov.label + [f" / {z}" if z else "" for z in cov.zh]
    heat = alt.Chart().mark_rect(stroke=SURFACE, strokeWidth=2, cornerRadius=3).encode(
        x=alt.X("year_s:O", title=None, axis=alt.Axis(orient="top", labelAngle=0, labelFontSize=12)),
        y=alt.Y("name:N", title=None, sort=alt.EncodingSortField("name"), axis=alt.Axis(labelLimit=360, labelFontSize=12)),
        color=alt.Color("state:N", title=None, scale=alt.Scale(domain=["有數值 Has value", "缺值 Missing"], range=[BLUE, "#e3e7ee"]),
                        legend=alt.Legend(orient="top", labelLimit=200)),
        tooltip=[alt.Tooltip("kpi:N", title="指標 KPI"), alt.Tooltip("year_s:N", title="年 Year"),
                 alt.Tooltip("value_txt:N", title="數值 Value"), alt.Tooltip("status:N", title="狀態 Status")],
    ).properties(width=alt.Step(64), height=alt.Step(26))
    heat = alt.FacetChart(data=cov, spec=heat, facet=alt.Facet("group:N", title=None, sort=list(GROUPS),
                          header=alt.Header(labelAngle=0, labelAlign="left", labelAnchor="start", labelOrient="top",
                                            labelFontSize=13, labelFontWeight="bold", labelColor=INK)),
                          columns=1, spacing=14).resolve_scale(y="independent")
    st.altair_chart(style(heat), width="content")
    st.markdown('<div class="note">2016–2020 資料與官方目標尚待蒐集 · 2016–2020 data and official targets remain to be collected.</div>',
                unsafe_allow_html=True)

st.divider()
st.caption("方法參考 Method reference: Guidehouse ComEd CY2025/CY2026 Evaluation Plans; CY2025 Summary Impact Evaluation Report; "
           "PA580 memo. Illinois statutory rules are not Taiwan rules.")

with tab_policy:
    st.header("政策評估 / Policy evaluation")
    research.cite("G","T")
    st.caption("ComEd-inspired evaluation framework adapted to Taiwan; proposed methods, not verified policy impacts. / 參考 ComEd 的評估概念，非已驗證政策成果。")
    questions = [
        ("EQ1 — Decarbonization", "減碳有效性", "Scope 1, sales emission factor / 排放量與售電排放係數", "Baseline and target comparison; counterfactual needed for attribution / 基準與目標比較，歸因需反事實", ("Scope 1", "Public utility sales emission"), "Official targets and counterfactual / 官方目標與反事實"),
        ("EQ2 — Energy Savings", "節能政策成效", "Gross and net MWh; realization rate; NTG / 毛與淨節電量、實現率", "Metering, baseline adjustment and net-to-gross / 電表量測、基準校正與淨毛比", ("Demand response", "System line loss"), "Program-level verified savings and NTG / 方案實測節電與淨毛比"),
        ("EQ3 — Economic Efficiency", "經濟效率", "PVC, PVB, NPV, BCR / 成本效益現值、淨現值、效益成本比", "Discounted incremental resource costs and avoided costs / 增量資源成本與避免成本折現", ("Revenue", "Net income"), "Incremental program costs and avoided costs / 增量方案成本與避免成本"),
        ("EQ4 — Energy Equity", "能源公平", "Participation, energy burden and benefit distribution / 參與率、能源負擔及效益分布", "Compare income and regional groups / 所得與地區分組比較", ("Customers", "Customer satisfaction"), "Household income, bills and participation by group / 分組所得、電費及參與資料"),
        ("EQ5 — Grid Reliability", "供電可靠性", "SAIDI, SAIFI / 停電時間與頻率", "Compare baseline and post-policy reliability, adjust for major events / 前後比較並校正重大事件", ("SAIDI", "SAIFI"), "Outage event records and consistent definitions / 停電事件紀錄與一致定義"),
        ("EQ6 — Policy Implementation", "政策執行成效", "Milestone completion, participation, budget execution / 里程碑、參與及預算執行", "Logic model, process review and stakeholder interviews / 邏輯模型、流程評估及訪談", ("Smart meter", "Research reports"), "Program milestones, budgets and interviews / 方案里程碑、預算與訪談"),
    ]
    st.dataframe(pd.DataFrame([q[:4] for q in questions], columns=["Evaluation Question", "評估面向", "Indicators / 指標", "Method / 方法"]), hide_index=True, width="stretch")
    selected = st.selectbox("Evaluation question / 選擇評估問題", [q[0] for q in questions])
    q = next(q for q in questions if q[0] == selected)
    st.write("**Evidence gap / 待補證據:** " + q[5])
    evidence = d[d.kpi.str.startswith(q[4])][["year","kpi","unit","value","status","locator","source","note"]]
    st.caption("Related historical indicators or proxies only; not causal evaluation results. / 相關歷史指標或代理指標，非因果評估結果。")
    st.dataframe(evidence, hide_index=True, width="stretch")
    st.divider()
    st.subheader("Policy Cost-Benefit Simulator")
    st.caption("政策成本效益模擬｜單位：新台幣百萬元 / NTD million")
    st.warning("假設情境試算，並非台電實際政策成本效益。 / Illustrative scenario, not actual Taipower policy costs or benefits.")
    mode = st.radio("Benefit input / 效益輸入", ["Direct annual benefit / 直接輸入年度效益", "Energy savings / 節電量推估"], horizontal=True)
    left, right = st.columns(2)
    upfront = left.number_input("Initial cost / 初始成本 (NTD million)", min_value=0.0, value=100.0)
    annual_cost = left.number_input("Annual recurring cost / 年度經常成本 (NTD million)", min_value=0.0, value=0.0)
    life = right.slider("Lifetime / 年限", 1, 30, 10, key="policy_life")
    rate = right.slider("Discount rate / 折現率 (%)", 0.0, 15.0, 0.0, 0.5, key="policy_rate") / 100
    if mode.startswith("Direct"):
        annual_benefit = st.number_input("Annual benefit / 年度效益 (NTD million)", min_value=0.0, value=12.0)
    else:
        a,b,c = st.columns(3)
        gross = a.number_input("Gross savings / 毛節電 (MWh/year)", min_value=0.0, value=5000.0)
        ntg = b.slider("Net-to-gross / 淨毛比", 0.0, 1.0, 0.8)
        avoided = c.number_input("Avoided cost / 避免成本 (NTD/MWh)", min_value=0.0, value=3000.0)
        annual_benefit = gross * ntg * avoided / 1e6
        st.caption(f"Net savings / 淨節電: {gross*ntg:,.1f} MWh/year")
    flows = pd.DataFrame([{"Year":t,"PV cost":upfront if t==0 else annual_cost/(1+rate)**t,"PV benefit":0.0 if t==0 else annual_benefit/(1+rate)**t} for t in range(life+1)])
    pvc = flows["PV cost"].sum()
    pvb = flows["PV benefit"].sum()
    npv = pvb-pvc
    cols = st.columns(4)
    for col,label,value in zip(cols,["Present Value of Costs 成本現值","Present Value of Benefits 效益現值","Net Present Value 淨現值","Benefit-Cost Ratio 效益成本比"],[f"{pvc:,.2f}",f"{pvb:,.2f}",f"{npv:,.2f}",f"{pvb/pvc:.2f}" if pvc>0 else "N/A"]):
        col.metric(label,value)
    flows["Cumulative NPV"] = (flows["PV benefit"]-flows["PV cost"]).cumsum()
    st.altair_chart(style(alt.Chart(flows).mark_line(point=True,color=BLUE).encode(x=alt.X("Year:Q",axis=alt.Axis(tickMinStep=1)),y=alt.Y("Cumulative NPV:Q",title="NTD million"),tooltip=["Year","Cumulative NPV"]).properties(height=260)),width="stretch")
    with st.expander("Discounted cash flows / 折現現金流"):
        st.dataframe(flows,hide_index=True)
        st.download_button("Download scenario / 下載試算",flows.to_csv(index=False).encode("utf-8-sig"),"policy_scenario.csv","text/csv")
    st.caption("Year 0 initial cost; constant annual incremental costs and benefits at year-end. No residual value, taxes or unmonetized impacts. Simplified resource-cost model, not a complete TRC or UCT. / 第0年初始成本，年度增量成本效益於年底發生；不含殘值、稅及未貨幣化影響，非完整TRC或UCT。")
with tab_risk:
    st.header("環境風險 / Environmental risk")
    risk=st.selectbox("Risk / 風險",["Flood / 洪水","Heat / 高溫","Fuel supply / 燃料供應","Water / 水資源","Grid / 電網"])
    likelihood=st.slider("Likelihood / 可能性",1,5,3)
    severity=st.slider("Severity / 嚴重度",1,5,3)
    score=likelihood*severity
    st.metric("Illustrative risk score / 示意風險分數",score)
    matrix=pd.DataFrame([[i*j for j in range(1,6)] for i in range(1,6)],index=range(1,6),columns=range(1,6))
    st.dataframe(matrix.style.background_gradient(cmap="YlOrRd",axis=None))
    st.caption("User-assigned scores, not measured probabilities. / 使用者假設評分，非實測機率。")

    st.divider()
    st.subheader("TNFD & TCFD / 自然與氣候相關財務揭露")
    research.cite("N","L","T","C")
    st.caption("Proposed research mapping, not a compliance assessment or verified Taipower disclosure. / 研究架構，非合規認證或已核實台電揭露。")
    framework = st.radio("Framework / 架構", ["TNFD", "TCFD"], horizontal=True)
    pillars = pd.DataFrame([
        ["Governance / 治理","Board oversight, stakeholder and Indigenous engagement / 董事會監督、利害關係人與原住民族參與","Board oversight and management responsibilities / 董事會監督及管理階層責任"],
        ["Strategy / 策略","Nature dependencies, impacts, risks and opportunities / 自然依賴、衝擊、風險與機會","Physical and transition risks, scenario resilience / 實體與轉型風險、情境韌性"],
        ["Risk management / 風險管理","Risk and impact identification, prioritization and monitoring / 風險與衝擊辨識、排序與監測","Identify, assess and manage climate risks / 辨識、評估及管理氣候風險"],
        ["Metrics and targets / 指標與目標","Water, biodiversity, pollution and restoration / 水資源、生物多樣性、污染及復育","GHG emissions, carbon intensity, climate targets / 溫室氣體、碳強度及氣候目標"]
    ],columns=["Pillar / 支柱","TNFD","TCFD"])
    if framework == "TNFD":
        pillars.iloc[2,0] = "Risk and impact management / 風險與影響管理"
    st.dataframe(pillars[["Pillar / 支柱",framework]],hide_index=True,width="stretch")
    if framework == "TNFD":
        st.markdown("**LEAP — Locate, Evaluate, Assess, Prepare / 定位、評估、分析、準備**")
        st.dataframe(pd.DataFrame([
            ["Locate","Map plants, substations and transmission corridors against sensitive ecosystems / 疊合電廠、變電站、輸電線與敏感生態區"],
            ["Evaluate","Assess freshwater and marine dependencies, land use and pollution impacts / 評估淡水與海洋依賴、土地利用及污染衝擊"],
            ["Assess","Assess physical, transition and systemic nature risks and opportunities / 評估自然實體、轉型、系統性風險與機會"],
            ["Prepare","Prioritize mitigation, restoration, targets and disclosure / 規劃減輕衝擊、復育、目標與揭露"]
        ],columns=["Phase","Proposed action / 建議行動"]),hide_index=True,width="stretch")
        items = [
            ("Water scarcity / 缺水","Dependency / 依賴","Cooling water / 冷卻用水","Water withdrawal and basin stress / 取水量與流域水壓力","Water recycling / 水循環","EQ5"),
            ("Marine ecosystem / 海洋生態","Impact / 衝擊","Thermal discharge / 溫排水","Discharge temperature and biodiversity / 排水溫度與生物多樣性","Ecological monitoring / 生態監測","EQ6"),
            ("Habitat fragmentation / 棲地破碎","Impact / 衝擊","Transmission corridors / 輸電廊道","Affected habitat area / 受影響棲地面積","Avoid sensitive sites and restore habitats / 避開敏感區與復育","EQ6"),
            ("Nature restoration / 自然復育","Opportunity / 機會","Site restoration / 場址復育","Restored area / 復育面積","Native habitat restoration / 原生棲地復育","EQ6")]
        prefixes=("Thermal wastewater","Coal ash","PM intensity","SOx intensity","NOx intensity")
        st.markdown("[TNFD official recommendations](https://tnfd.global/recommendations-of-the-tnfd/)")
    else:
        items = [
            ("Extreme heat / 極端高溫","Physical / 實體","Peak demand and asset derating / 尖峰負載與設備降載","SAIDI, SAIFI, peak demand / 停電時間、頻率與尖峰負載","Demand response and cooling / 需量反應與降溫","EQ5"),
            ("Flood and typhoon / 洪水與颱風","Physical / 實體","Asset damage and outages / 設備損壞與停電","Outage duration and repair costs / 停電時間與修復成本","Flood protection and grid hardening / 防洪與電網強韌化","EQ5"),
            ("Carbon pricing / 碳定價","Transition / 轉型","Carbon-related operating costs / 碳相關營運成本","Scope 1 and carbon price / 範疇一與碳價","Low-carbon generation / 低碳發電","EQ1, EQ3"),
            ("Clean energy / 潔淨能源","Opportunity / 機會","Efficiency and renewable deployment / 節能與再生能源","Net MWh saved and emissions / 淨節電與排放","Efficiency investment / 節能投資","EQ1, EQ2")]
        prefixes=("Scope 1","Renewable power purchases","Private thermal","Coal consumption","Public utility sales emission","SAIDI","SAIFI","Demand response","Renewable")
        st.markdown("[TCFD recommendations](https://www.fsb-tcfd.org/recommendations/) · [IFRS S2 climate disclosures](https://www.ifrs.org/issued-standards/ifrs-sustainability-standards-navigator/ifrs-s2-climate-related-disclosures/)")
        st.caption("TCFD recommendations are incorporated into IFRS S2; this mapping does not establish IFRS S2 compliance. / TCFD 建議已納入 IFRS S2，本架構不代表符合 IFRS S2。")
    register = pd.DataFrame(items,columns=["Issue / 議題","Type / 類型","Exposure / 暴露","Proposed KPI / 建議指標","Response / 因應","Policy EQ"])
    st.dataframe(register,hide_index=True,width="stretch")
    issue = st.selectbox("Assess issue / 選擇議題",register["Issue / 議題"],key="framework_issue")
    if register.loc[register["Issue / 議題"]==issue,"Type / 類型"].iloc[0].startswith("Opportunity"):
        st.info("Opportunity: assess potential benefit and feasibility separately. / 機會應另評估潛在效益及可行性。")
    else:
        a,b,c=st.columns(3)
        likelihood_f=a.slider("Likelihood / 可能性",1,5,3,key="framework_likelihood")
        severity_f=b.slider("Severity / 嚴重度",1,5,3,key="framework_severity")
        c.metric("Illustrative priority / 示意優先分數",likelihood_f*severity_f)
    st.caption("Scores are user assumptions, not measured risk probabilities or financial materiality. / 評分為使用者假設，非實測風險機率或財務重大性。")
    with st.expander("Related historical evidence / 相關歷史資料"):
        st.dataframe(d[d.kpi.str.startswith(prefixes)][["year","kpi","unit","value","status","locator","source","note"]],hide_index=True,width="stretch")
        st.caption("Site-level exposure, financial impacts and biodiversity data remain unverified. / 場址暴露、財務衝擊及生物多樣性資料尚待核實。")
    st.download_button("Download framework register / 下載評估架構",register.to_csv(index=False).encode("utf-8-sig"),framework.lower()+"_register.csv","text/csv")

with tab_carbon:
    st.header("範疇一與能源活動 / Scope 1 and energy activity")
    carbon=d[d.kpi.str.startswith(("Scope 1","Renewable power purchases","Private thermal","Coal consumption"))]
    st.dataframe(carbon[["year","kpi","unit","value","status","locator","source","note"]],hide_index=True)
    st.download_button("下載資料 / Download series",carbon.to_csv(index=False).encode("utf-8-sig"),"carbon_and_energy.csv","text/csv")
    st.caption("購電量與燃煤用量僅供分析能源活動，未估算範疇二或三。 / Power purchases and coal use are activity data. Scope 2 and 3 emissions remain unquantified here.")

