"""Bilingual research views. Never write to the historical CSV."""
from random import Random
import altair as alt
import pandas as pd
import streamlit as st

ROOT = "https://service.taipower.com.tw/csr/"
# APA citation, source, locator, policy questions, interpretation
SOURCES = {
"G": ("Guidehouse. (2025). *ComEd summary impact evaluation report (CY2024).*",
"https://www.ilsag.info/wp-content/uploads/ComEd-CY2024-Summary-Impact-Evaluation-Report-2025-04-28-Final.pdf#page=8",
"p. 4 · Table 2-2 · PDF 8", "EQ2 EQ3",
"核實毛節電量後，再用淨毛比估算可歸因的節電量。需量反應容量不能替代年度節電量。 / Apply net-to-gross to verified gross savings. Demand response capacity alone cannot establish annual savings."),
"B": ("Liu, J.-H., & Chu, C.-C. (2025). Causes and consequences of widespread power blackout across Taiwan on 3 March 2022: A blackout incident investigation in the Taiwan power system. *IEEE Industry Applications Magazine, 31*(1), 48–63.",
"https://doi.org/10.1109/MIAS.2024.3482869", "pp. 48–63 · Abstract 摘要", "EQ5 EQ6",
"303 停電案例說明單一事件的影響規模。年度可靠性仍需全年停電紀錄，也不能直接把這次事故歸因於氣候。 / The March blackout illustrates event severity. Annual reliability needs a full outage log and climate attribution requires separate evidence."),
"C": ("Taiwan Power Company. (n.d.-a). *Climate change management.*",
ROOT+"en/governance/climate-change-management","§ Climate Change Management Framework · 網頁 Web", "EQ1 EQ3 EQ5",
"台電以 IPCC 和 IEA 情境評估策略韌性。本頁採自訂壓力測試，未重建台電模型。 / Taipower considers IPCC and IEA scenarios. Our stress tests use independent assumptions."),
"A": ("Taiwan Power Company. (n.d.-b). *台電價值鏈與經營要素 [Value chain and operational elements].*",
ROOT+"sustainability/value-chain-and-operational-elements","§ 資源產出 / Outputs · 網頁 Web","EQ1 EQ5 EQ6",
"公司層級的排放與發購電數據提供比較基準，無法直接推估單一電廠的取水量。 / Corporate emissions and supply provide context but cannot establish site withdrawals."),
"L": ("Taiwan Power Company. (n.d.-c). *營造生態共融 [Ecological coexistence].*",
ROOT+"esg/environmental/6a86c17c70a1f","§ 林口電廠示範案例 / Linkou pilot · 網頁 Web","EQ3 EQ4 EQ5 EQ6",
"林口案例把供水與減碳法規連到財務風險。評估公平性仍需在地社群參與及分配資料。 / Linkou connects water and carbon rules to financial exposure. Equity needs local engagement and distributional evidence."),
"R": ("Taiwan Power Company. (2025). *2024 年永續報告書 [2024 sustainability report].*",
ROOT+"download/sustainables/5B/2024Taipower%20Sustainability%20Report.pdf#page=78","PDF p. 78 · § 3.2.1 · 2022–2024 溫室氣體排放量統計 / GHG table","EQ1",
"表中 CO₂ 僅是一種氣體。比較年度直接排放時，需統一氣體範圍及單位。 / The CO₂ column covers one gas. Harmonize gases and units before comparing direct emissions."),
"T": ("Task Force on Climate-related Financial Disclosures. (2017). *Recommendations of the Task Force on Climate-related Financial Disclosures.*",
"https://www.fsb.org/uploads/P290617-5.pdf#page=33","pp. 13–16, 25–32 · §§ C–D","EQ1 EQ3 EQ5",
"用不同氣候條件檢驗策略是否仍然有效，並列明財務影響路徑。 / Test resilience under contrasting conditions and specify financial transmission channels."),
"N": ("Taskforce on Nature-related Financial Disclosures. (2024). *Additional sector guidance: Electric utilities and power generators* (Version 1.0).",
"https://tnfd.global/wp-content/uploads/2024/06/Additional-Sector-Guidance-Electric-Utilities-and-Power.pdf#page=10","pp. 10–18, 19–33, 34–46, 47–55, 68 · LEAP & metrics","EQ4 EQ5 EQ6",
"先定位營運場址與敏感區，再評估依賴、影響及風險。用全公司平均值容易掩蓋場址差異。 / Locate sensitive areas before assessing dependencies and impacts. Company averages can mask local exposure."),
"V": ("van Vliet, M. T. H., Wiberg, D., Leduc, S., & Riahi, K. (2016). Power-generation system vulnerability and adaptation to changes in climate and water resources. *Nature Climate Change, 6*, 375–380.",
"https://doi.org/10.1038/nclimate2903","pp. 375–380 · Abstract 摘要","EQ3 EQ5",
"水文與氣溫變化會影響發電。林口的限水損失仍須用當地水源及機組資料校準。 / Water and temperature affect generation. Linkou loss estimates need local water and unit data."),
"W": ("Wang, T.-Y., & Lin, C.-Y. (2026). Resilience assessment of interdependent urban infrastructure systems under intensifying typhoon scenarios: Comparing recovery strategies for coupled networks. *International Journal of Disaster Risk Reduction, 135*, Article 106050.",
"https://doi.org/10.1016/j.ijdrr.2026.106050","Article 106050 · Abstract 摘要","EQ3 EQ5 EQ6",
"高雄研究用蒙地卡羅分析交通與電力復原。此處只模擬假設停供損失，未複製其網路模型。 / The Kaohsiung study models coupled transport and power recovery. Our simulation estimates hypothetical interruption losses only.")
}

