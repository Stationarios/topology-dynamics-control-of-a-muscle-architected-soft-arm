from pathlib import Path
import json
from PIL import Image
from docx import Document
from docx.shared import Pt,Cm
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).parent
# Compact raster exhibits keep the report small.
for src,name in [('reproduction/runs/figure3a/baseline-01/plots/bend_sequence.png','bend.jpg'),('reproduction/reports/squid_activation_profiles/comparison.png','squid.jpg')]:
 im=Image.open(ROOT/src).convert('RGB')
 if name=='squid.jpg':im=im.crop((0,im.height//2,int(im.width*0.665),im.height))
 im.thumbnail((1500,650));im.save(OUT/name,quality=88)
im=Image.open(ROOT/'reproduction/reports/figure3a_connection_reaction/full_validation/validation_summary.png');im=im.crop((0,0,810,810)).convert('RGB');im.thumbnail((780,750));im.save(OUT/'spin.jpg',quality=88)
doc=Document();sec=doc.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.top_margin=sec.bottom_margin=Cm(1.9);sec.left_margin=sec.right_margin=Cm(2.1)
for name in ['Normal','Title','Heading 1','Caption']:
 st=doc.styles[name];st.font.name='SimSun';st.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'宋体');st.font.color.rgb=__import__('docx').shared.RGBColor(0,0,0)
 st.font.size=Pt(12)
for st in doc.styles:
 if st.type==1:
  pp=st.element.get_or_add_pPr();bd=OxmlElement('w:pBdr');bt=OxmlElement('w:bottom');bt.set(qn('w:val'),'nil');bd.append(bt);pp.append(bd)
n=doc.styles['Normal'];n.paragraph_format.line_spacing=1.15;n.paragraph_format.space_after=Pt(5);n.paragraph_format.first_line_indent=Cm(.74)
for name in ['Heading 1','Title']:
 st=doc.styles[name];st.font.bold=True;st.paragraph_format.first_line_indent=0;st.paragraph_format.space_after=Pt(6)
doc.styles['Title'].font.size=Pt(16);doc.styles['Heading 1'].font.size=Pt(13)
f=sec.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=f.add_run();field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');r._r.append(field)
texts=[]
def para(t):
 texts.append(t);return doc.add_paragraph(t)
def heading(t):doc.add_paragraph(t,'Heading 1')
def fig(name,width,cap):
 p=doc.add_paragraph();p.paragraph_format.first_line_indent=0;p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.space_after=Pt(2);p.add_run().add_picture(str(OUT/name),width=Cm(width));p.paragraph_format.keep_with_next=True
 p=doc.add_paragraph(cap,'Caption');p.paragraph_format.first_line_indent=0;p.paragraph_format.space_after=Pt(6);p.paragraph_format.line_spacing=1;p.runs[0].font.size=Pt(10.5)
def page():doc.add_page_break()

from PIL import Image
m=json.loads((ROOT/'reproduction/reports/squid_activation_profiles/metrics.json').read_text())
im=Image.open(ROOT/'reproduction/reports/squid_activation_profiles/comparison.png').convert('RGB')
for name,box in [('dose.jpg',(0,0,im.width,im.height//2)),('allocation.jpg',(0,im.height//2,im.width,im.height))]:
 a=im.crop(box);a.thumbnail((2200,800));a.save(OUT/name,quality=92)
def table(rows,headers):
 t=doc.add_table(rows=1,cols=len(headers));t.style='Table Grid'
 for c,h in zip(t.rows[0].cells,headers):c.text=h
 for row in rows:
  for c,v in zip(t.add_row().cells,row):c.text=str(v)
 for row in t.rows:
  for c in row.cells:
   for p in c.paragraphs:
    p.paragraph_format.first_line_indent=0;p.paragraph_format.space_after=Pt(3);p.paragraph_format.line_spacing=1
    for r in p.runs:r.font.size=Pt(10.5)
 return t
doc.add_paragraph('触手肌肉激活实验：补充图表','Title')
heading('一、减弱多少：近端与远端的剂量对照')
para('比较相同数量肌环在不同激活程度下的作用。近端或远端各选19个肌环，分别保留正常激活的75%或50%，其余部位保持100%。图中“75%”表示保留的激活强度，而不是减弱75%。本部分新增近端75%和远端75%两组，并与已有三组比较。')
fig('dose.jpg',16.6,'图1  五组激活条件下的触手总长、伸长速度与压力作用功率。近端减弱比远端减弱的影响更大；同一位置保留50%激活时，下降幅度大于保留75%时。功率表示压力作用瞬时做功的快慢。')
rows=[]
for i,label in [(0,'正常100%'),(3,'近端75%'),(1,'近端50%'),(4,'远端75%'),(2,'远端50%')]:
 r=m[i];rows.append([label,f"{r['peak_extension_mm']:.2f}",f"{r['peak_velocity_m_s']:.3f}",f"{r['peak_extension_mm_change_pct']:.1f}%",f"{r['peak_velocity_m_s_change_pct']:.1f}%"])
table(rows,['条件','最大伸长量\n(mm)','最大速度\n(m/s)','伸长量变化','速度变化'])
para('表1中的百分比均相对正常100%组计算；最大伸长量指相对初始长度增加的部分。近端75%组的伸长量下降5.5%，远端75%组下降2.3%；进一步减至50%时，两者分别下降12.1%和4.4%。这说明位置差异在较轻的激活减弱下也存在。')
para('这五组达到最大长度的采样时刻均约为59.93 ms。主要差异体现在运动幅度，未观察到明显的峰值时间变化。')
page()
heading('二、激活放在哪里：相同总幅值下的空间分配')
para('三组均以75%激活为背景。均匀组各部位保持75%；偏向近端组将近端19个肌环调至100%、远端19个调至50%；偏向远端组反向设置。中间58个肌环保持75%。三组总激活幅值相等，本部分三组均为新增实验。')
fig('allocation.jpg',16.6,'图2  相同总激活幅值下的伸长与压力作用。蓝色为均匀75%组，橙色为偏向近端组，绿色为偏向远端组。偏向近端时，触手伸长更多、速度更快，压力作用的峰值功率也更高。')
rows=[]
for i,label in [(5,'均匀75%'),(6,'偏向近端'),(7,'偏向远端')]:
 r=m[i];rows.append([label,f"{r['peak_extension_mm']:.2f}",f"{r['peak_velocity_m_s']:.3f}",f"{r['peak_extension_mm_change_pct']:+.1f}%",f"{r['peak_velocity_m_s_change_pct']:+.1f}%"])
table(rows,['条件','最大伸长量\n(mm)','最大速度\n(m/s)','伸长量变化','速度变化'])
para('表2中的变化均相对均匀75%组计算。偏向近端分配使最大伸长量增加5.2%、最大速度增加5.1%；偏向远端则分别下降4.9%和6.9%。因此，在当前模型条件下，整体运动不仅取决于总激活程度，也取决于激活沿触手的分布。')
para('三组达到最大长度的采样时刻均约为60.93 ms。达到各自最大伸长速度之前，压力作用的累计做功分别约为6.89、8.04和6.81 mJ。这里比较的是压力作用贡献；相同总激活幅值并不意味着相同肌肉耗能，因此这些结果用于讨论运动表现，不直接表示能量效率。')
para('实验条件：模拟时长80 ms，末端负载1.8 g；除激活空间分布外，其余设置相同。两部分采用不同的参照组，百分比应在各自表内比较。')
doc.save(OUT/'激活实验补充图表.docx')
print('Supplement saved')
