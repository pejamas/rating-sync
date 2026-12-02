from pathlib import Path
import sys
root=Path(__file__).resolve().parent.parent
lang=sys.argv[1] if len(sys.argv)>1 else 'en-US'
html=(root/'Configuration/configPage.html').read_text(encoding='utf-8')
js=(root/'Configuration/configPage.js').read_text(encoding='utf-8')
base="""<!doctype html><html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Rating Sync preview</title><style>body{background:#1c1d20;color:#eee;font-family:Arial;margin:40px auto;padding:0 24px;max-width:900px}button,select,input{font:inherit;padding:10px}button,a,summary{cursor:pointer}a{text-decoration:none}.hide{display:none!important}.inputContainer,.selectContainer{display:flex;flex-direction:column;gap:8px}h2{margin-top:0}.resultColumns{font-size:11px;color:#888}.verticalSection{margin-bottom:32px}</style>"""
fixture="""<script>
var demo={UpdatedOrder:['42','43'],SkippedOrder:['44'],IsRunning:false,PercentComplete:100,ProcessedItems:3,TotalItems:3,UpdatedItems:2,SkippedItems:1,ErrorItems:0,UpdatedDetails:{'42':'The Weight\\u001eRT critic none → 94% (MDBList)','43':'Brothers · S1 E6\\u001eIMDb community 7.8 → 8.1 (IMDb dataset)'},SkippedDetails:{'44':'The Inbetweeners\\u001eAlready up to date, IMDb community already matches library (7.8)'},Changes:{'42':[{Rating:'RT critic',Before:null,After:94,Source:'MDBList'}],'43':[{Rating:'IMDb',Before:7.8,After:8.1,Source:'IMDb dataset'}]}};
window.ApiClient={getUrl:(p,q)=>p,getPluginConfiguration:()=>Promise.resolve({OmdbApiKey:'demo',PreferredSource:'Both',UpdateMovies:true,UpdateSeries:true,UpdateEpisodes:true,UpdateCriticRating:true}),getScheduledTasks:()=>Promise.resolve([]),ajax:o=>Promise.resolve(o.url.includes('Progress')?demo:o.url.includes('HistoryReport')?{StartTime:'2026-10-21T05:30:00Z',EndTime:'2026-10-21T05:30:12Z',TotalItems:3,ProcessedItems:3,UpdatedItems:2,SkippedItems:1,ErrorItems:0,Updated:[{Name:'The Weight',Detail:'RT critic none → 94%',Changes:demo.Changes['42']}],Skipped:[{Name:'The Inbetweeners',Detail:'Already up to date, IMDb community already matches library (7.8)'}],Errors:[]}:o.url.includes('History')?[{SessionId:'abc',StartTime:'2026-10-21T05:30:00Z',EndTime:'2026-10-21T05:30:12Z',Scope:'The Weight',TotalItems:3,ProcessedItems:3,UpdatedItems:2,SkippedItems:1,ErrorItems:0},{SessionId:'def',StartTime:'2026-10-20T05:30:00Z',EndTime:'2026-10-20T05:35:00Z',Scope:'Entire library',TotalItems:320,ProcessedItems:320,UpdatedItems:12,SkippedItems:306,ErrorItems:2}]:o.url.includes('Libraries')?[]:o.url.includes('ApiCounters')?{OmdbUsed:42,OmdbHasKey:true,MdbListUsed:1,MdbListHasKey:true,MdbListRateLimitEnabled:true,MdbListLimit:1000}:[])};
window.define=(deps,factory)=>{const Base=class{constructor(view){this.view=view}onResume(){}onPause(){}}; window.Page=factory(Base,{show(){},hide(){}},()=>{});};
</script>"""
end="""<script>var view=document.querySelector('.view');var page=new Page(view);page.onResume({});page.updateProgressUI(view,demo,false);document.querySelector('#progressSection').classList.remove('hide');page.setStatus(view,'completed','Complete · 2 updated');</script></html>"""
out=root/'preview';out.mkdir(exist_ok=True)
# getCurrentLocale drives the UI language; override the stub with the CLI value
# so the preview can be generated for any locale (e.g. `preview.py zh-CN`).
fixture=fixture.replace("getUrl:(p,q)=>p,", "getUrl:(p,q)=>p,getCurrentLocale:()=>'%s'," % lang)
(out/'index.html').write_text(base+html+fixture+'<script>'+js+'</script>'+end+'<script>'+(root/'tools/ui-tests.js').read_text(encoding='utf-8')+'</script>',encoding='utf-8')
print(out/'index.html')
