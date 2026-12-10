"""Build an illustrated audit from local paper panels and saved reproduction plots."""
from pathlib import Path
import json,base64,html,shutil
from datetime import datetime,timezone
from PIL import Image as PILImage
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.platypus import Paragraph,Table,TableStyle
from reportlab.lib.styles import ParagraphStyle
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'reproduction/reports/comparison';AS=OUT/'assets';RUN=ROOT/'reproduction/runs'

inventory=[
 ('SquidTentacle','SI S8','squid_tentacle/baseline-01','Extension curves; sparse recovered references'),
 ('Figure2c','Fig. 3C','figure2c/baseline-01','Shape sequence; topology not checked'),
 ('Figure2e','Fig. 3C','figure2e/retry-03','Alternate LM-side shape sequence'),
 ('Figure3a','Fig. 4A','figure3a/baseline-01/transport','Bend transport; speed not validated'),
 ('Figure3b','Fig. 4B','figure3b/baseline-01/transport','Traveling planar bend'),
 ('Figure3c','Fig. 4C','figure3c/baseline-01/transport','Traveling 3D deformation'),
 ('Figure4a','Fig. 5A-B','figure4a/baseline-01','Cylinder wrap; topology not checked'),
 ('Figure4e cross','Fig. 5E','figure4e_cross/baseline-01','Cross-object wrapping'),
 ('Figure4e rotated','Fig. 5E','figure4e_rotated/baseline-01','Partial trajectory; numerical failure'),
 ('Figure4f','Fig. 5F','figure4f/baseline-01','Rotation/translation; only first 8 s'),
 ('Figure4g','Fig. 5G-H','figure4g/baseline-01','Transport; timing differs from SI'),
 ('Figure4i','Fig. 6A-B','figure4i/overnight-01','Completed numerically; retrieval not achieved'),
 ('SIFigure9','SI S10','sifigure9/overnight-01','3D coil; material orientation not checked'),
 ('SIFigure10b','SI S11b','sifigure10b/overnight-02','Global-ramp grasp failure control'),
 ('SIFigure11a','SI S12a','sifigure11a/overnight-02','Smooth-contact slipping tendency')]
rows=[]
for label,panel,run,note in inventory:
 m=json.loads((RUN/run/'metadata.json').read_text())
 rows.append(dict(case=label,panel=panel,run=run,status=m['status'],time=m.get('reached_time'),hours=m.get('total_seconds',0)/3600,note=note))
(OUT/'case_inventory.json').write_text(json.dumps(rows,indent=2))

# Each card uses a published panel and an explicitly identified local output.
def card(title,ref,sim,assessment,limit,source):
 return dict(title=title,ref=ref,sim=sim,assessment=assessment,limit=limit,source=source)
