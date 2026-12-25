"""Build dashboard.html (self-contained, works offline) from data/."""
import json
import pandas as pd

T = ["ChatGPT", "Gemini", "Claude", "Copilot"]

def rd(name):
    d = pd.read_csv(f"data/{name}.csv", skiprows=2, dtype=str)
    d.columns = ["k"] + T
    for c in T:
        d[c] = pd.to_numeric(d[c].str.replace("%", "").str.replace("<1", "0.5"), errors="coerce")
    return d.dropna(subset=T, how="all").set_index("k")

terms, new, old, five = map(rd, ["terms_geo_latest", "topics_geo_latest", "topics_geo_previous", "topics_geo_5y"])
both = sorted(terms.index.intersection(new.index).intersection(old.index))
countries = [{"n": n, "s": terms.loc[n].tolist(), "t": new.loc[n].tolist(), "p": old.loc[n].tolist()} for n in both]
time = rd("topics_time_5y")
time.index = pd.to_datetime(time.index)
m = time.resample("MS").mean().loc["2023-01":"2026-11"].round(1)
data = {"c": countries,
        "months": [d.strftime("%b %Y") for d in m.index],
        "lines": [m[c].tolist() for c in T],
        "periods": [[round(x[c].mean(), 1) for c in T] for x in (five, old, new)]}

