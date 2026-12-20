from streamlit.testing.v1 import AppTest
from research import PAGES, simulate, reconcile
import pandas as pd

def test_research():
    raw=pd.read_csv("Taipower_Data.csv")
    raw["label"]=raw.kpi.str.split(" / ").str[0]
    view,audit=reconcile(raw)
    assert len(audit)==190 and not audit.duplicated(["year","kpi"]).any()
    assert audit.source.str.contains(r"#page=\d+$").all()
    assert audit.value.notna().all() and audit.kpi.nunique()==38
    assert audit.groupby("kpi").year.apply(lambda y: set(y)==set(range(2021,2026))).all()
    proxies=audit[audit.status=="proxy"]
    assert len(proxies)==20 and proxies.prior_review.str.endswith("Missing").sum()==17
    assert proxies.groupby("kpi").unit.nunique().eq(1).all()
    assert proxies.groupby("unit").size().to_dict()=={"GWh":10,"cases":5,"tonnes":5}
    assert not audit.kpi.str.startswith(("Scope 2","Scope 3","Anti-corruption")).any()
    donation=audit[audit.status=="source_conflict"].squeeze()
    assert donation.year==2022 and donation.value==104527000 and donation.original_value==1045270000
    assert view[view.label=="Scope 1 emissions"].value.dropna().tolist()==[98771000,98480000,93480000,91450000,88480000]
    assert simulate(1000,42,50,4,3000,0).loss_million_NTD.eq(.6).all()
    assert simulate(1000,42,50,4,3000,.3).equals(simulate(1000,42,50,4,3000,.3))
    app=AppTest.from_file("app.py",default_timeout=30).run()
    assert not app.exception and len(app.tabs)==7
    assert {"20.00","1.20"} <= {m.value for m in app.metric}
    app.radio(key="workspace").set_value("研究專區 Research").run()
    for p in PAGES:
        app.selectbox(key="research_page").select(p).run()
        assert not app.exception
        print(p,len(app.get("download_button")))
        if p==PAGES[3]:
            app.number_input[0].set_value(60.).run()
        if p==PAGES[4]:
            assert app.number_input[0].value==60
            app.slider[0].set_value(0).run()
            assert app.metric[1].value=="0.720"
        if p==PAGES[6]:
            app.selectbox[-2].select("差異 / Difference").run()
            assert len(app.dataframe[-1].value)==9
    app.radio(key="workspace").set_value("儀表板 Dashboard").run()
    assert not app.exception
if __name__=="__main__":
    test_research()
