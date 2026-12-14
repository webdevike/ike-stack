"""Build a portable, offline comparison with no JavaScript dependencies."""
from pathlib import Path
import argparse,base64,json,mimetypes
from html import escape as esc
a=argparse.ArgumentParser()
a.add_argument('run',type=Path)
a.add_argument('output',type=Path)
a.add_argument('--previous',type=Path)
a.add_argument('--reference',type=Path)
args=a.parse_args()
def img(path,title):
    mime=mimetypes.guess_type(str(path))[0]
    assert mime in ('image/jpeg','image/png','image/webp')
    return f'<figure><figcaption>{esc(title)}</figcaption><img alt="{esc(title)}" src="data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"></figure>'
def get(d):return json.loads((d/'metrics.json').read_text())
r=get(args.run)
projection=r.get('projection','front')
prof=json.loads((args.run/'profile.json').read_text())
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Blender • reference audit</title>
<style>body{margin:3% auto;padding:0 4%;max-width:1280px;font:16px/1.55 system-ui;color:#192637;background:#faf9f6}h1,h2{line-height:1.1;letter-spacing:-.035em}h1{font-size:40px}h2{margin-top:42px}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));gap:14px}figure{margin:0;background:#dfd7d2;border-radius:12px;overflow:hidden}img{width:100%;display:block;object-fit:contain;max-height:400px}figcaption{padding:8px 16px;color:white;background:#253453;font-weight:600}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{text-align:left;padding:7px;border-bottom:1px solid #d6d5cf}th{background:#e3e8ef}div{overflow:auto}summary{cursor:pointer;font-weight:650;color:#334e86}details{padding:12px 0}strong{color:#9f3826}small{font-weight:700;letter-spacing:.11em;color:#374f81}ul{columns:2}li{break-inside:avoid}p{max-width:80ch}@media(max-width:720px){ul{columns:1}}@media print{details{display:block}figure,tr{break-inside:avoid}}</style><body>"""
html+=f'<small>BLENDER &nbsp; / &nbsp; ASSEMBLY REVIEW · {esc(projection)}</small><h1>{esc(r["version"])} · {len(r["parts"])} meshes</h1>'
html+=f'<p>{esc(prof.get("notes",""))}</p><section>'
if args.reference:html+=img(args.reference,'Reference')
if args.previous:
    prev=get(args.previous)
    assert prev.get('projection','front')==projection
    assert prev['version']==r['previous'] and prev['frame']==r['frame']
    html+=img(args.previous/(projection+'.png'),prev['version'])
html+=img(args.run/(projection+'.png'),r['version'])+'</section>'
def table(titles,rows):
    return '<div><table><thead><tr>'+''.join('<th>'+esc(t)+'</th>' for t in titles)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(str(s))+'</td>' for s in row)+'</tr>' for row in rows)+'</tbody></table></div>'
html+='<h2>Review first</h2><p>Multiple measurements can flag the same issue. Positive Y points down in the image. Surface crossings indicate geometric overlap and do not guarantee a joined mesh.</p><ul>'+''.join('<li>'+esc(w)+'</li>' for w in r['checks'])+'</ul>'
if r.get('visual_cues'):
    html+='<h2>Visual review required</h2><p>These cues need a separate verdict for this candidate. Numeric results do not score them.</p><ol>'+''.join('<li>'+esc(c)+'</li>' for c in r['visual_cues'])+'</ol>'
if r.get('probes'):
    html+='<h2>Surface depth</h2><p>Positive relief points toward the camera in pixel-equivalent units.</p>'+table(
        ['Probe','X','Y','First visible surface','Relief'],
        [[esc(t['label']),t['x'],t['y'],esc(t['part'] or 'background'),t['relief_px']] for t in r['probes']])
for section in r.get('sections',[]):
    html+='<details><summary>'+esc(section['label'])+' · cross sections</summary>'+table(
        [esc(section['axis']),'Mesh contours','Visible spans','Visible gap widths'],
        [[row['at'],row['contours'],len(row['spans']),row['gaps']] for row in section['rows']])+'</details>'
if r.get('landmarks'):
    html+='<h2>Reference landmarks in pixels</h2>'+table(
        ['Feature','Role','Target','Actual','Difference','Review'],
        [[esc(t['label']),esc(t.get('role','primary')),t['expected'],
          t['actual'] if t['actual'] is not None else 'hidden',
          t['delta'] if t['delta'] is not None else '—','Yes' if t['review'] else '']
         for t in r['landmarks']])
if prof.get('views'):html+='<h2>Views and detail studies</h2><section>'+''.join(img(args.run/(q[0]+'.png'),q[0].capitalize()) for q in prof.get('views',[]))+'</section>'
html+='<h2>Projected visibility</h2><p>Visible pixels as a share of each isolated mesh. Change is measured in percentage points against the prior run. Target overlap measures pixel intersection over union in the original frame. Dashes indicate unavailable or unassigned tests.</p>'
rows=[]
for k,d in sorted(r['parts'].items(),key=lambda pair:pair[1].get('change_pp',0)):
    blockers=sorted(d.get('blocked_by',{}).items(),key=lambda q:-q[1])[:2]
    rows.append([k,format(d['visible'],'.1%') if 'visible' in d else '—',d.get('change_pp','—'),format(d['iou'],'.1%') if 'iou' in d else '—',', '.join(b+' ('+str(n)+')' for b,n in blockers) or '—'])
html+=table(['Part','Visible','Change','Target overlap','Largest blockers (px)'],rows)
html+='<details><summary>Reference samples</summary>'+table(['Region','X','Edge','Target Y','Actual Y','Difference'],[[l,x,e,y,m,m-y if m is not None else '—'] for l,k,x,e,y,m in r['samples']])+'</details>'
html+='<details><summary>Mesh contacts and topology</summary>'+table(['Part','Evaluated faces','Non-manifold edges','Surface crossings'],[[k,d['faces'],d['nonmanifold'],', '.join(d['contacts'])] for k,d in sorted(r['parts'].items())])+'</details></body></html>'
args.output.write_text(html)