PAGE = r"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Who is second? AI chatbot search interest</title>
<style>
:root{--bg:#eef0f6;--card:#fff;--fg:#151936;--mu:#5b6085;--ln:#d6d9e8;--c0:#0f8a6c;--c1:#3d63dd;--c2:#d9601a;--c3:#8b8fa8;color-scheme:light}
@media(prefers-color-scheme:dark){:root{--bg:#0f1230;--card:#181c42;--fg:#eef0ff;--mu:#a6abd4;--ln:#303567;--c0:#35c9a3;--c1:#7f9cff;--c2:#ff9752;--c3:#7a7fa6;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 "Avenir Next","Segoe UI",system-ui,sans-serif}
main{max-width:980px;margin:auto;padding:32px 18px}h1{font-size:clamp(2.1rem,6vw,3.8rem);line-height:1.05;letter-spacing:-.025em;margin:0 0 12px;max-width:15ch}
h2{font-size:1.5rem;line-height:1.25;margin:56px 0 4px}p{color:var(--mu);margin:4px 0 16px;max-width:65ch}
.card{background:var(--card);border-radius:18px;padding:22px}
button{font:inherit;border:1px solid var(--ln);background:var(--card);color:var(--fg);padding:9px 18px;border-radius:99px;cursor:pointer}
button[aria-pressed=true]{background:var(--fg);color:var(--bg);border-color:var(--fg)}
#dots{display:grid;grid-template-columns:repeat(auto-fill,minmax(30px,1fr));gap:6px;margin:18px 0}
#dots button{aspect-ratio:1;padding:0;border:0;border-radius:7px;transition:background .5s}
#count{font-size:1.5rem;font-weight:600}#tip{min-height:1.6em;margin:0}
.r{display:grid;grid-template-columns:110px 1fr 52px;gap:10px;align-items:center;margin:5px 0;font-size:.9rem}
.r i{height:16px;background:var(--bg);border-radius:4px;overflow:hidden}.r b{display:block;height:100%}.r em{font-style:normal;text-align:right}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}h3{margin:0 0 8px;font-size:1rem}
svg{width:100%;touch-action:pan-y}svg text{fill:var(--mu);font-size:11px}
input,select{font:inherit;width:100%;padding:11px 14px;border-radius:10px;border:1px solid var(--ln);background:var(--card);color:var(--fg)}
.t{max-height:440px;overflow:auto;margin-top:10px;padding:0 14px}table{width:100%;border-collapse:collapse;font-size:.86rem}
th,td{padding:8px 4px;border-bottom:1px solid var(--ln);text-align:right}th:first-child,td:first-child{text-align:left}
th{position:sticky;top:0;background:var(--card);cursor:pointer}:focus-visible{outline:3px solid var(--c1);outline-offset:2px}
</style><main>
<h1>Who comes second to ChatGPT?</h1>
<p>It depends on how you ask Google Trends. Switch the query type and watch the countries change.</p>
<div class="card"><button id="bs" aria-pressed="true">Search terms</button> <button id="bt" aria-pressed="false">Topics</button>
<div id="count" aria-live="polite" style="margin-top:18px"></div><div id="dots"></div><p id="tip">Each square is a country. Tap one to see its shares.</p></div>
<h2>ChatGPT’s share fell as Gemini and Claude rose</h2><p>Average country share among the four tools, using topics. The five-year view hides how recent the change is.</p><div class="cols" id="periods"></div>
<h2>The worldwide picture over time</h2><p>Monthly topic index, where 100 is the highest weekly value. Move across the chart to read a month.</p>
<div class="card"><svg id="chart" viewBox="0 0 640 250" role="img" aria-label="Monthly search interest for four AI tools"></svg><div id="read"></div></div>
<h2>Who moved most?</h2><p>Change in share from the year before to the latest year, in points, using topics. Choose a tool.</p>
<div class="card"><div id="mt"></div><div id="movers"></div></div>
<h2>Compare two countries</h2><p>See how query type and year change the picture side by side.</p>
<div class="cols"><div class="card"><select id="a" aria-label="First country"></select><div id="oa"></div></div><div class="card"><select id="b" aria-label="Second country"></select><div id="ob"></div></div></div>
<h2>Find your country</h2><p>Shares for the latest year using topics, in percent. Select a heading to sort.</p>
<input id="q" placeholder="Type a country name" aria-label="Filter countries"><div class="card t"><table><thead><tr></tr></thead><tbody></tbody></table></div>
<p style="margin-top:12px"><button id="dl">Download country data (CSV)</button></p>
<h2>Read this before quoting</h2>
<p>Source: Google Trends, all categories, web search. These are shares of relative search interest, not users or market share. A falling share does not prove fewer searches. “Latest year” is 25 Dec 2025 to 25 Dec 2026 and is compared with the year before. Only countries with data in all three country files shown here are listed. Values below 1 are treated as 0.5. The findings describe changes, not causes.</p>
</main><script>
const D=__DATA__,N=["ChatGPT","Gemini","Claude","Copilot"],$=s=>document.querySelector(s),col=k=>`var(--c${k})`;
const second=v=>[1,2,3].reduce((a,b)=>v[b]>v[a]?b:a);
let mode="s",pick=null;
const dots=D.c.map(c=>{const b=document.createElement("button");b.title=b.ariaLabel=c.n;b.onclick=()=>{pick=c;tip()};$("#dots").append(b);return b});
function tip(){if(pick)$("#tip").textContent=pick.n+": "+N.map((n,k)=>n+" "+pick[mode][k]+"%").join(", ")}
function show(m){mode=m;const n=[0,0,0,0];D.c.forEach((c,i)=>{const k=second(c[m]);n[k]++;dots[i].style.background=col(k)});
$("#count").innerHTML=[2,1,3].map(k=>`<span style="color:${col(k)}">${N[k]} ${n[k]}</span>`).join("&emsp;");
$("#bs").ariaPressed=m=="s";$("#bt").ariaPressed=m=="t";tip()}
$("#bs").onclick=()=>show("s");$("#bt").onclick=()=>show("t");show("s");
$("#periods").innerHTML=["Five years","Year before","Latest year"].map((h,i)=>`<div class="card"><h3>${h}</h3>`+D.periods[i].map((v,k)=>`<div class="r"><span>${N[k]}</span><i><b style="width:${v}%;background:${col(k)}"></b></i><em>${v}%</em></div>`).join("")+"</div>").join("");
const L=D.months.length,X=j=>35+j*595/(L-1),Y=v=>225-v*2.1,svg=$("#chart");
svg.innerHTML=[0,50,100].map(v=>`<line x1="35" x2="630" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--ln)"/><text x="6" y="${Y(v)+4}">${v}</text>`).join("")+D.months.map((m,j)=>m.startsWith("Jan")?`<text x="${X(j)}" y="245">${m.slice(4)}</text>`:"").join("")+D.lines.map((l,k)=>`<polyline fill="none" stroke="${col(k)}" stroke-width="3" points="${l.map((v,j)=>X(j)+","+Y(v)).join(" ")}"/>`).join("")+'<line id="cur" y1="10" y2="225" stroke="var(--mu)"/>';
function read(j){$("#cur").setAttribute("x1",X(j));$("#cur").setAttribute("x2",X(j));$("#read").innerHTML="<b>"+D.months[j]+"</b> "+N.map((n,k)=>`<span style="color:${col(k)}">&emsp;${n} ${D.lines[k][j]}</span>`).join("")}
svg.onpointermove=svg.onpointerdown=e=>{const r=svg.getBoundingClientRect(),x=(e.clientX-r.left)*640/r.width;read(Math.max(0,Math.min(L-1,Math.round((x-35)/595*(L-1)))))};read(L-1);
const rows=D.c.map(c=>[c.n,...c.t,Math.round((c.t[2]-c.p[2])*10)/10]);let key=0,dir=1;
function table(){const q=$("#q").value.toLowerCase();$("tbody").innerHTML=rows.filter(r=>r[0].toLowerCase().includes(q)).sort((a,b)=>(a[key]>b[key]?1:a[key]<b[key]?-1:0)*dir).map(r=>"<tr>"+r.map(v=>`<td>${v}</td>`).join("")+"</tr>").join("")}
["Country",...N,"Claude change"].forEach((h,i)=>{const th=document.createElement("th");th.innerHTML=`<button style="border:0;padding:0;background:none">${h}</button>`;th.onclick=()=>{dir=key==i?-dir:(i?-1:1);key=i;table()};$("thead tr").append(th)});
$("#q").oninput=table;table();
function movers(k){[...$("#mt").children].forEach((b,i)=>b.ariaPressed=i==k);
const a=D.c.map(c=>[c.n,Math.round((c.t[k]-c.p[k])*10)/10]).sort((x,y)=>Math.abs(y[1])-Math.abs(x[1])).slice(0,10).sort((x,y)=>y[1]-x[1]),mx=Math.max(1,...a.map(r=>Math.abs(r[1])));
$("#movers").innerHTML=a.map(r=>`<div class="r"><span>${r[0]}</span><i><b style="width:${Math.abs(r[1])/mx*100}%;background:${col(k)}"></b></i><em>${r[1]>0?"+":""}${r[1]}</em></div>`).join("")}
N.forEach((n,k)=>{const b=document.createElement("button");b.textContent=n;b.onclick=()=>movers(k);$("#mt").append(b," ")});movers(2);
[["a","Pakistan"],["b","United States"]].forEach(([id,def])=>{const s=$("#"+id);D.c.forEach((c,i)=>s.add(new Option(c.n,i,false,c.n==def)));
s.onchange=()=>{const c=D.c[s.value];$("#o"+id).innerHTML=[["Search terms, latest year","s"],["Topics, latest year","t"],["Topics, year before","p"]].map(([h,m])=>`<h3 style="margin-top:14px">${h}</h3>`+c[m].map((v,k)=>`<div class="r"><span>${N[k]}</span><i><b style="width:${v}%;background:${col(k)}"></b></i><em>${v}%</em></div>`).join("")).join("")};s.onchange()});
$("#dl").onclick=()=>{const head=["Country",...["terms_latest","topics_latest","topics_previous"].flatMap(p=>N.map(n=>p+"_"+n))];
const csv=[head,...D.c.map(c=>['"'+c.n+'"',...c.s,...c.t,...c.p])].map(r=>r.join(",")).join("\n");
const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([csv],{type:"text/csv"}));a.download="ai_search_interest.csv";a.click()};
</script></html>"""

with open("dashboard.html", "w", encoding="utf-8") as f:
    f.write(PAGE.replace("__DATA__", json.dumps(data)))
print(f"Saved dashboard.html with {len(both)} countries")