cards=[
 [card('SquidTentacle | extension and recoil','paper_s8','squid_tentacle/baseline-01/plots/tentacle_length.png','The length rise, peak and recoil follow the qualitative present-method trend. Peak length is 130.85 mm at 59.93 ms; peak extension velocity is 2.297 m/s at 41.95 ms.','Historical curves were sparsely recovered from the 2024 figure. They are not original raw experimental data; no curve-error statistic is claimed.','SI p.20, Fig. S8'),
  card('Figure2c | uniform activation sequence','paper_fig3c','figure2c/baseline-01/plots/surface_sequence.png','Twisted/curved states develop into a compact coil and subsequently unfold into a 3D configuration, consistent with the Fig. 3C sequence family.','The two LM-side branches have not been assigned unambiguously to paper top/bottom. No material stripe or link/twist/writhe validation is included.','Main p.5, Fig. 3C'),
  card('Figure2e | alternate LM side','paper_fig3c','figure2e/retry-03/plots/surface_sequence.png','The full 7 s trajectory now completes. It produces the alternate coiling/unfolding response under the other LM activation side.','Camera and material-side conventions differ. These surfaces support a shape-level comparison, not a numerical reproduction of Fig. 3D.','Main p.5, Fig. 3C')],
 [card('Figure3a | stiffening-wave transport','paper_fig4a','figure3a/baseline-01/plots/bend_sequence.png','The injected bend is displaced distally while the proximal arm straightens. This reproduces the qualitative reaching mechanism of Fig. 4A.','The paper also validates bend velocity. Our existing maps show bending magnitude, not signed kappa_1; distal ripples are visible and need separate analysis.','Main p.7, Fig. 4A'),
  card('Figure3b | planar bend packet','paper_fig4b','figure3b/baseline-01/plots/bend_sequence.png','A localized bend moves from the proximal region toward the tip, leaving a straighter arm behind it. The propagation direction agrees with Fig. 4B.','The curvature map has a traveling band, but signed component profiles and normalized packet-speed errors have not been compared.','Main p.7, Fig. 4B'),
  card('Figure3c | 3D bend/twist packet','paper_fig4c','figure3c/baseline-01/transport/plots/surface_sequence.png','A 3D loop/spiral travels distally and the arm subsequently straightens, resembling the Fig. 4C motion sequence.','Current comparison omits a signed kappa_3 profile and material marker. A 3D shape alone does not quantify stored twist.','Main p.7, Fig. 4C')],
 [card('Figure4a | cylindrical grasp','paper_fig5a','figure4a/baseline-01/plots/grasp_sequence.png','The arm bends around the cylinder and forms a distal wrap. The observed sequence is qualitatively consistent with Fig. 5A.','Fig. 5B topology curves and Fig. 5C-D size sweeps are not reproduced by this single run. Source LM indices and paper convention require reconciliation.','Main p.8, Fig. 5A'),
  card('Figure4e cross | object-shape transfer','paper_fig5e','figure4e_cross/baseline-01/plots/surface_sequence.png','The arm wraps around the cross-shaped assembly and completes 5 s without a numerical stop. This supports the object-shape transfer demonstration.','Object components are modeled separately; exact wrap topology, forces, and a grasp-strength criterion have not been validated.','Main p.8, Fig. 5E'),
  card('Figure4e rotated | incomplete reproduction','paper_fig5e','figure4e_rotated/half-step-01/plots/surface_sequence.png','Partial trajectories reach a wrap-like state but fail near 4.17 s. Original / half-step / revised-contact stop times are 4.173710 / 4.166955 / 4.181540 s.','The displayed half-step frames are pre-failure only. No completed rotated grasp is claimed. A stage-diagnostic run is in progress; kernel fixes are a separate numerical experiment.','Main p.8, Fig. 5E')],
 [card('Figure4f | object rotation','paper_fig5f','figure4f/baseline-01/plots/surface_sequence.png','Grasping is followed by cylinder reorientation and translation. Center displacement is 67.00 mm; final directed axis angle from its initial direction is 157.67 degrees.','The 8 s source run covers the early manipulation interval, not the later release sequence extending to 14 s in Table S6. Axis angle is not accumulated body rotation.','Main p.8, Fig. 5F'),
  card('Figure4g | object transport','paper_fig5g','figure4g/baseline-01/plots/surface_sequence.png','The proximal arm straightens while the distal wrap carries the cylinder outward. Center displacement is 62.59 mm; a final segment-radius contact check remains contact-positive.','Source LM relaxation starts at 6 s versus 6.5 s in SI Table S6. Signed spatial curvature and paper timing have not been quantitatively matched.','Main p.8, Fig. 5G-H'),
  card('Figure4i | obstacle reaching, failed retrieval','paper_fig6a','figure4i/overnight-01/plots/surface_sequence.png','Obstacle-directed reaching and subsequent arm motion occur, but the final target is separated from the arm. Target displacement is only 2.72 mm; final minimum helix-target capsule gap is +58.29 mm.','The 9 s run is numerically complete but does not demonstrate Fig. 6A retrieval. This is a task-level mismatch requiring later diagnosis, not a successful reproduction.','Main p.9, Fig. 6A-B')],
 [card('SIFigure9 | staggered LM activation','paper_s10','sifigure9/overnight-01/plots/surface_sequence.png','Staggered longitudinal activation generates a stable nonplanar coil. Orthographic views confirm that the apparently flattened rendering is three-dimensional.','This directory maps to S10, not the winding-angle sweep S9. Exact pitch, turn count, and inward/outward material orientation remain unmeasured.','SI p.23, Fig. S10'),
  card('SIFigure10b | global-ramp failure control','paper_s11b','sifigure10b/overnight-02/plots/surface_sequence.png','The arm coils beside the cylinder instead of enclosing it. This matches the qualitative failure mechanism of simultaneous activation in S11b.','Numerical completion here is expected for a failed-task control. Contrast it with the traveling-front grasp; do not label both as successful grasping.','SI p.24, Fig. S11b'),
  card('SIFigure11a | smooth-contact control','paper_s12a','sifigure11a/overnight-02/plots/surface_sequence.png','The arm initially wraps, then the distal configuration slips/rearranges down the cylinder, consistent with the smooth-contact slipping tendency in S12a.','The source changes both friction and contact velocity damping relative to Figure4a. Relative tangential slip and retained-wrap measures are not yet quantified.','SI p.24, Fig. S12a')]
]
# Crop references are derived directly from the supplied PDFs; simulation files stay traceable.
def image_path(spec,reference=False):
 if reference:return AS/f'{spec}.png'
 selected=AS/('selected_'+spec.replace('/','_'))
 return selected if selected.exists() else RUN/spec
