# 台電能源轉型研究 / Taipower Energy Transition 3.0

在「工作區」選擇「研究專區」，再切換以下七頁。原有七分頁與政策成本效益試算保留在「儀表板」。

Select **Research** in the workspace switcher. The original seven tabs and cost-benefit simulator remain under **Dashboard**.

| 研究頁面 / Research view | 功能 / Use |
|---|---|
| 文獻回顧 / Literature | 依 EQ1–EQ6 篩選研究與限制 / Filter evidence and limitations by question |
| 研究方法 / Methods | 評估設計、資料需求與方法來源 / Designs, data requirements and citations |
| 林口案例 / Linkou | 區分台電措施與建議指標 / Distinguish reported actions from proposed measures |
| 氣候情境 / TCFD | 比較單次停供損失與年度碳成本 / Compare event losses and annual carbon exposure separately |
| 蒙地卡羅 / Monte Carlo | 固定種子重現分位數及門檻分析 / Reproduce percentiles and threshold estimates by seed |
| 參考文獻 / APA 7 | 來源連結與頁碼、章節或文章編號 / Links with page, section or article locators |
| 資料查證 / Verification | 原值、查核值、頁碼與篩選下載 / Export original and reviewed values with pages |

## 執行 / Run

```sh
python -m pip install -r requirements.txt
python test_research.py
python -m streamlit run app.py
```

## 資料界限 / Data boundaries

