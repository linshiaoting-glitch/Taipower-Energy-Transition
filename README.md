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
| 資料查證 / Verification | 原始值、參照值、展示值與篩選下載 / Export filtered original, reference and displayed values |

## 執行 / Run

```sh
python -m pip install -r requirements.txt
python test_research.py
python -m streamlit run app.py
```

## 資料界限 / Data boundaries

原始 CSV 和 Excel 保留為草稿。2022–2024 的範疇一展示值依台電報告 PDF 第 78 頁調整，2022–2023 為已四捨五入的氣體分項加總。空白代表缺值。2025 發購電分項較淨額多 100 GWh，原因待查。

The app reads Taipower_Data.csv. Taipower_Master.xlsx and prior Lab drafts are unchanged snapshots. The 2022–24 Scope 1 display uses all listed gases in place of CO₂ alone. The first two totals are derived from rounded components. Blank cells remain missing. 2025 supply components exceed the reported net by 100 GWh. The chart uses their sum for shares.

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