styles={
 'body':ParagraphStyle('body',fontName='Helvetica',fontSize=9.3,leading=13,textColor=HexColor('#243247')),
 'small':ParagraphStyle('small',fontName='Helvetica',fontSize=8,leading=10.5,textColor=HexColor('#465568')),
 'heading':ParagraphStyle('heading',fontName='Helvetica-Bold',fontSize=12,leading=15,textColor=HexColor('#203749'))}
W,H=A4;M=35;WIDTH=W-2*M
pdf=canvas.Canvas(str(OUT/'comparison_report.pdf'),pagesize=A4)
pdf.setTitle('Soft-arm reproduction: illustrated comparison and next experiments')
html_pages=[]
def para(text,x,y,w,style='body'):
 p=Paragraph(text,styles[style]);_,h=p.wrap(w,1000);p.drawOn(pdf,x,y-h);return y-h

def start(number,title,subtitle):
 pdf.setFillColor(HexColor('#f5f7fa'));pdf.rect(0,H-89,W,89,fill=1,stroke=0)
 pdf.setFont('Helvetica-Bold',17);pdf.setFillColor(HexColor('#17384b'));pdf.drawString(M,H-40,title)
 para(subtitle,M,H-52,WIDTH,'small')
 pdf.setStrokeColor(HexColor('#dbe3eb'));pdf.line(M,30,W-M,30)
 pdf.setFont('Helvetica',8);pdf.setFillColor(HexColor('#596b7e'));pdf.drawString(M,18,'Tekinalp et al. 2024 | local reproduction audit');pdf.drawRightString(W-M,18,f'{number} / 7')

def image(spec,x,y,w,h,reference=False):
 p=image_path(spec,reference);im=PILImage.open(p);iw,ih=im.size;scale=min(w/iw,h/ih);dw,dh=iw*scale,ih*scale
 pdf.drawImage(str(p),x+(w-dw)/2,y-h+(h-dh)/2,width=dw,height=dh,mask='auto')

def img_html(spec,reference=False):
 p=image_path(spec,reference);encoded=base64.b64encode(p.read_bytes()).decode()
 return '<img src="data:image/png;base64,'+encoded+'" alt="'+html.escape(spec)+'">'