[Excel 查核表](Taipower_Master.xlsx) · [CSV 逐筆資料](Taipower_Data.csv) · [台電歷年永續報告書 / Taipower reports](https://service.taipower.com.tw/csr/report-download/csr)

2021–2025 年調整後共 38 項指標，190 筆均有值。四項指標整列替換，涵蓋原來的 17 筆缺值。Excel 的 Previous KPIs 保留原有 20 列，含 3 筆反貪宣導人次。原始碳盤查仍有缺口。

All 190 revised observations have values, including approximate counts. Four complete series replace the original measures. The Previous KPIs sheet archives the retired rows. Energy activity cannot be added to Scope 1 or used directly as Scope 2 or 3 emissions.

| 原指標 Previous | 替代指標 Replacement | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---|---:|---:|---:|---:|---:|
| Scope 2 市場法 Market | 外購再生能源 Renewable purchases (GWh) | 11,900 | 15,300 | 19,700 | 25,130 | 26,600 |
| Scope 2 地點法 Location | 民營火力購電 Private thermal purchases (GWh) | 42,700 | 43,700 | 45,300 | 48,000 | 48,700 |
| Scope 3 | 燃煤用量 Coal consumed (million tonnes) | 28.295 | 28.115 | 26.823 | 24.563 | 21.617 |
| 反貪宣導人次 Outreach | 員工涉法起訴案件 Employee indictment cases | 3 | 1 | 1 | 2 | 2 |

各年購電量依序見台電永續報告 PDF 第 7、6、6、7、7 頁，起訴案件見第 44、50、38、37、30 頁。燃煤見 2021 年第 84 頁、2023 年第 71 頁（含 2022 年）、2024 年第 76 頁及 2025 年第 86 頁。CSV 燃煤單位為公噸。2021–24 年列貪污治罪條例案件，2025 年列涉法案件。起訴不代表定罪，無法直接衡量宣導成效。

The CSV records coal in tonnes and links each observation to its source page. The 2025 legal category is broader. Indictments establish neither guilt nor training effectiveness.

### 睦鄰捐助案件數 / Community donation cases

採台電各年度中文永續報告書的睦鄰案件數。2023–2025 年正文以約數揭露，CSV 保留數值並以 `status=approximate` 標示。舊金額查核表已隱藏存檔，未納入現行分析。

Counts refer to annual cases, not unique recipients. The 2023–25 figures are approximate. The archived donation amounts are excluded from analysis.

| 年度 Year | 件數 Cases | 台電永續報告書 Report | 印刷頁 Printed page |
|---|---:|---|---:|
| 2021 | 3,534 | [PDF p. 112](https://service.taipower.com.tw/csr/download/sustainables/Aw/2021_csr.pdf#page=112) | 111 |
| 2022 | 3,758 | [PDF p. 118](https://service.taipower.com.tw/csr/download/sustainables/gK/20230826_%E5%8F%B0%E7%81%A3%E9%9B%BB%E5%8A%9B%E5%85%AC%E5%8F%B8_%E4%B8%AD%E6%96%87_%E5%85%A8%E5%86%8A.pdf#page=118) | 117 |
| 2023 | 約 4,000 | [PDF p. 114](https://service.taipower.com.tw/csr/download/sustainables/az/2023Taipower%20Sustainability%20Report.pdf?download=1#page=114) | 113 |
| 2024 | 約 4,600 | [PDF p. 122](https://service.taipower.com.tw/csr/download/sustainables/5B/2024Taipower_Sustainability_Report-20251105.pdf#page=122) | 121 |
| 2025 | 約 4,300 | [PDF p. 142](https://service.taipower.com.tw/csr/download/sustainables/Bd/2025-Taipower-Sustainability-Report-c.pdf#page=142) | 141 |

Excel 的 Audit 工作表與 CSV 採 PDF 檢視器頁碼。依 prior_review 篩選原狀態，original_value 為原值，value 為本次採用值，note 記錄換算與限制。百分比存為小數。

Use the Audit sheet or filter the CSV by prior_review. Compare original_value with value and see note for conversions. Pages follow the PDF viewer. Percentages are fractions.

- 2022 範疇一採當年報告 PDF p. 46 的 9,848 萬噸。2024 報告 p. 78 分項加總為 9,846 萬噸。 / The stated total takes precedence over rounded gas components.
- 2021–22 稅後損益採台電 114 年院核預算書 PDF p. 90 所列審定數。2023–25 財務取 2025 報告 p. 20。 / Net income uses final accounts through 2024 and CPA figures for 2025.
- SAIDI、SAIFI 依 2023 報告 p. 60 和 2025 報告 p. 71 的實績，2021–22 排除特定重大事故。 / Inclusive figures for those two years are in the notes.
- 2025 友善降載採 p. 90 分項 1,764 次。另有自主降載 49 次。 / Friendly reductions exclude 49 voluntary events.
- 2025 公用售電係數採[能源署公告 PDF p. 1](https://www.moeaea.gov.tw/ecw/populace/content/wHandMenuFile.ashx?file_id=17083&menu_id=27028#page=1)。 / The public utility factor comes from the Energy Administration.
- 2022、2025 年發電加購電各超過淨額 100 GWh。 / Supply shares use component sums. See the rounding note in the 2025 report on PDF p. 69.

所有情境參數為示例。模擬假定事件已發生，不估計年發生率。三項輸入各自獨立，單次損失不可與年度成本直接相加。

Scenario inputs are illustrative. Conditional on one interruption, MW, hours and unit loss follow independent triangular distributions with user-defined modes and relative ranges. Neither event frequency nor network recovery is estimated. The scenarios are independent teaching examples. No official target or compliance assessment is implied.

## 文獻與定位 / References and locators

- Guidehouse. (2025). *ComEd summary impact evaluation report (CY2024).* [p. 4 · Table 2-2 · PDF 8](https://www.ilsag.info/wp-content/uploads/ComEd-CY2024-Summary-Impact-Evaluation-Report-2025-04-28-Final.pdf#page=8) · EQ2 EQ3

- Liu, J.-H., & Chu, C.-C. (2025). Causes and consequences of widespread power blackout across Taiwan on 3 March 2022: A blackout incident investigation in the Taiwan power system. *IEEE Industry Applications Magazine, 31*(1), 48–63. [pp. 48–63 · Abstract 摘要](https://doi.org/10.1109/MIAS.2024.3482869) · EQ5 EQ6

- Taiwan Power Company. (n.d.-a). *Climate change management.* [§ Climate Change Management Framework · 網頁 Web](https://service.taipower.com.tw/csr/en/governance/climate-change-management) · EQ1 EQ3 EQ5

- Taiwan Power Company. (n.d.-b). *台電價值鏈與經營要素 [Value chain and operational elements].* [§ 資源產出 / Outputs · 網頁 Web](https://service.taipower.com.tw/csr/sustainability/value-chain-and-operational-elements) · EQ1 EQ5 EQ6

- Taiwan Power Company. (n.d.-c). *營造生態共融 [Ecological coexistence].* [§ 林口電廠示範案例 / Linkou pilot · 網頁 Web](https://service.taipower.com.tw/csr/esg/environmental/6a86c17c70a1f) · EQ3 EQ4 EQ5 EQ6

- Taiwan Power Company. (2025). *2024 年永續報告書 [2024 sustainability report].* [PDF p. 78 · § 3.2.1 · 2022–2024 溫室氣體排放量統計 / GHG table](https://service.taipower.com.tw/csr/download/sustainables/5B/2024Taipower%20Sustainability%20Report.pdf#page=78) · EQ1

- Task Force on Climate-related Financial Disclosures. (2017). *Recommendations of the Task Force on Climate-related Financial Disclosures.* [pp. 13–16, 25–32 · §§ C–D](https://www.fsb.org/uploads/P290617-5.pdf#page=33) · EQ1 EQ3 EQ5

- Taskforce on Nature-related Financial Disclosures. (2024). *Additional sector guidance: Electric utilities and power generators* (Version 1.0). [pp. 10–18, 19–33, 34–46, 47–55, 68 · LEAP & metrics](https://tnfd.global/wp-content/uploads/2024/06/Additional-Sector-Guidance-Electric-Utilities-and-Power.pdf#page=10) · EQ4 EQ5 EQ6

- van Vliet, M. T. H., Wiberg, D., Leduc, S., & Riahi, K. (2016). Power-generation system vulnerability and adaptation to changes in climate and water resources. *Nature Climate Change, 6*, 375–380. [pp. 375–380 · Abstract 摘要](https://doi.org/10.1038/nclimate2903) · EQ3 EQ5

- Wang, T.-Y., & Lin, C.-Y. (2026). Resilience assessment of interdependent urban infrastructure systems under intensifying typhoon scenarios: Comparing recovery strategies for coupled networks. *International Journal of Disaster Risk Reduction, 135*, Article 106050. [Article 106050 · Abstract 摘要](https://doi.org/10.1016/j.ijdrr.2026.106050) · EQ3 EQ5 EQ6