def cite(*ids):
    st.caption("  ·  ".join(f"[{i} ｜ {SOURCES[i][2]}]({SOURCES[i][1]})" for i in ids))

def csv(df, name):
    st.download_button("下載 CSV / Download CSV", df.to_csv(index=False).encode("utf-8-sig"), name+".csv", "text/csv", key="file_"+name)

GASES = {2022:[9775,25,31,12,3,0,0], 2023:[9286,27,26,8,1,0,0], 2024:[9085,25,25,7,3,0,0]}
# Raw CSV units, selected cross-checks from the outputs section.
OUTPUTS = {"Scope 1 emissions":88480000, "System line loss rate":.0319,
           "Own generation":168100, "Purchased power":84400,
           "Net generated and purchased power":252400, "Equipment utilization":.712,
           "PM intensity":6, "SOx intensity":54, "NOx intensity":150,
           "New employees":2328, "Training attendance":127503, "Research reports":215,
           "Customer satisfaction":96.4, "Net income":74600, "Revenue":951600}

def reconcile(raw):
    view = raw.copy()
    audit = raw[["year","kpi","unit","value","source","status"]].copy()
    audit["reference_value"] = float("nan")
    audit["review"] = "待核對 / Pending"
    audit.loc[raw.value.isna(),"review"] = "缺值 / Missing"
    audit["locator"] = ""
    audit["reference_url"] = ""
    for i,row in raw.iterrows():
        if row.year in GASES and row.label == "Scope 1 emissions":
            val, ref = sum(GASES[row.year])*10000, "R"
        elif row.year == 2025 and row.label in OUTPUTS:
            val, ref = OUTPUTS[row.label], "A"
        else:
            continue
        audit.loc[i,["reference_value","locator","reference_url"]] = [val,SOURCES[ref][2],SOURCES[ref][1]]
        if pd.isna(row.value):
            continue
        same = abs(row.value-val)<1e-8
        audit.at[i,"review"] = "相符 / Match" if same else "差異 / Difference"
        if ref=="R" and row.value == GASES[row.year][0]*10000:
            view.at[i,"value"] = val
            view.at[i,"source"] = SOURCES[ref][1]
            view.at[i,"status"] = "各氣體加總 / Sum of rounded gases" if row.year<2024 else "直接排放 / Reported direct"
        elif same:
            view.at[i,"source"] = SOURCES[ref][1]
            view.at[i,"status"] = "來源數字相符 / Source match"
    audit["display_value"] = view.value
    audit["display_status"] = view.status
    return view,audit