start(1,'Reproduction: what agrees, what remains open','Illustrated audit of every runnable branch. Reference panels are cropped from the supplied main paper and SI PDFs.')
y=H-110
y=para('<b>14 of 15 runnable branches complete numerically.</b> This corresponds to 14 case families when the two Figure4e orientations are grouped. Numerical completion is separate from task success: Figure4i does not retrieve its target, and rotated-cross remains incomplete.',M,y,WIDTH)-15
header=['Source branch','Paper panel','Compute','Assessment']
table_data=[header]+[[r['case'],r['panel'],'complete' if r['status']=='completed' else 'invalid',r['note']] for r in rows]
table=Table([[Paragraph(str(v),styles['small']) for v in row] for row in table_data],colWidths=[100,65,55,WIDTH-220])
table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#e6edf3')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.7,HexColor('#bdcad5')),('BOTTOMPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('ROWBACKGROUNDS',(0,1),(-1,-1),[HexColor('#ffffff'),HexColor('#f6f8fa')])]))
_,th=table.wrap(WIDTH,1000);table.drawOn(pdf,M,y-th);y-=th+18
y=para('<b>Reading the comparisons.</b> Images establish motion/shape-level agreement unless a measured quantity is explicitly reported. Cameras, surface rendering and frame selections differ. The current plots do not validate the paper\'s complete topology curves, speed profiles, parameter sweeps, or biological muscle-activation hypotheses.',M,y,WIDTH)-12
para('Reference: Tekinalp et al., <i>Topology, dynamics, and control of a muscle-architected soft arm</i>, PNAS 121, e2318769121 (2024). DOI: 10.1073/pnas.2318769121. Local run metadata and individual experiment logs provide source hashes and parameters.',M,y,WIDTH,'small')
html_pages.append('<section><h1>Reproduction comparison</h1><p>14 of 15 runnable branches complete numerically; Figure4i does not achieve retrieval, while rotated-cross remains incomplete.</p><table><tr>'+''.join('<th>'+x+'</th>' for x in header)+'</tr>'+''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in [r['case'],r['panel'],r['status'],r['note']])+'</tr>' for r in rows)+'</table><p>Shape agreement does not establish complete quantitative replication. Camera and frame differences are retained explicitly.</p></section>')
pdf.showPage()
page_titles=['Extension and uniform activation','Transport of local deformation','Grasping and numerical limits','Manipulation and retrieval','Supplementary controls']
for page_number,(title,group) in enumerate(zip(page_titles,cards),2):
 start(page_number,title,'Published panel left; reproduction right. Surface strips show four selected saved frames, with identical crop/scale across frames.')
 section='<section><h1>'+title+'</h1>'
 y=H-106
 for c in group:
  y=para(c['title'],M,y,WIDTH,'heading')-3
  pdf.setFont('Helvetica',7.5);pdf.setFillColor(HexColor('#586b7b'));pdf.drawString(M,y-8,'PUBLISHED | '+c['source']);pdf.drawString(M+WIDTH/2+7,y-8,'REPRODUCTION')
  top=y-15;boxh=119
  image(c['ref'],M,top,WIDTH/2-6,boxh,True);image(c['sim'],M+WIDTH/2+6,top,WIDTH/2-6,boxh)
  y=top-boxh-7
  y=para(c['assessment'],M,y,WIDTH)-4
  y=para('<b>Scope:</b> '+c['limit'],M,y,WIDTH,'small')-17
  section+='<article><h2>'+c['title']+'</h2><div class="pair"><figure>'+img_html(c['ref'],True)+'<figcaption>Published: '+c['source']+'</figcaption></figure><figure>'+img_html(c['sim'])+'<figcaption>Reproduction: '+c['sim']+'</figcaption></figure></div><p>'+c['assessment']+'</p><p class="scope"><b>Scope:</b> '+c['limit']+'</p></article>'
 if y<37:raise RuntimeError(f'Page {page_number} content too low: {y}')
 html_pages.append(section+'</section>');pdf.showPage()

