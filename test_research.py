from streamlit.testing.v1 import AppTest
from research import PAGES, simulate, reconcile
import pandas as pd

def test_research():
    raw=pd.read_csv("Taipower_Data.csv")
    raw["label"]=raw.kpi.str.split(" / ").str[0]
    view,audit=reconcile(raw)
    assert len(audit)==190 and not audit.duplicated(["year","kpi"]).any()
    assert audit.source.str.contains(r"#page=\d+$").all()
    assert audit.value.isna().sum()==17
    assert (audit.original_value.isna() & audit.value.notna()).sum()==117
    pending=audit[audit.prior_review.str.endswith("Pending")]
    assert len(pending)==38 and (pending.original_value==pending.value).sum()==34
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