def literature(refs=False):
    st.subheader("參考文獻 / APA 7 references" if refs else "文獻回顧 / Literature review")
    st.caption("PDF 標示檔案頁序，pp. 為印刷頁碼。網頁以章節定位，期刊標明查閱摘要或文章編號。 / PDF numbers count file pages. Other pages follow print pagination. Web and abstract locators are marked.")
    if not refs:
        st.info("電力韌性需同時看場址用水、電網復原和政策淨效益。三者分別需要場址、事件與方案資料。 / Assess water exposure at the site, recovery by event, and net benefits by program.")
    eq = st.selectbox("依評估問題篩選 / Filter by question",["全部 All"]+[f"EQ{i}" for i in range(1,7)], key="lit"+str(refs))
    rows=[]
    for k,(name,url,loc,eqs,note) in SOURCES.items():
        if eq.startswith("EQ") and eq not in eqs:
            continue
        entry=name+(" Retrieved December 20, 2026, from" if "n.d." in name else "")+" "+url
        with st.container(border=True):
            if not refs:
                st.write(note)
            st.markdown(entry if refs else name)
            cite(k)
            st.caption(eqs)
        rows.append([k,entry.replace("*",""),loc,eqs,note])
    csv(pd.DataFrame(rows,columns=["ID","APA 7","Locator","EQ","Review"]), "references" if refs else "literature")

def methods():
    st.subheader("研究方法 / Research methodology")
    st.caption("分析設計與限制 / Study design and limitations")
    for n,(topic,body,ids) in enumerate([
        ("減碳 / Decarbonization","統一範疇一邊界後，比較年度總量與基準年。控制發電量和燃料組合後才能討論政策貢獻。 / Compare annual Scope 1 with a consistent baseline. Account for generation and fuel mix before attribution.","RT"),
        ("節能 / Energy savings","用天氣校正後的基準用電減實際用電，核實毛節電量，再乘淨毛比。缺少電表及對照組時僅能試算。 / Multiply verified weather-adjusted gross savings by NTG. Meter and comparison data are needed.","G"),
        ("經濟效率 / Efficiency","折現每年增量成本及效益。NPV 為效益現值減成本現值，BCR 為兩者相除。避免重複計入停供損失。 / Discount incremental flows. Subtract costs from benefits for NPV and divide for BCR. Count avoided outages once.","TG"),
        ("能源公平 / Equity","依所得及地區比較家戶電費占所得比、參與戶占符合資格戶比率，另記錄原住民族參與。現有滿意度不能回答分配問題。 / Compare bill burden and eligible participation by income and region. Document Indigenous engagement separately. Satisfaction cannot establish equity.","NL"),
        ("可靠性 / Reliability","用戶停電分鐘總和、用戶停電次數總和各除以服務戶數，得到 SAIDI 與 SAIFI。重大事件採一致排除規則。 / Divide customer minutes and interruptions by customers served. Keep event exclusions consistent.","BWV"),
        ("執行 / Implementation","核對到期里程碑中按時完成的比例，再用訪談查明延誤原因。需計畫時程與完成紀錄。 / Compare on-time milestones with all due milestones and investigate delays through interviews. Obtain project logs.","LN")
    ],1):
        st.markdown(f"**EQ{n} · {topic}**")
        st.write(body)
        cite(*ids)
    st.caption("本專案自行設計六題。文獻提供方法或案例背景。 / The six questions are this project's design. Citations supply methods or case context.")

def linkou():
    st.subheader("林口電廠 / Linkou Power Plant")
    st.write("台電於 2024 年啟動 TNFD，2025 年完成林口燃煤示範。以下依公司公開資料整理。 / Taipower began TNFD work in 2024 and completed its Linkou coal pilot in 2025.")
    cite("L","N")
    for title,note in [
        ("L · 定位 Locate · pp. 10–18","林口電廠直接營運。界定廠區及排水接收環境。 / Focus on direct operations and receiving waters at Linkou."),
        ("E · 評估 Evaluate · pp. 19–33","營運依賴水與土地，影響包括海域排水、噪音及廢棄物。 / Operations depend on water and space and affect marine waters, noise levels and waste streams."),
        ("A · 評判 Assess · pp. 34–46","台電選取外部供水不穩與減碳法規成本兩項進行財務分析。 / Taipower examined financial exposure to water restrictions and tighter carbon rules."),
        ("P · 準備 Prepare · pp. 47–55","台電列出因應措施。下方建議指標需另取得場址紀錄。 / Taipower lists responses. Proposed measures below require site records.")]:
        st.markdown("**"+title+"**")
        st.write(note)
    cases={
        "限水 / Water restrictions":("蓄水維護、雨水調度及乾旱演練 / Maintain storage, reuse rainwater and run drought drills","限水時數、減發 MWh、替代電力成本 / Restricted hours, lost MWh and replacement cost","EQ3 · EQ5"),
        "海域排水 / Marine discharge":("水質自動監測及第三方生態調查 / Monitor effluent and commission ecological surveys","排水溫差與基準區物種豐富度 / Discharge temperature differential and reference-site species richness","EQ4 · EQ6"),
        "積淹水 / Flooding":("維護排水設施、測試抽水機 / Maintain drainage and test pumps","積水深度、設備復原時數 / Flood depth and recovery hours","EQ5 · EQ6")}
    response,kpi,eq=cases[st.radio("議題 / Issue", list(cases),horizontal=True)]
    with st.container(border=True):
        st.markdown("**台電揭露 / Reported response**　"+response)
        st.markdown("**研究建議 / Proposed KPI**　"+kpi)
        st.caption(eq+" · 未取得場址實測值 / No site measurements in this dataset")
        cite("L")

