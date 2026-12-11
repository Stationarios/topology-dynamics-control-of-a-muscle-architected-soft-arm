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
doc.add_paragraph('头足类腕足运动的模型复现与扩展实验', 'Title')
heading('一、研究目的与模型复现')
para('章鱼腕和鱿鱼触手没有骨骼，却能依靠不同方向肌肉的配合完成伸长、弯曲、扭转和抓握。本实践以 Tekinalp 等（2024）发表的模型为基础，首先复现论文中的典型运动，再通过改变局部肌肉激活，考察不同部位对整体运动的影响。模型分别表示沿长度方向排列的纵向肌、环绕腕部的横向肌和螺旋排列的斜肌，并计算它们相互作用后的形变。')
para('复现实验使用作者公开的模型和参数，在个人电脑上完成。比较内容包括鱿鱼触手快速伸长、章鱼腕的弯曲传播，以及围绕不同物体的抓握和搬运。结果主要通过运动过程图、触手长度和伸长速度进行比较。对于缺少原始数据的历史实验曲线，从已发表图中近似提取参考点，用于观察变化趋势。')
para('共运行15组原有案例，其中14组完成计算。伸长、弯曲传播以及圆柱和普通十字柱抓握的主要运动过程与论文展示结果大致一致。以弯曲传播为例，腕部先形成弯曲，随后弯曲位置向远端移动，近端逐渐伸直（图1）。另有两组未达到预期：旋转十字柱抓握在后期发生计算异常，障碍物取物虽然完成运动，却未成功取回目标。这些结果也为后续排查提供了线索。')
fig('bend.jpg',16.6,'图1  模型中的弯曲形成与传播。左图为初始弯曲的形成，右图为弯曲向腕部远端传播的过程，不同颜色表示不同时刻；对应原论文图4A。')
para('鱿鱼触手伸长模拟持续80 ms，初始总长约93.00 mm，最大总长130.85 mm，最大伸长速度约2.30 m/s。触手先快速伸长，达到峰值后回缩，与论文中伸长和回弹的基本过程相近。在此基础上，进一步设置局部激活减弱和末端负载变化实验，比较肌肉作用位置与运动表现之间的关系。')
page()
heading('二、新增实验：局部横向肌激活减弱')
para('在复现伸长运动后，我们进一步提出：触手不同部位的肌肉，对整体伸长的贡献是否相同？为比较位置的作用，分别降低近端或远端19个横向肌环的激活程度，每组约占全部肌环的20%，其余条件保持不变。先比较正常激活与局部保留50%激活的情况，再补充75%激活组。通过这种受控变化，可以观察整体运动对不同部位肌肉参与程度的敏感性。')
fig('squid.jpg',16.6,'图2  总激活幅值相同时，空间分配对伸长的影响。蓝线为全体75%激活，橙线偏向近端，绿线偏向远端；左图为总长，右图为伸长速度。')
para('局部激活减弱越多，伸长量和速度下降越明显，而且近端的影响始终大于远端。保留75%激活时，近端处理使最大伸长量下降5.5%、最大速度下降6.5%；远端分别下降2.3%和2.8%。保留50%激活时，两端的最大伸长量分别下降12.1%和4.4%。近端处理约74%的总伸长损失出现在直接处理区之外，说明局部变化会通过组织间的相互作用影响整体运动。')
para('这一结果引出了第二个问题：如果总激活幅值相同，只改变沿触手的分配，能否改变伸长表现？以全体75%激活为对照，另设两组：一组近端100%、远端50%，另一组近端50%、远端100%，中部均保持75%。两端肌环数量相同，因此三组的总激活幅值相等。结果显示，偏向近端分配时，最大伸长量和速度分别增加5.2%和5.1%；偏向远端时，分别下降4.9%和6.9%（图2）。这说明，在当前模型条件下，激活的位置分布同样影响整体运动。')
para('此外，将末端负载由1.8 g减至0.9 g后，正常组最大速度由2.30 m/s升至2.89 m/s，但近端减弱仍比远端减弱影响更大。因此，末端负载并不能单独解释位置差异。综合这些实验，触手各部位的作用与基部固定、组织弹性和力的传递共同有关。相同总激活幅值也不代表相同能量消耗；本实验比较的是激活分配与运动表现之间的关系。')
page()
heading('三、异常自转的发现与修正')
para('在章鱼腕弯曲传播的扩展实验中，将一段局部激活波完全去除后，计算约在3.80 s发生异常。检查异常前的运动发现，部分肌环出现了极快的局部自转，但腕的整体外形并不一定有明显变化。这里的自转是组织绕自身长轴转动，与整条腕绕物体弯曲不同。因此，只比较外形，可能遗漏模型内部不合理的运动。')
para('排查发现了两个相关问题。首先，原有转动计算方法会在某些条件下放大误差，换用更稳定的方法后，异常增长受到抑制。其次，连接纵向肌和横向肌的作用方式存在不匹配：连接原本用于调整肌肉之间的相对朝向，却可能持续推动横向肌绕自身长轴旋转。为此，保留原来的连接强度，将反作用改为施加在肌环的位置上，使其调整肌环的整体朝向，避免持续驱动局部自转。')
fig('spin.jpg',8.0,'图3  第98个肌环修正前后的转动能变化。橙线为原连接方式，绿线为修正后；两组采用相同的转动计算方法。纵轴为对数刻度，能量沿用模型单位。')
para('修正前后从同一时刻、同一运动状态开始比较，未额外增加阻尼，也未人为清除已有转动。修正后顺利完成至5.0 s，原先持续高速自转的现象明显消失（图3）。其中，第98个肌环的平均自转速度由约6389 rad/s降至0.0038 rad/s，另外三个问题肌环也由每秒上千弧度降至不足0.07 rad/s。这说明异常自转与连接作用方式有关，修正后能够在这一实验中消除持续驱动。')
para('本实践完成了典型运动的复现，并通过局部减弱和空间重新分配两类实验，发现触手运动既取决于肌肉激活程度，也取决于激活沿长度方向的分布。对异常运动的追踪进一步定位了一处能够持续驱动局部自转的连接问题，修正后的对照实验支持了这一解释。目前不同计算时间间隔所得的轨迹仍有差异，后续需检验轨迹精度，并将修正用于其他案例。这些结果说明，对生物运动模型的评价既要关注整体行为，也要检查内部组织运动是否合理。')
p=doc.add_paragraph('参考：Tekinalp et al. Topology, dynamics, and control of a muscle-architected soft arm. PNAS, 2024, 121: e2318769121. DOI: 10.1073/pnas.2318769121。');p.paragraph_format.first_line_indent=0;p.paragraph_format.line_spacing=1;p.runs[0].font.size=Pt(9)
doc.save(OUT/'科研实践图文总结.docx')
(OUT/'正文备份.txt').write_text('\n\n'.join(texts),encoding='utf-8')
print('Body characters:',sum(len(t) for t in texts));print(OUT/'科研实践图文总结.docx')
