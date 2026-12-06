import pandas as pd, sys
RUN=sys.argv[1]
a=pd.read_csv(RUN+"/data/analysis.csv",keep_default_na=False)
r=pd.read_csv("cache/rc1.csv",keep_default_na=False)
m=a.merge(r,on="doi")
print("n",len(m),"exposure mismatch",(m.exposure.astype(str)!=m.rc_exposure.astype(str)).sum(),
      "q1 mismatch",(m.final_q1!=m.rc_q1).sum(),"q2 mismatch",(m.final_q2!=m.rc_q2).sum())
print(m[m.final_q1!=m.rc_q1][["doi","final_q1","rc_q1","final_q2","rc_q2"]].head(10).to_string())
s=m.sample(20,random_state=77)
print("20 random: matches",(s.exposure.astype(str)==s.rc_exposure.astype(str)).sum())
m["e"]=m.e_primary.astype(int); m["x"]=m.exposure.astype(int)
for c in ["final_is_last_dl","author_resp_after_final","later_q1text_noanswer","noresp_in_final","q1_occurrences","n_dec_letters"]:
    g=m.groupby([m[c].astype(int).clip(upper=3),"x"]).agg(n=("e","size"),ev=("e","sum")).unstack()
    print("\n",c);print(g.to_string())
m["struct"]=m.final_is_last_dl.astype(int)
print(pd.crosstab(m.final_title.str[:18],m.x).head(12))
m[["doi","final_is_last_dl","author_resp_after_final","later_q1text_noanswer","noresp_in_final","n_dec_letters"]].to_csv("cache/struct.csv",index=False)