def simulate(n,seed,mw,hours,price,spread):
    rng=Random(seed)
    def draw(x):
        return rng.triangular(x*(1-spread),x*(1+spread),x)
    df=pd.DataFrame([(draw(mw),draw(hours),draw(price)) for _ in range(n)],columns=["MW","hours","NTD_MWh"])
    df["loss_million_NTD"]=df.MW*df.hours*df.NTD_MWh/1e6
    return df

def scenario(mc):
    st.subheader("蒙地卡羅模擬 / Monte Carlo simulation" if mc else "TCFD 氣候情境分析 / Climate scenarios")
    st.info("假設單次停供事件與年度碳成本，兩者分列。所有參數由研究者設定，未經台電校準。 / Illustrative event loss and annual carbon exposure use separate time bases. All inputs are hypothetical.")
    cite(*("WV" if mc else "TCL"))
    presets={"基準 / Base":(50,4,3000,300),"轉型壓力 / Transition stress":(50,4,3000,900),"實體壓力 / Physical stress":(100,12,3000,300)}
    st.session_state.setdefault("stress_inputs",{})
    current=st.radio("情境 / Scenario",list(presets),horizontal=True,key="stress_choice")
    values=st.session_state.stress_inputs
    defaults=values.get(current,presets[current])
    cols=st.columns(4)
    labels=["受影響負載 / MW","停供小時 / Hours","損失單價 / NT$/MWh","碳價 / NT$/tCO₂e"]
    mw,h,p,c=tuple(col.number_input(label,0.,1e7,float(v),key=f"stress_{current}_{i}") for i,(col,label,v) in enumerate(zip(cols,labels,defaults)))
    values[current]=(mw,h,p,c)
    if not mc:
        emissions=st.number_input("假設每年計價排放量 / Annual priced emissions (tCO₂e)",0.,1e10,100000.)
        rows=[]
        for name,base in presets.items():
            m,t,price,carbon=values.get(name,base)
            rows.append([name,m,t,price,carbon,m*t,m*t*price/1e6,carbon*emissions/1e6,emissions])
        frame=pd.DataFrame(rows,columns=["情境 Scenario","MW","h","NTD/MWh","NTD/t","未供電 MWh","單次損失 Event (NT$M)","年碳成本 Annual (NT$M)","tCO2e/year"])
        st.caption("編輯後可切換情境比較。單次損失 = MW × 小時 × 單價。年度碳成本 = 計價排放量 × 碳價。 / Edit each case to compare. Event loss = MW × hours × unit loss. Annual carbon cost = priced tonnes × price.")
        for col,metric in zip(st.columns(2),frame.columns[6:8]):
            col.markdown("**"+metric+"**")
            col.bar_chart(frame.set_index("情境 Scenario")[[metric]],height=225,color="#19746b")
        st.dataframe(frame,hide_index=True)
        csv(frame,"illustrative_stress")
        st.write("實體風險可比較備援供電與防洪投資，轉型風險可比較減排投資與碳成本。 / Compare backup power and flood defenses for physical risks, and abatement costs against carbon exposure for transition risks.")
        return
    st.caption("只模擬單次停供。負載、時數、單價獨立採三角分布，眾數為輸入值，上下界依幅度設定。碳價僅用於 TCFD 年度比較。 / Independent triangular draws around the three event inputs. Carbon price applies only to annual TCFD comparisons.")
    a,b,c1=st.columns(3)
    spread=a.slider("上下幅度 / Range ±%",0,100,30)/100
    n=b.selectbox("次數 / Draws",[1000,5000,10000],index=1)
    seed=c1.number_input("亂數種子 / Seed",0,999999,42)
    df=simulate(n,seed,mw,h,p,spread)
    x=df.loss_million_NTD
    threshold=st.number_input("單次損失門檻 / Loss threshold (NT$M)",min_value=0.,value=1.)
    for col,label,val in zip(st.columns(4),["P10","P50","P90","超過門檻 / Above"],[*(f"{v:,.3f}" for v in x.quantile([.1,.5,.9])),f"{(x>threshold).mean():.1%}"]):
        col.metric(label,val)
    st.caption("P90 表示模擬損失的第 90 百分位，單位為新台幣百萬元。超過門檻比例以事件已發生為條件。 / Percentiles in NT$ millions are conditional on an interruption.")
    if x.min()==x.max():
        st.info("所有結果相同 / All draws are identical")
    else:
        counts=pd.cut(x,30).value_counts(sort=False)
        chart=pd.DataFrame({"lo":pd.IntervalIndex(counts.index).left,"hi":pd.IntervalIndex(counts.index).right,"count":counts.values})
        st.altair_chart(alt.Chart(chart).mark_bar(color="#19746b").encode(x=alt.X("lo:Q",title="損失 / Loss (NT$M)",bin="binned"),x2="hi:Q",y=alt.Y("count:Q",title="次數 / Draws"),tooltip=["lo","hi","count"]).properties(height=245),width="stretch")
    csv(df.assign(scenario=current,seed=seed,spread=spread,mode_MW=mw,mode_hours=h,mode_price=p,threshold=threshold,draws=n),"hypothetical_event")