start(7,'Small extensions with clear questions','Proposed additional conditions, not new literature-wide novelty claims. No new simulation has been started for these proposals.')
y=H-110
extensions=[
 ('1. Local activation weakness during reaching - recommended','Use Figure3a Transport. In the material band s/L = 0.35-0.55, multiply only the traveling LM/TM activation by 0.5 or 0; retain all passive mechanics and outside-band activations. Compare with the existing scale=1 baseline.','Question: can the stiffening front carry the bend through a weak activation region? Measure continuous bend-peak/centroid position, arrival at s/L=0.8, curvature accumulation around the weak band, and final residual bending. Distinguish delayed transmission from stalled or split packets.','Two added Transport runs; reuse the matching saved Inject state after a restart-equivalence check. Baseline Transport took about 1.53 h, so budget roughly 3-5 h for two runs, plus plotting. Do not reuse Figure3a initial states for a different case.'),
 ('2. Pause and resume the activation-wave clock','Use Figure3a Transport. Pause the traveling-wave clock for 50 or 100 ms at absolute t=3.55 s, then resume. Hold that wave activation pattern during the pause; leave preactivation-release timing and passive mechanics unchanged.','Question: does the bend simply wait, or does passive relaxation alter its transport? Compare packet deformation during the hold and arrival delay minus the imposed pause. This separates controller timing from ongoing elastic motion.','Two additional Transport runs; approximately the same compute budget as proposal 1. Choose this OR proposal 1 first, not a large combined grid.'),
 ('3. Where does transverse weakness matter during a squid strike?','Use SquidTentacle. Reduce transverse activation by 50% in either a proximal or distal 20% material interval, with the same number of affected rings. Keep the rest of the strike sequence unchanged.','Question: does the location of the same activation deficit affect extension differently? Compare peak length, peak extension velocity, recoil, and local stretch. This is an activation perturbation, not a model of structural tissue damage.','Two short full runs. The existing baseline took 7.15 min; budget around 15-30 min of compute. This is the low-cost option if the report deadline is close.')]
section='<section><h1>Additional experiments</h1>'
for title,setup,question,cost in extensions:
 y=para(title,M,y,WIDTH,'heading')-7
 for text in [setup,question,'<b>Cost:</b> '+cost]:y=para(text,M,y,WIDTH)-7
 y-=10
 section+='<article><h2>'+title+'</h2><p>'+setup+'</p><p>'+question+'</p><p>'+cost+'</p></article>'
y=para('<b>Recommended order.</b> First finish this comparison and extract packet/curvature metrics from existing trajectories. Then choose one biological/control perturbation family. Avoid object-contact sweeps until the contact model is better characterized. Radius, object orientation, friction and global-versus-wave activation already appear in the original paper/SI.',M,y,WIDTH,'small')-10
para('All proposed conditions were checked against the supplied main paper and SI; none is presented there as the specific controlled comparison above. This does not establish priority over other literature. Primary reference: https://pmc.ncbi.nlm.nih.gov/articles/PMC11474103/. Companion data: case_inventory.json and target_motion_checks.json.',M,y,WIDTH,'small')
if y<70:raise RuntimeError('Extension page overflow')
section+='<p>Choose one family first. Radius, orientation, friction and global-versus-wave activation are already tested in the paper/SI. Proposed conditions are additional to this paper, not claims of literature-wide novelty.</p><p>Source: <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC11474103/">Tekinalp et al. 2024</a>. Local source PDFs and run metadata are the comparison evidence.</p></section>'
html_pages.append(section)
pdf.save()
css='''body{font:16px/1.55 system-ui,sans-serif;background:#edf2f6;color:#243247;margin:0}main{max-width:1120px;margin:auto}section{background:white;padding:36px 44px;margin:24px 0;border-radius:10px}h1{color:#17384b;font-size:29px}h2{font-size:20px}article{margin:25px 0 35px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:20px}figure{margin:0}img{width:100%;height:230px;object-fit:contain}figcaption{font-size:11px;overflow-wrap:anywhere;color:#526778}.scope{color:#586777;font-size:14px}table{border-collapse:collapse;width:100%;font-size:13px}td,th{padding:8px;text-align:left;border-bottom:1px solid #dbe3eb}th{background:#e6edf3}@media(max-width:650px){.pair{grid-template-columns:1fr}section{padding:20px}img{height:auto}}@media print{body{background:white}section{page-break-after:always;margin:0;padding:15px;border-radius:0}img{height:150px}article{break-inside:avoid}}'''
(OUT/'comparison_report.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Soft-arm reproduction comparison</title><style>'+css+'</style><main>'+''.join(html_pages)+'</main></html>',encoding='utf-8')
(OUT/'report_content.json').write_text(json.dumps(dict(inventory=rows,cards=cards,extensions=extensions,generated_utc=datetime.now(timezone.utc).isoformat()),indent=2))
print('Saved seven-page PDF and self-contained HTML report.')