def verification(audit):
    st.subheader("資料查證 / Data verification")
    st.write("2022–2024 原始範疇一欄位只計 CO₂。新版以報告各氣體的萬公噸 CO₂e 數值加總後乘 10,000。2024 年另以報告直接排放總量核對。 / The original series used CO₂ alone. The display sums rounded gas components and converts to tonnes. The 2024 total also matches the report narrative.")
    cite("R","A")
    gases=pd.DataFrame.from_dict(GASES,orient="index",columns=["CO₂","CH₄","N₂O","SF₆","HFC","PFCs","NF₃"])
    gases["總計 / Total"]=gases.sum(axis=1)
    st.dataframe(gases)
    st.caption("單位為萬公噸 CO₂e。2025 網頁發電加購電比淨發購電多 100 GWh，差異原因待查。發購電圖以分項合計為分母。 / Units above are 10,000 tCO₂e. 2025 supply components exceed the reported net total by 100 GWh. Shares use the component sum.")
    a,b=st.columns(2)
    year=a.selectbox("年 / Year",["全部 All"]+sorted(audit.year.unique().tolist()))
    state=b.selectbox("狀態 / Review",["全部 All"]+sorted(audit.review.unique().tolist()))
    rows=audit.copy()
    if year!="全部 All":
        rows=rows[rows.year==year]
    if state!="全部 All":
        rows=rows[rows.review==state]
    st.caption("相符僅表示數字與換算單位一致。待核對列保留草稿來源。 / Match covers numeric agreement after conversion. Pending rows retain draft links.")
    st.dataframe(rows[["year","kpi","review","unit","value","reference_value","display_value","locator","reference_url","source"]],hide_index=True,column_config={"reference_url":st.column_config.LinkColumn("原文 / Source")})
    csv(rows,"evidence_audit")

PAGES=["文獻回顧 Literature","研究方法 Methods","林口案例 Linkou","氣候情境 TCFD","蒙地卡羅 Monte Carlo","參考文獻 APA 7","資料查證 Verification"]

def render(audit):
    page=st.selectbox("研究專區 / Research",PAGES,key="research_page")
    [literature,methods,linkou,lambda:scenario(False),lambda:scenario(True),lambda:literature(True),lambda:verification(audit)][PAGES.index(page)]()
